"""Lekce 01 -- Python basics, jednoduse (CVICENI).

Dopis telo kazde funkce tak, aby prosly testy::

    pytest tests/exercises/test_01_python_basics.py -v

Jedna funkce po druhe, od nejjednodussi. Teorie: ``theory/01_python_basics.html``.
Do ``reseni.py`` se divej az kdyz jsi opravdu zaseknuta/zaseknuty.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any


def greet(name: str, greeting: str = "Ahoj") -> str:
    """Vrati pozdrav ``"<greeting>, <name>!"``.

    Examples
    --------
    >>> greet("Eva")
    'Ahoj, Eva!'
    >>> greet("Eva", "Dobry den")
    'Dobry den, Eva!'
    """
    # NAPOVEDA: f-string: f"{greeting}, {name}!"
    raise NotImplementedError("greet")


def average(numbers: list[float]) -> float:
    """Vrati prumer cisel. Pro prazdny seznam vrati ``0.0``.

    Examples
    --------
    >>> average([1, 2, 3])
    2.0
    """
    # NAPOVEDA 1: sum(numbers) a len(numbers).
    # NAPOVEDA 2: delit nulou nelze -- nejdriv zkontroluj prazdny seznam (if not numbers:).
    raise NotImplementedError("average")


def even_numbers(numbers: list[int]) -> list[int]:
    """Vrati jen suda cisla ze seznamu (v puvodnim poradi).

    Examples
    --------
    >>> even_numbers([1, 2, 3, 4])
    [2, 4]
    """
    # NAPOVEDA 1: for cyklus + if + result.append(...)
    # NAPOVEDA 2: sude cislo: n % 2 == 0.
    raise NotImplementedError("even_numbers")


def word_lengths(words: list[str]) -> dict[str, int]:
    """Vrati slovnik ``{slovo: delka}``.

    Examples
    --------
    >>> word_lengths(["kava", "caj"])
    {'kava': 4, 'caj': 3}
    """
    # NAPOVEDA: result = {}, pak v cyklu result[word] = len(word).
    raise NotImplementedError("word_lengths")


def count_letter(text: str, letter: str) -> int:
    """Spocita, kolikrat se ``letter`` vyskytuje v ``text`` (velka a mala pismena je jedno).

    Examples
    --------
    >>> count_letter("Banan", "a")
    2
    """
    # NAPOVEDA: text.lower() a metoda .count(...).
    raise NotImplementedError("count_letter")


def safe_divide(a: float, b: float) -> float | None:
    """Vrati ``a / b``. Kdyz je ``b`` nula, vrati ``None`` (misto chyby).

    Examples
    --------
    >>> safe_divide(10, 4)
    2.5
    >>> safe_divide(1, 0) is None
    True
    """
    # NAPOVEDA 1: if b == 0: return None
    # NAPOVEDA 2: nebo try/except ZeroDivisionError.
    raise NotImplementedError("safe_divide")


def join_names(*names: str, separator: str = ", ") -> str:
    """Spoji libovolny pocet jmen oddelovacem.

    Examples
    --------
    >>> join_names("Eva", "Jan", "Petr")
    'Eva, Jan, Petr'
    >>> join_names("Eva", "Jan", separator=" a ")
    'Eva a Jan'
    """
    # NAPOVEDA 1: *names uvnitr funkce je tuple vsech pozicnich argumentu.
    # NAPOVEDA 2: separator.join(names)
    raise NotImplementedError("join_names")


def format_options(**options: object) -> str:
    """Vrati ``"klic=hodnota"`` oddelene carkou, serazene podle klice.

    Examples
    --------
    >>> format_options(sep=";", header=True)
    'header=True, sep=;'
    >>> format_options()
    ''
    """
    # NAPOVEDA 1: **options uvnitr funkce je slovnik (dict).
    # NAPOVEDA 2: sorted(options.items()) da serazene dvojice (klic, hodnota).
    raise NotImplementedError("format_options")


def apply_twice(func: Callable[[Any], Any], value: Any) -> Any:
    """Zavola ``func`` dvakrat po sobe: ``func(func(value))``.

    Examples
    --------
    >>> apply_twice(lambda x: x + 1, 5)
    7
    """
    # NAPOVEDA: funkce je v Pythonu obycejna hodnota, da se predat jako argument a zavolat: func(...).
    raise NotImplementedError("apply_twice")


def shout(func: Callable[..., str]) -> Callable[..., str]:
    """OBALOVAC (dekorator): obali funkci, ktera vraci text, tak aby vracela VELKA PISMENA.

    Pouziti::

        @shout
        def greet(name):
            return f"ahoj {name}"

        greet("eva")   # 'AHOJ EVA'
    """
    # NAPOVEDA 1: uvnitr definuj vnitrni funkci: def wrapper(*args, **kwargs): ...
    # NAPOVEDA 2: wrapper zavola puvodni funkci func(*args, **kwargs), vysledek prevede na .upper() a vrati ho.
    # NAPOVEDA 3: shout na konci vrati wrapper (bez zavorek!): return wrapper
    raise NotImplementedError("shout")


def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """OBALOVAC (dekorator): pocita, kolikrat byla funkce zavolana. Pocet je v atributu ``calls``.

    Pouziti::

        @count_calls
        def add(a, b):
            return a + b

        add(1, 2); add(3, 4)
        add.calls   # 2
    """
    # NAPOVEDA 1: stejna kostra jako u shout: wrapper(*args, **kwargs) a na konci return wrapper.
    # NAPOVEDA 2: funkce je objekt, muzes ji dat atribut: wrapper.calls = 0 (pred return wrapper).
    # NAPOVEDA 3: ve wrapperu: wrapper.calls += 1, pak vrat vysledek puvodni funkce.
    raise NotImplementedError("count_calls")
