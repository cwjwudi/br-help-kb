"""Central configuration of B&R Help source paths and library discovery."""

from __future__ import annotations

from pathlib import Path

# Default Help root on this build machine. Override with argv[1] on other setups
# (e.g. "D:/BRAutomation/AS65/AS6/Help-en").
DEFAULT_HELP_ROOT = Path(r"C:\Program Files (x86)\BRAutomation\AS6\Help-en")

# Subpaths inside the Help root.
LIBRARIES_SUBDIR = Path("Data/libraries")
SYS_ERROR_XML = Path("Data/diagnostics_support/sys_error/sys_error.xml")

# Meta folders under Data/libraries that are not PLC libraries.
SKIP_LIBRARY_FOLDERS = frozenset(
    {
        "libraries",
        "libraries_reaction_technology",
    }
)

# Legacy alias kept for tests and docs that reference the first curated batch.
COMMON_LIBRARIES = [
    "standard",
    "operator",
    "runtime",
    "brsystem",
    "asbrstr",
    "asbrwstr",
    "asbrmath",
    "astime",
    "asiodiag",
    "asio",
    "dataobj",
    "fileio",
    "asmem",
    "assem",
    "asarcfg",
    "sys_lib",
    "ashw",
]


def discover_library_folders(libraries_root: Path) -> list[str]:
    """Return all Help library folder names that contain at least one *.xml TOC."""
    folders: list[str] = []
    if not libraries_root.is_dir():
        return folders
    for lib_dir in sorted(libraries_root.iterdir()):
        if not lib_dir.is_dir():
            continue
        if lib_dir.name in SKIP_LIBRARY_FOLDERS:
            continue
        if any(lib_dir.glob("*.xml")):
            folders.append(lib_dir.name)
    return folders
