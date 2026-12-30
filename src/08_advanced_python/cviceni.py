"""Lekce 08 -- Pokrocily Python (volitelne) (CVICENI).

Dopis tela tak, aby prosly testy::

    pytest tests/exercises/test_08_advanced_python.py -v

Teorie: ``theory/08_advanced_python.html``.
"""

from __future__ import annotations

import functools  # noqa: F401 - functools.wraps
import os  # noqa: F401 - os.environ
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
    return [f"{prefix}{col.strip()}" for col in columns if col.strip()]
    # raise NotImplementedError("build_column_list")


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
    # NAPOVEDA 1: sorted(options.items()) vrati serazene dvojice (klic, hodnota).
    # NAPOVEDA 2: ", ".join(...) nad generatorem f-stringu.
    # NAPOVEDA 3: str(True) == "True" -> potrebujes .lower(), ale jen pro bool!
    return ", ".join(
        f"{key}={str(value).lower() if isinstance(value, bool) else value}" for key, value in sorted(options.items())
    )
    raise NotImplementedError("describe_options")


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

    # NAPOVEDA 1: uvnitr definuj `def wrapper(*args, **kwargs):` a na konci `return wrapper`.
    # NAPOVEDA 2: funkce je objekt -> muzes ji nastavit atribut: wrapper.calls = 0
    # NAPOVEDA 3: @functools.wraps(func) nad wrapperem zachova __name__ a __doc__.
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.calls += 1
        return func(*args, **kwargs)

    wrapper.calls = 0
    return wrapper
    raise NotImplementedError("call_counter")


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
    # NAPOVEDA 1: validaci `times` udelej hned na zacatku retry(), ne ve wrapperu.
    # NAPOVEDA 2: `except exceptions as error:` -- except umi prijmout tuple typu.
    # NAPOVEDA 3: zapamatuj si posledni chybu a po vycerpani pokusu ji `raise`.
    raise NotImplementedError("retry")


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
        # NAPOVEDA: uloz si clock (do "privatniho" atributu s _), start a elapsed = None.
        raise NotImplementedError("Timer.__init__")

    def __enter__(self) -> Timer:
        # NAPOVEDA: zapamatuj start a vrat... co se ma priradit do promenne za `as`?
        raise NotImplementedError("Timer.__enter__")

    def __exit__(self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: object) -> bool:
        # NAPOVEDA: spocitej elapsed. Navratova hodnota True by vyjimku "spolkla" -- chceme to?
        raise NotImplementedError("Timer.__exit__")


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
    # NAPOVEDA 1: os.environ.get(name) vrati None, kdyz promenna neexistuje.
    # NAPOVEDA 2: struktura: nastav -> try: yield -> finally: obnov.
    # NAPOVEDA 3: smazani: os.environ.pop(name, None)
    raise NotImplementedError("temporary_env")
    yield  # noqa - tento radek z funkce dela generator (smaz ho, az budes psat vlastni telo)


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
    # NAPOVEDA 1: items nemusi byt list (muze to byt generator) -> nepouzivej items[i:i+size].
    # NAPOVEDA 2: plni si pomocny `batch` a kdyz je plny -> `yield batch` a zaloz novy.
    # NAPOVEDA 3: nezapomen na zbytek po skonceni cyklu.
    raise NotImplementedError("chunked")
    yield  # noqa - tento radek z funkce dela generator (smaz ho, az budes psat vlastni telo)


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
        # NAPOVEDA: Decimal(str(amount)).quantize(Decimal("0.01")); currency.upper()
        raise NotImplementedError("Money.__init__")

    def __repr__(self) -> str:
        # NAPOVEDA: presny format najdes v Examples nahore.
        raise NotImplementedError("Money.__repr__")

    def __str__(self) -> str:
        # NAPOVEDA: "12.50 CZK"
        raise NotImplementedError("Money.__str__")

    def __eq__(self, other: object) -> bool:
        # NAPOVEDA: pro ne-Money vrat NotImplemented (ne False!). Porovnej tuple (amount, currency).
        raise NotImplementedError("Money.__eq__")

    def __hash__(self) -> int:
        # NAPOVEDA: hash((...)) ze stejnych hodnot, ktere porovnava __eq__.
        raise NotImplementedError("Money.__hash__")

    def _check_currency(self, other: Money) -> None:
        # NAPOVEDA: ruzne meny -> ValueError. Pomocna "privatni" metoda pro __add__ a __lt__.
        raise NotImplementedError("Money._check_currency")

    def __add__(self, other: object) -> Money:
        # NAPOVEDA: vrat NOVY Money objekt, neupravuj self.
        raise NotImplementedError("Money.__add__")

    def __radd__(self, other: object) -> Money:
        # NAPOVEDA: sum() zacina od 0 -> 0 + Money. Kdyz other == 0, vrat self.
        raise NotImplementedError("Money.__radd__")

    def __lt__(self, other: object) -> bool:
        raise NotImplementedError("Money.__lt__")

    def __bool__(self) -> bool:
        # NAPOVEDA: Money(0, ...) ma byt "falsy".
        raise NotImplementedError("Money.__bool__")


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
        raise NotImplementedError("RowBatch.__init__")

    def __len__(self) -> int:
        raise NotImplementedError("RowBatch.__len__")

    def __iter__(self) -> Iterator[dict[str, Any]]:
        # NAPOVEDA: vestavena funkce iter(...)
        raise NotImplementedError("RowBatch.__iter__")

    def __getitem__(self, index: int) -> dict[str, Any]:
        raise NotImplementedError("RowBatch.__getitem__")

    def __contains__(self, transaction_id: object) -> bool:
        # NAPOVEDA: any(... for row in ...)
        raise NotImplementedError("RowBatch.__contains__")
