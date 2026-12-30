"""Lekce 01 -- Python basics, jednoduse (referencni reseni)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any


def greet(name: str, greeting: str = "Ahoj") -> str:
    """Vrati pozdrav ``"<greeting>, <name>!"``."""
    return f"{greeting}, {name}!"


def average(numbers: list[float]) -> float:
    """Vrati prumer cisel. Pro prazdny seznam ``0.0``."""
    if not numbers:
        return 0.0
    return sum(numbers) / len(numbers)


def even_numbers(numbers: list[int]) -> list[int]:
    """Vrati jen suda cisla ze seznamu."""
    result = []
    for n in numbers:
        if n % 2 == 0:
            result.append(n)
    return result


def word_lengths(words: list[str]) -> dict[str, int]:
    """Vrati slovnik ``{slovo: delka}``."""
    result = {}
    for word in words:
        result[word] = len(word)
    return result


def count_letter(text: str, letter: str) -> int:
    """Spocita vyskyt pismene bez ohledu na velikost."""
    return text.lower().count(letter.lower())


def safe_divide(a: float, b: float) -> float | None:
    """Vrati ``a / b`` nebo ``None`` pri deleni nulou."""
    if b == 0:
        return None
    return a / b


def join_names(*names: str, separator: str = ", ") -> str:
    """Spoji jmena oddelovacem."""
    return separator.join(names)


def format_options(**options: object) -> str:
    """Vrati ``"klic=hodnota"`` serazene podle klice."""
    return ", ".join(f"{key}={value}" for key, value in sorted(options.items()))


def apply_twice(func: Callable[[Any], Any], value: Any) -> Any:
    """Zavola ``func`` dvakrat po sobe."""
    return func(func(value))


def shout(func: Callable[..., str]) -> Callable[..., str]:
    """Obalovac: vysledek funkce prevede na velka pismena."""

    def wrapper(*args: Any, **kwargs: Any) -> str:
        return func(*args, **kwargs).upper()

    return wrapper


def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Obalovac: pocita volani do atributu ``calls``."""

    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.calls += 1
        return func(*args, **kwargs)

    wrapper.calls = 0
    return wrapper
