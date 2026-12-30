"""Lekce 07 -- referencni testy ke ``kod.py`` (reseni cviceni na psani testu).

Bezi i proti "mutantum" (kopie kodu s chybou): promenna prostredi ``KOD_VARIANT``.
Kontrolu, ze tyto testy vsechny mutanty chytaji, dela ``test_07_mutants_are_catchable.py``.
"""

from __future__ import annotations

import os
import subprocess
import sys
from decimal import Decimal
from pathlib import Path
from types import ModuleType

import pytest

from tests._mutants import VARIANT_ENV, load_variant, variant_script


@pytest.fixture(scope="module")
def m() -> ModuleType:
    return load_variant(os.getenv(VARIANT_ENV, "kod"))


@pytest.fixture
def cart(m: ModuleType):
    return m.Cart()


@pytest.fixture
def prices_file(tmp_path: Path) -> Path:
    path = tmp_path / "prices.csv"
    path.write_text("sku,price\na,10.00\nb,5.00\n", encoding="utf-8")
    return path


@pytest.fixture
def script(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return variant_script(os.getenv(VARIANT_ENV, "kod"), tmp_path_factory.mktemp("script"))


def run_cli(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True, timeout=60)


# --- apply_discount ---------------------------------------------------------


def test_apply_discount_takes_percent_off(m: ModuleType) -> None:
    assert m.apply_discount(Decimal("100.00"), 25) == Decimal("75.00")


@pytest.mark.parametrize(
    ("price", "percent", "expected"),
    [
        ("100.00", 0, "100.00"),
        ("100.00", 100, "0.00"),
        ("19.99", 10, "17.99"),
        ("10.05", 50, "5.03"),  # 5.025 -> pulka nahoru
    ],
)
def test_apply_discount_edge_cases_and_rounding(m: ModuleType, price: str, percent: int, expected: str) -> None:
    assert m.apply_discount(Decimal(price), percent) == Decimal(expected)


@pytest.mark.parametrize("percent", [-1, 101])
def test_apply_discount_rejects_percent_out_of_range(m: ModuleType, percent: int) -> None:
    with pytest.raises(ValueError, match="percent"):
        m.apply_discount(Decimal("10.00"), percent)


# --- normalize_sku ----------------------------------------------------------


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("abc", "ABC"), ("  abc  ", "ABC"), ("a b", "A-B"), ("a_b", "A-B")],
)
def test_normalize_sku_cleans_input(m: ModuleType, raw: str, expected: str) -> None:
    assert m.normalize_sku(raw) == expected


@pytest.mark.parametrize("raw", ["", "   "])
def test_normalize_sku_rejects_empty(m: ModuleType, raw: str) -> None:
    with pytest.raises(ValueError):
        m.normalize_sku(raw)


# --- Cart -------------------------------------------------------------------


def test_cart_merges_same_sku_and_totals(cart) -> None:
    cart.add("a", Decimal("2.50"), qty=2)
    cart.add("A ", Decimal("2.50"))

    assert cart.items == {"A": 3}
    assert cart.total() == Decimal("7.50")


def test_cart_total_of_empty_cart_is_zero(cart) -> None:
    assert cart.total() == Decimal("0.00")


@pytest.mark.parametrize("qty", [0, -1])
def test_cart_rejects_non_positive_qty(cart, qty: int) -> None:
    with pytest.raises(ValueError, match="qty"):
        cart.add("a", Decimal("1.00"), qty=qty)


def test_cart_items_returns_a_copy(cart) -> None:
    cart.add("a", Decimal("1.00"))

    cart.items["A"] = 99

    assert cart.items == {"A": 1}


# --- read_prices ------------------------------------------------------------


def test_read_prices_skips_invalid_rows(m: ModuleType, tmp_path: Path) -> None:
    csv_file = tmp_path / "prices.csv"
    csv_file.write_text('sku,price\na_1,"1,50"\nb,2.00\n,3.00\nc,abc\n', encoding="utf-8")

    assert m.read_prices(csv_file) == {"A-1": Decimal("1.50"), "B": Decimal("2.00")}


# --- INTEGRACNI testy: vic casti dohromady (soubor + cenik + kosik + sleva), stale v jednom procesu -----


@pytest.mark.integration
def test_checkout_totals_order_with_discount(m: ModuleType, prices_file: Path) -> None:
    assert m.checkout(prices_file, "a:2,b", 10) == Decimal("22.50")


@pytest.mark.integration
def test_checkout_default_qty_is_one_and_ignores_case(m: ModuleType, prices_file: Path) -> None:
    assert m.checkout(prices_file, "A, B") == Decimal("15.00")


@pytest.mark.integration
def test_checkout_rejects_unknown_sku(m: ModuleType, prices_file: Path) -> None:
    with pytest.raises(ValueError, match="unknown sku: X"):
        m.checkout(prices_file, "a,x")


@pytest.mark.integration
def test_main_prints_total_and_returns_zero(
    m: ModuleType, prices_file: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = m.main(["--prices", str(prices_file), "--order", "a:2,b", "--discount", "10"])

    captured = capsys.readouterr()
    assert code == 0
    assert captured.out == "TOTAL 22.50\n"


@pytest.mark.integration
def test_main_reports_error_on_stderr_and_returns_one(
    m: ModuleType, prices_file: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = m.main(["--prices", str(prices_file), "--order", "x"])

    captured = capsys.readouterr()
    assert code == 1
    assert "ERROR: unknown sku: X" in captured.err
    assert captured.out == ""


# --- E2E testy: cely program jako skutecny proces, skutecne soubory, jen vstup a vystup ---------------


@pytest.mark.e2e
def test_cli_prints_total(script: Path, prices_file: Path) -> None:
    result = run_cli(script, "--prices", str(prices_file), "--order", "a:2,b", "--discount", "10")

    assert result.returncode == 0
    assert result.stdout.strip() == "TOTAL 22.50"


@pytest.mark.e2e
def test_cli_fails_on_unknown_sku(script: Path, prices_file: Path) -> None:
    result = run_cli(script, "--prices", str(prices_file), "--order", "x")

    assert result.returncode == 1
    assert "unknown sku: X" in result.stderr
    assert result.stdout == ""


@pytest.mark.e2e
def test_cli_without_arguments_shows_usage(script: Path) -> None:
    result = run_cli(script)

    assert result.returncode == 2
    assert "usage" in result.stderr.lower()
