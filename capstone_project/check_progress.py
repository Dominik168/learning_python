#!/usr/bin/env python3
"""check_progress.py — rychlý přehled, kolik testů prochází.

Spuštění: python3 check_progress.py
"""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/", "-q", "--no-header"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )

    summary_line = ""
    for line in result.stdout.splitlines():
        if re.search(r"\bin \d+(\.\d+)?s\b", line):
            summary_line = line

    def extract(word: str) -> int:
        m = re.search(r"(\d+)\s+" + word, summary_line)
        return int(m.group(1)) if m else 0

    passed = extract("passed")
    failed = extract("failed")
    errors = extract("error")
    total = passed + failed + errors

    print(f"Progress: {passed}/{total} testů prochází")
    if failed or errors:
        print(f"  ({failed} failed, {errors} error)")
        print()
        print("Detail: pytest tests/ -v")
    else:
        print("Hotovo! Všechny testy prochází.")


if __name__ == "__main__":
    main()
