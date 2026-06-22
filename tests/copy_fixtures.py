#!/usr/bin/env python3
"""Copy Help HTML fixtures for offline parser tests (run on a machine with Help installed)."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "parser"))

from help_paths import DEFAULT_HELP_ROOT

FIXTURES = PROJECT_ROOT / "tests" / "fixtures"
HELP = DEFAULT_HELP_ROOT

FILES = [
    HELP / "Data/libraries/asbrstr/fbks/brsitoa.html",
    HELP / "Data/libraries/standard/fbks/ton.html",
    HELP / "Data/diagnostics_support/sys_error/files/syserror_br2000_2073.htm",
]


def main() -> int:
    FIXTURES.mkdir(parents=True, exist_ok=True)
    for src in FILES:
        if not src.exists():
            print(f"Missing: {src}", file=sys.stderr)
            return 1
        dst = FIXTURES / src.name
        shutil.copy2(src, dst)
        print(f"Copied {src.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
