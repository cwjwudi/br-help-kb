"""Single source of truth for project and knowledge-source versions."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
PROJECT_VERSION = (PROJECT_ROOT / "VERSION").read_text(encoding="utf-8").strip()

# B&R Automation Studio Help documentation version used to build the knowledge
# base (from Help-en/AH-VERSION on the build machine).
AS_HELP_SOURCE_VERSION = "6.5.1"
