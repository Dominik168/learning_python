"""Lekce 07 -- kod, ktery budes testovat (HOTOVY, neupravuj ho).

Mala "prodejni" knihovna: slevy, normalizace SKU, kosik a nacteni cenika z CSV.
Tvoje testy pises do ``tests/exercises/test_07_writing_tests.py``.
"""

from __future__ import annotations

import csv
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path

CENT = Decimal("0.01")


def apply_discount(price: Decimal, percent: int) -> Decimal:
    """Vrati cenu po sleve ``percent`` procent, zaokrouhlenou na 2 mista (pulka nahoru).

    Parameters
    ----------
    price : Decimal
        Puvodni cena.
    percent : int
        Sleva v procentech, 0 az 100 (obe hranice jsou platne).

    Raises
    ------
    ValueError
        Kdyz je ``percent`` mimo rozsah 0 az 100.
    """
    if percent < 0 or percent > 100:
        raise ValueError(f"percent must be between 0 and 100, got {percent}")
    discounted = price * (Decimal(100) - Decimal(percent)) / Decimal(100)
    return discounted.quantize(CENT, rounding=ROUND_HALF_UP)


def normalize_sku(sku: str) -> str:
    """Ocisti kod zbozi: orizne okraje, velka pismena, mezery a podtrzitka na pomlcky.

    Raises
    ------
    ValueError
        Kdyz je vysledek prazdny.
    """
    cleaned = sku.strip().upper().replace(" ", "-").replace("_", "-")
    if not cleaned:
        raise ValueError("sku must not be empty")
    return cleaned


class Cart:
    """Nakupni kosik: stejne SKU se scita, celkova cena je ``Decimal``."""

    def __init__(self) -> None:
        self._qty: dict[str, int] = {}
        self._prices: dict[str, Decimal] = {}

    def add(self, sku: str, unit_price: Decimal, qty: int = 1) -> None:
        """Prida zbozi. Kdyz uz v kosiku je, pocet se secte a plati posledni cena.

        Raises
        ------
        ValueError
            Kdyz ``qty`` neni kladne, nebo je SKU prazdne.
        """
        if qty <= 0:
            raise ValueError(f"qty must be positive, got {qty}")
        key = normalize_sku(sku)
        self._qty[key] = self._qty.get(key, 0) + qty
        self._prices[key] = unit_price

    @property
    def items(self) -> dict[str, int]:
        """Kopie obsahu kosiku: ``{sku: pocet}``. Zmena kopie kosik nezmeni."""
        return dict(self._qty)

    def total(self) -> Decimal:
        """Celkova cena zaokrouhlena na 2 mista. Prazdny kosik = ``Decimal("0.00")``."""
        amount = sum((self._qty[key] * self._prices[key] for key in self._qty), Decimal("0"))
        return amount.quantize(CENT, rounding=ROUND_HALF_UP)


def read_prices(path: Path) -> dict[str, Decimal]:
    """Nacte cenik z CSV se sloupci ``sku,price`` (desetinna carka je povolena).

    Radky s prazdnym SKU nebo neplatnou cenou preskoci.
    """
    prices: dict[str, Decimal] = {}
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            try:
                sku = normalize_sku(row["sku"] or "")
                prices[sku] = Decimal((row["price"] or "").strip().replace(",", "."))
            except (ValueError, InvalidOperation):
                continue
    return prices
