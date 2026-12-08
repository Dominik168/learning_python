"""Ukaze progress cviceni: kolik testu v ``tests/exercises/`` prochazi, po lekcich.

Pouziti::

    python check_cviceni.py            # vsechny lekce
    python check_cviceni.py 00 03      # jen vybrane lekce (podle prefixu)
    python check_cviceni.py 04 -v      # + seznam padajicich testu a duvod
"""

from __future__ import annotations

import argparse
import contextlib
import io
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent
EXERCISES_DIR = ROOT / "tests" / "exercises"
BAR_WIDTH = 30


@dataclass
class LessonResult:
    """Vysledky testu jedne lekce."""

    passed: int = 0
    failed: list[tuple[str, str]] = field(default_factory=list)

    @property
    def total(self) -> int:
        return self.passed + len(self.failed)


class ResultCollector:
    """Pytest plugin: sbira vysledek kazdeho testu (faze ``call``, pripadne chybu v ``setup``)."""

    def __init__(self) -> None:
        self.lessons: dict[str, LessonResult] = defaultdict(LessonResult)

    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        if report.when == "setup" and report.passed:
            return
        if report.when == "teardown":
            return
        file_name, _, test_name = report.nodeid.partition("::")
        lesson = Path(file_name).stem.removeprefix("test_")
        result = self.lessons[lesson]
        if report.passed:
            result.passed += 1
        else:
            reason = (
                report.longrepr.reprcrash.message if hasattr(report.longrepr, "reprcrash") else str(report.longrepr)
            )
            result.failed.append((test_name, reason.splitlines()[0][:110]))


def _bar(done: int, total: int) -> str:
    filled = round(BAR_WIDTH * done / total) if total else 0
    return "#" * filled + "." * (BAR_WIDTH - filled)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("lessons", nargs="*", help="prefixy lekci, napr. 00 03")
    parser.add_argument("-v", "--verbose", action="store_true", help="vypsat padajici testy")
    args = parser.parse_args(argv)

    files = sorted(EXERCISES_DIR.glob("test_*.py"))
    if args.lessons:
        files = [f for f in files if any(f.stem.removeprefix("test_").startswith(p) for p in args.lessons)]
    if not files:
        print("Zadne odpovidajici lekce.")
        return 1

    print(f"Spoustim {len(files)} souboru s testy cviceni (lekce se Sparkem trvaji dele)...")
    collector = ResultCollector()
    with contextlib.redirect_stdout(io.StringIO()):  # vlastni vystup pytestu nas nezajima, jen vysledky
        pytest.main(
            [*map(str, files), "-p", "no:cacheprovider", "--tb=no", "-o", "addopts=", "-q"],
            plugins=[collector],
        )

    print()
    print(f"{'LEKCE':<30} {'PROGRESS':<{BAR_WIDTH + 2}} HOTOVO")
    print("-" * (BAR_WIDTH + 50))
    total_passed = total_tests = 0
    for lesson in sorted(collector.lessons):
        result = collector.lessons[lesson]
        total_passed += result.passed
        total_tests += result.total
        pct = 100 * result.passed / result.total if result.total else 0
        mark = "  HOTOVO" if result.passed == result.total else ""
        print(
            f"{lesson:<30} [{_bar(result.passed, result.total)}] {result.passed:>3}/{result.total:<3} {pct:5.1f}%{mark}"
        )
        if args.verbose:
            for test_name, reason in result.failed:
                print(f"    x {test_name}\n        {reason}")
    print("-" * (BAR_WIDTH + 50))
    pct_all = 100 * total_passed / total_tests if total_tests else 0
    print(f"{'CELKEM':<30} [{_bar(total_passed, total_tests)}] {total_passed:>3}/{total_tests:<3} {pct_all:5.1f}%")
    return 0


if __name__ == "__main__":
    sys.exit(main())
