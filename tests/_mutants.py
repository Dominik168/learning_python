"""Pomucky lekce 07: "mutanty" -- kopie ``kod.py`` s jednou umyslnou chybou.

Dobry test pozna, ze se kod pokazil. Tady to overeme: tve testy pustime proti kazdemu
mutantovi a ocekavame, ze aspon jeden test selze.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from types import ModuleType

from tests._loader import SRC_DIR, load_module

ROOT = Path(__file__).resolve().parents[1]
LESSON = "07_writing_tests"
VARIANT_ENV = "KOD_VARIANT"

# nazev mutantu -> (puvodni text, nahrada); puvodni text musi v kod.py byt presne jednou
MUTANTS: dict[str, tuple[str, str]] = {
    "discount_rounds_half_even": (
        "return discounted.quantize(CENT, rounding=ROUND_HALF_UP)",
        'return discounted.quantize(CENT, rounding="ROUND_HALF_EVEN")',
    ),
    "discount_rejects_100": ("percent < 0 or percent > 100", "percent < 0 or percent >= 100"),
    "sku_keeps_underscore": ('.replace(" ", "-").replace("_", "-")', '.replace(" ", "-")'),
    "sku_does_not_strip": ("sku.strip().upper()", "sku.upper()"),
    "cart_overwrites_qty": ("self._qty.get(key, 0) + qty", "qty"),
    "cart_allows_zero_qty": ("if qty <= 0:", "if qty < 0:"),
    "cart_items_not_a_copy": ("return dict(self._qty)", "return self._qty"),
    "cart_total_ignores_qty": ("self._qty[key] * self._prices[key]", "self._prices[key]"),
    "read_prices_crashes_on_bad_row": ("except (ValueError, InvalidOperation):", "except KeyError:"),
    "checkout_ignores_discount": (
        "return apply_discount(cart.total(), discount_percent)",
        "return cart.total()",
    ),
    "checkout_accepts_unknown_sku": ("if wanted not in prices:", "if False:"),
    "checkout_default_qty_is_zero": ("int(qty_text) if qty_text else 1", "int(qty_text) if qty_text else 0"),
    "checkout_order_is_case_sensitive": ("wanted = normalize_sku(sku)", "wanted = sku"),
    "cli_ignores_discount_flag": (
        "checkout(args.prices, args.order, args.discount)",
        "checkout(args.prices, args.order)",
    ),
    "cli_returns_zero_on_error": ("return 1", "return 0"),
    "cli_total_without_label": ('print(f"TOTAL {total}")', "print(total)"),
}


def _mutated_source(name: str) -> str:
    old, new = MUTANTS[name]
    source = (SRC_DIR / LESSON / "kod.py").read_text(encoding="utf-8")
    assert source.count(old) == 1, f"mutant {name}: text {old!r} musi byt v kod.py presne jednou"
    return source.replace(old, new)


def load_variant(name: str) -> ModuleType:
    """Vrati spravny ``kod`` (``"kod"``) nebo mutanta s danym nazvem."""
    if name == "kod":
        return load_module(LESSON, "kod")
    module = ModuleType(f"kod_mutant_{name}")
    exec(compile(_mutated_source(name), str(SRC_DIR / LESSON / "kod.py"), "exec"), module.__dict__)
    return module


def variant_script(name: str, directory: Path) -> Path:
    """Cesta ke spustitelnemu ``kod.py`` (pro e2e testy); mutant se zapise do ``directory``."""
    if name == "kod":
        return SRC_DIR / LESSON / "kod.py"
    script = directory / "kod.py"
    script.write_text(_mutated_source(name), encoding="utf-8")
    return script


def run_suite(test_file: Path, variant: str) -> subprocess.CompletedProcess[str]:
    """Spusti ``test_file`` v novem pytestu nad danou variantou kodu."""
    env = {**os.environ, VARIANT_ENV: variant}
    return subprocess.run(
        [sys.executable, "-m", "pytest", str(test_file), "-q", "--tb=no", "-p", "no:cacheprovider", "-o", "addopts="],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
