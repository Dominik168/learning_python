"""Lekce 07 -- CVICENI: napis testy ke ``src/07_writing_tests/kod.py`` na TRECH urovnich.

* unit        -- jedna funkce nebo trida (apply_discount, normalize_sku, Cart, read_prices),
* integracni  -- vic casti dohromady v jednom procesu (checkout = soubor + cenik + kosik + sleva; main s capsys),
* e2e         -- cely program jako skutecny proces (subprocess): jen argumenty, stdout, stderr, navratovy kod.

Postup: precti ``theory/07_writing_tests.html`` a ``kod.py`` (docstringy rikaji, co ma kod delat).
Pak nahrad v kazdem testu radek ``pytest.fail(...)`` svym testem. Prvni test je hotovy jako vzor.

    pytest tests/exercises/test_07_writing_tests.py -v
    pytest tests/exercises/test_07_writing_tests.py -m integration -v    # jen integracni
    pytest tests/exercises/test_07_writing_tests.py -m e2e -v            # jen e2e

Druhy soubor (``test_07_writing_tests_detect_bugs.py``) pusti tvoje testy proti verzim kodu
s umyslnou chybou a over, ze je chytis. Spust ho az kdyz jsou tvoje testy zelene:

    pytest tests/exercises/test_07_writing_tests_detect_bugs.py -v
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
    """HOTOVO: cenik ``prices.csv`` se zbozim ``a`` (10.00) a ``b`` (5.00)."""
    path = tmp_path / "prices.csv"
    path.write_text("sku,price\na,10.00\nb,5.00\n", encoding="utf-8")
    return path


@pytest.fixture
def script(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """HOTOVO: cesta k ``kod.py``, ktery se da spustit jako program."""
    return variant_script(os.getenv(VARIANT_ENV, "kod"), tmp_path_factory.mktemp("script"))


def run_cli(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """HOTOVO: spusti program jako novy proces. Vysledek ma ``returncode``, ``stdout`` a ``stderr``."""
    return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True, timeout=60)


# --- apply_discount ---------------------------------------------------------


def test_apply_discount_takes_percent_off(m: ModuleType) -> None:
    """VZOR: 25 % z 100.00 je 75.00. Vsimni si Decimal ze stringu a assert na stejny typ."""
    assert m.apply_discount(Decimal("100.00"), 25) == Decimal("75.00")


def test_apply_discount_edge_cases_and_rounding(m: ModuleType) -> None:
    """TODO: pres @pytest.mark.parametrize vyzkousej (cena, procento, ocekavano):
    hranice 0 % a 100 %, bezny pripad (19.99 a 10 %) a zaokrouhleni pulky NAHORU
    (10.05 a 50 % -> 5.025 -> 5.03). Hint: parametrize("price, percent, expected", [...]).
    """
    pytest.fail("TODO: napis parametrizovany test")


def test_apply_discount_rejects_percent_out_of_range(m: ModuleType) -> None:
    """TODO: -1 a 101 musi vyhodit ValueError. Hint: with pytest.raises(ValueError): ..."""
    pytest.fail("TODO: napis test na vyjimku")


# --- normalize_sku ----------------------------------------------------------


def test_normalize_sku_cleans_input(m: ModuleType) -> None:
    """TODO: parametrize -- velka pismena, orezani okraju, mezera -> pomlcka, podtrzitko -> pomlcka."""
    pytest.fail("TODO: napis parametrizovany test")


def test_normalize_sku_rejects_empty(m: ModuleType) -> None:
    """TODO: prazdny retezec i retezec jen z mezer -> ValueError."""
    pytest.fail("TODO: napis test na vyjimku")


# --- Cart -------------------------------------------------------------------


def test_cart_merges_same_sku_and_totals(cart) -> None:
    """TODO: pridej dvakrat stejne zbozi (jednou jako "a", podruhe jako "A " s mezerou),
    over ``cart.items`` a ``cart.total()``. Fixture ``cart`` ti dava novy prazdny kosik.
    """
    pytest.fail("TODO: napis test")


def test_cart_total_of_empty_cart_is_zero(cart) -> None:
    """TODO: prazdny kosik ma total Decimal("0.00")."""
    pytest.fail("TODO: napis test")


def test_cart_rejects_non_positive_qty(cart) -> None:
    """TODO: pocet 0 a -1 -> ValueError (parametrize + pytest.raises)."""
    pytest.fail("TODO: napis test")


def test_cart_items_returns_a_copy(cart) -> None:
    """TODO: zmen vraceny slovnik (``cart.items["A"] = 99``) a over, ze kosik zustal stejny.
    Souvisi s lekci 00 (mutabilita a kopie).
    """
    pytest.fail("TODO: napis test")


# --- read_prices ------------------------------------------------------------


def test_read_prices_skips_invalid_rows(m: ModuleType, tmp_path: Path) -> None:
    """TODO: zapis do ``tmp_path / "prices.csv"`` cenik (hlavicka ``sku,price``) se ctyrmi radky:
    platny s desetinnou carkou ("1,50" v uvozovkach), platny s teckou, radek s prazdnym SKU
    a radek s cenou "abc". Over, ze vysledek obsahuje jen dva platne radky.
    Hint: ``tmp_path`` je docasna slozka, kterou pytest sam uklidi.
    """
    pytest.fail("TODO: napis test")


# --- INTEGRACNI testy: vic casti dohromady, stale v jednom procesu ----------
# Hint: fixture ``prices_file`` ti dava hotovy cenik (a = 10.00, b = 5.00). Oznac testy ``@pytest.mark.integration``.


@pytest.mark.integration
def test_checkout_totals_order_with_discount(m: ModuleType, prices_file: Path) -> None:
    """TODO: ``m.checkout(prices_file, "a:2,b", 10)`` -> (2 * 10 + 5) po 10% sleve = Decimal("22.50")."""
    pytest.fail("TODO: napis test")


@pytest.mark.integration
def test_checkout_default_qty_is_one_and_ignores_case(m: ModuleType, prices_file: Path) -> None:
    """TODO: objednavka ``"A, B"`` (velka pismena, mezera, bez poctu) -> kazde zbozi 1 kus = Decimal("15.00")."""
    pytest.fail("TODO: napis test")


@pytest.mark.integration
def test_checkout_rejects_unknown_sku(m: ModuleType, prices_file: Path) -> None:
    """TODO: objednavka s neznamym zbozim (napr. ``"a,x"``) -> ValueError se zpravou ``unknown sku: X``."""
    pytest.fail("TODO: napis test")


@pytest.mark.integration
def test_main_prints_total_and_returns_zero(
    m: ModuleType, prices_file: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """TODO: zavolej ``m.main(["--prices", str(prices_file), "--order", "a:2,b", "--discount", "10"])`` primo
    (bez novych procesu). Over navratovy kod 0 a ze ``capsys.readouterr().out`` je ``"TOTAL 22.50\\n"``.
    ``capsys`` je fixture, ktera zachyti, co program vypsal (``out`` = stdout, ``err`` = stderr).
    """
    pytest.fail("TODO: napis test")


@pytest.mark.integration
def test_main_reports_error_on_stderr_and_returns_one(
    m: ModuleType, prices_file: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """TODO: neznamy SKU (``--order x``) -> ``main`` vrati 1, chyba ``ERROR: unknown sku: X`` je na stderr
    a stdout je prazdny.
    """
    pytest.fail("TODO: napis test")


# --- E2E testy: cely program jako skutecny proces ---------------------------
# Hint: pouzij ``run_cli(script, "--prices", str(prices_file), ...)``. Oznac testy ``@pytest.mark.e2e``.
# E2E test zna jen to, co vidi uzivatel: argumenty dovnitr, stdout/stderr a navratovy kod ven.


@pytest.mark.e2e
def test_cli_prints_total(script: Path, prices_file: Path) -> None:
    """TODO: spust program s ``--order a:2,b --discount 10``; navratovy kod 0 a stdout je ``TOTAL 22.50``."""
    pytest.fail("TODO: napis test")


@pytest.mark.e2e
def test_cli_fails_on_unknown_sku(script: Path, prices_file: Path) -> None:
    """TODO: neznamy SKU -> navratovy kod 1, ``unknown sku: X`` ve stderr, stdout prazdny."""
    pytest.fail("TODO: napis test")


@pytest.mark.e2e
def test_cli_without_arguments_shows_usage(script: Path) -> None:
    """TODO: program bez argumentu -> kod 2 (tak koncil argparse) a ve stderr je text ``usage``."""
    pytest.fail("TODO: napis test")
