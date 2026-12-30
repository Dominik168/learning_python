"""Lekce 08 -- Pokrocily Python (referencni reseni).

Co si tu procvicis
------------------
* ``*args`` / ``**kwargs`` (jako ``df.select(*cols)`` a ``spark.read.options(**opts)``),
* dekoratory (vcetne dekoratoru s parametry) a ``functools.wraps``,
* context managery -- tridou (``__enter__``/``__exit__``) i ``@contextmanager``,
* generatory (``yield``) -- lenive vyhodnoceni, podobne jako Spark transformace,
* magic/dunder metody (``__repr__``, ``__eq__``, ``__add__``, ``__len__``, ...).
"""

from __future__ import annotations

import functools
import os
import time
from collections.abc import Callable, Iterable, Iterator
from contextlib import contextmanager
from decimal import Decimal
from typing import Any, TypeVar

T = TypeVar("T")


# --- *args / **kwargs -------------------------------------------------------


def build_column_list(*columns: str, prefix: str = "") -> list[str]:
    """Sestavi seznam nazvu sloupcu s volitelnym prefixem.

    Okolni mezery se orezou, prazdne nazvy se preskoci.

    Parameters
    ----------
    *columns : str
        Libovolny pocet nazvu sloupcu (``build_column_list("a", "b")``).
    prefix : str, optional
        Keyword-only argument (je za ``*columns``, takze jde predat jen jmenem).

    Returns
    -------
    list[str]
        Napr. ``["src_a", "src_b"]``.
    """
    # `columns` je uvnitr funkce obycejna tuple: ("a", "b")
    return [f"{prefix}{name.strip()}" for name in columns if name.strip()]


def describe_options(**options: object) -> str:
    """Prevede keyword argumenty na text ``"key=value, ..."`` serazeny podle klice.

    ``bool`` se zapise Spark stylem malymi pismeny (``true``/``false``).

    Parameters
    ----------
    **options : object
        Libovolne pojmenovane argumenty (uvnitr funkce je to ``dict``).

    Returns
    -------
    str
        Napr. ``"delimiter=;, header=true"``. Bez argumentu prazdny string.
    """

    def render(value: object) -> str:
        if isinstance(value, bool):
            return str(value).lower()
        return str(value)

    return ", ".join(f"{key}={render(value)}" for key, value in sorted(options.items()))


# --- Dekoratory -------------------------------------------------------------


def call_counter(func: Callable[..., Any]) -> Callable[..., Any]:
    """Dekorator, ktery pocita volani funkce do atributu ``wrapper.calls``.

    Parameters
    ----------
    func : Callable[..., Any]
        Dekorovana funkce.

    Returns
    -------
    Callable[..., Any]
        Obalena funkce se zachovanym ``__name__`` a ``__doc__`` a atributem ``calls``.

    Examples
    --------
    >>> @call_counter
    ... def add(a, b):
    ...     return a + b
    >>> add(1, 2), add(3, 4), add.calls
    (3, 7, 2)
    """

    @functools.wraps(func)  # bez toho by wrapper.__name__ == "wrapper"
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.calls += 1  # type: ignore[attr-defined]
        return func(*args, **kwargs)

    wrapper.calls = 0  # type: ignore[attr-defined]
    return wrapper


def retry(times: int, exceptions: tuple[type[BaseException], ...] = (Exception,)) -> Callable[..., Any]:
    """Dekorator S PARAMETRY: pri vyjimce zkusi funkci zavolat znovu.

    Parameters
    ----------
    times : int
        Maximalni pocet POKUSU (ne opakovani). Musi byt >= 1.
    exceptions : tuple[type[BaseException], ...], optional
        Ktere vyjimky se maji opakovat. Ostatni propadnou hned.

    Returns
    -------
    Callable[..., Any]
        Vlastni dekorator.

    Raises
    ------
    ValueError
        Kdyz ``times < 1`` (uz pri ``retry(0)``, ne az pri volani funkce).

    Notes
    -----
    Tri vrstvy: ``retry(3)`` vrati ``decorator``, ``decorator(func)`` vrati ``wrapper``.
    """
    if times < 1:
        raise ValueError("times must be >= 1")

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_error: BaseException | None = None
            for _attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except exceptions as error:  # chyta jen vyjmenovane typy
                    last_error = error
            assert last_error is not None
            raise last_error

        return wrapper

    return decorator


# --- Context managery -------------------------------------------------------


class Timer:
    """Context manager, ktery zmeri dobu behu bloku ``with``.

    Hodiny jsou INJEKTOVANE (``clock``) -- v testu muzeme podstrcit falesne hodiny
    a vysledek je deterministicky. To je dependency injection v malem.

    Parameters
    ----------
    clock : Callable[[], float], optional
        Funkce vracejici aktualni cas v sekundach. Default ``time.perf_counter``.

    Attributes
    ----------
    elapsed : float | None
        Namerena doba v sekundach; ``None`` pred dokoncenim bloku.

    Examples
    --------
    >>> with Timer() as t:
    ...     total = sum(range(1000))
    >>> t.elapsed >= 0
    True
    """

    def __init__(self, clock: Callable[[], float] = time.perf_counter) -> None:
        self._clock = clock
        self._start: float | None = None
        self.elapsed: float | None = None

    def __enter__(self) -> Timer:
        self._start = self._clock()
        return self  # tohle se priradi do promenne za `as`

    def __exit__(self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: object) -> bool:
        assert self._start is not None
        self.elapsed = self._clock() - self._start
        return False  # False = vyjimku z bloku NEpolykame, propadne dal


@contextmanager
def temporary_env(name: str, value: str) -> Iterator[None]:
    """Docasne nastavi promennou prostredi a po bloku ``with`` vrati puvodni stav.

    Parameters
    ----------
    name : str
        Nazev promenne prostredi.
    value : str
        Docasna hodnota.

    Yields
    ------
    None
        Blok ``with`` bezi "uvnitr" ``yield``.

    Notes
    -----
    Puvodni stav se obnovi i pri vyjimce (``finally``). Pokud promenna predtim
    neexistovala, po bloku se smaze.
    """
    previous = os.environ.get(name)  # None = promenna neexistovala
    os.environ[name] = value
    try:
        yield  # <- tady bezi telo `with` bloku
    finally:
        if previous is None:
            os.environ.pop(name, None)
        else:
            os.environ[name] = previous


# --- Generatory -------------------------------------------------------------


def chunked(items: Iterable[T], size: int) -> Iterator[list[T]]:
    """Rozdeli iterable na davky (seznamy) o velikosti ``size``. Posledni muze byt kratsi.

    Parameters
    ----------
    items : Iterable[T]
        Libovolny iterable (list, generator, ...).
    size : int
        Velikost davky, musi byt >= 1.

    Yields
    ------
    list[T]
        Jednotlive davky.

    Raises
    ------
    ValueError
        Kdyz ``size < 1``. POZOR: generator je lenivy -- chyba vyleti az pri prvnim
        ``next()`` / ``list(...)``, ne pri zavolani ``chunked(...)``.
    """
    if size < 1:
        raise ValueError("size must be >= 1")
    batch: list[T] = []
    for item in items:
        batch.append(item)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch


# --- Dunder metody ----------------------------------------------------------


class Money:
    """Castka v mene. Dunder metody "rucne" -- v lekci 02 uvidis, co z toho umi ``@dataclass``.

    Parameters
    ----------
    amount : Decimal | str | int
        Castka; ulozi se jako ``Decimal`` zaokrouhleny na 2 mista.
    currency : str
        Kod meny; ulozi se velkymi pismeny.

    Examples
    --------
    >>> Money("10.5", "czk") + Money(2, "CZK")
    Money('12.50', 'CZK')
    >>> sum([Money(1, "EUR"), Money(2, "EUR")])
    Money('3.00', 'EUR')
    """

    def __init__(self, amount: Decimal | str | int, currency: str) -> None:
        self.amount = Decimal(str(amount)).quantize(Decimal("0.01"))
        self.currency = currency.upper()

    def __repr__(self) -> str:
        # repr = pro vyvojare, idealne jako validni Python kod
        return f"Money('{self.amount}', '{self.currency}')"

    def __str__(self) -> str:
        # str = pro lidi (print, f-string)
        return f"{self.amount} {self.currency}"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented  # "neumim porovnat" -> Python zkusi druhou stranu / vrati False
        return (self.amount, self.currency) == (other.amount, other.currency)

    def __hash__(self) -> int:
        # Kdo definuje __eq__, musi definovat i __hash__, jinak je objekt nehashovatelny
        return hash((self.amount, self.currency))

    def _check_currency(self, other: Money) -> None:
        if self.currency != other.currency:
            raise ValueError(f"Currency mismatch: {self.currency} vs {other.currency}")

    def __add__(self, other: object) -> Money:
        if not isinstance(other, Money):
            return NotImplemented
        self._check_currency(other)
        return Money(self.amount + other.amount, self.currency)

    def __radd__(self, other: object) -> Money:
        # sum() zacina od 0: 0 + Money(...) -> int.__add__ selze -> Python zavola Money.__radd__(0)
        if other == 0:
            return self
        return self.__add__(other)

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        self._check_currency(other)
        return self.amount < other.amount

    def __bool__(self) -> bool:
        return self.amount != 0


class RowBatch:
    """Davka radku, ktera se chova jako kolekce (``len``, ``for``, ``[i]``, ``in``).

    Parameters
    ----------
    rows : Iterable[dict[str, Any]]
        Radky; kazdy ma klic ``"transaction_id"``. Ulozi se jako nova kopie seznamu.

    Examples
    --------
    >>> batch = RowBatch([{"transaction_id": "T1"}, {"transaction_id": "T2"}])
    >>> len(batch), batch[0]["transaction_id"], "T2" in batch
    (2, 'T1', True)
    """

    def __init__(self, rows: Iterable[dict[str, Any]]) -> None:
        self._rows = list(rows)

    def __len__(self) -> int:
        return len(self._rows)

    def __iter__(self) -> Iterator[dict[str, Any]]:
        return iter(self._rows)

    def __getitem__(self, index: int) -> dict[str, Any]:
        return self._rows[index]

    def __contains__(self, transaction_id: object) -> bool:
        # `"T2" in batch` hleda podle transaction_id, ne podle celeho radku
        return any(row.get("transaction_id") == transaction_id for row in self._rows)
