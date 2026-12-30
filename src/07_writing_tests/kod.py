"""Lekce 07 -- kod, ktery budes testovat (HOTOVY, neupravuj ho).

Mala "prodejni" knihovna: slevy, normalizace SKU, kosik, nacteni cenika z CSV a prikazova radka.
Testy se pisou na tri urovnich: unit (jedna funkce), integracni (vic casti dohromady) a e2e (cely program).
Tvoje testy pises do ``tests/exercises/test_07_writing_tests.py``.

Program se spousti takto (kod 0 = ok, 1 = chyba v datech, 2 = spatne argumenty)::

    python kod.py --prices ceny.csv --order "a:2,b" --discount 10
"""

from __future__ import annotations

import argparse
import csv
import sys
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


def checkout(prices_path: Path, order: str, discount_percent: int = 0) -> Decimal:
    """Nacte cenik, naplni kosik podle objednavky a vrati cenu po sleve.

    Parameters
    ----------
    prices_path : Path
        CSV cenik (viz ``read_prices``).
    order : str
        Polozky oddelene carkou: ``"a:2,b"`` = dva kusy ``a`` a jeden ``b`` (pocet je volitelny, default 1).
    discount_percent : int
        Sleva v procentech na celou objednavku.

    Raises
    ------
    ValueError
        Pro SKU, ktere neni v ceniku, nebo neplatny pocet.
    """
    prices = read_prices(prices_path)
    cart = Cart()
    for part in filter(None, (piece.strip() for piece in order.split(","))):
        sku, _, qty_text = part.partition(":")
        wanted = normalize_sku(sku)
        if wanted not in prices:
            raise ValueError(f"unknown sku: {wanted}")
        cart.add(wanted, prices[wanted], int(qty_text) if qty_text else 1)
    return apply_discount(cart.total(), discount_percent)


def main(argv: list[str] | None = None) -> int:
    """Prikazova radka: vypise ``TOTAL <castka>`` a vrati 0; pri chybe v datech napise ``ERROR: ...`` na stderr a vrati 1."""
    parser = argparse.ArgumentParser(description="Spocita cenu objednavky.")
    parser.add_argument("--prices", type=Path, required=True, help="CSV cenik se sloupci sku,price")
    parser.add_argument("--order", required=True, help='napr. "a:2,b"')
    parser.add_argument("--discount", type=int, default=0, help="sleva v procentech")
    args = parser.parse_args(argv)
    try:
        total = checkout(args.prices, args.order, args.discount)
    except ValueError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"TOTAL {total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
