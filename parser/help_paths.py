"""Central configuration of B&R Help source paths and the curated library set.

Only the *build* step (parsers) needs a local Help installation. The generated
knowledge JSON is committed, so the MCP server / CLI work on any machine without
Help installed. The Help install path differs per machine, so it can always be
overridden via the parser's first CLI argument.
"""

from __future__ import annotations

from pathlib import Path

# Default Help root on this build machine. Override with argv[1] on other setups
# (e.g. "D:/BRAutomation/AS65/AS6/Help-en").
DEFAULT_HELP_ROOT = Path(r"C:\Program Files (x86)\BRAutomation\AS6\Help-en")

# Subpaths inside the Help root.
LIBRARIES_SUBDIR = Path("Data/libraries")
SYS_ERROR_XML = Path("Data/diagnostics_support/sys_error/sys_error.xml")

# First batch: commonly used libraries for ST/C development.
# Folder names under Data/libraries (verified present in AS 6.5.1 Help).
COMMON_LIBRARIES = [
    "standard",   # IEC standard functions/FBs (TON, CTU, ...)
    "operator",   # IEC operators
    "runtime",    # Runtime
    "brsystem",   # BrSystem
    "asbrstr",    # AsBrStr  - string conversion
    "asbrwstr",   # AsBrWStr - wide string
    "asbrmath",   # AsBrMath - math
    "astime",     # AsTime   - time/date
    "asiodiag",   # AsIODiag - I/O diagnostics
    "asio",       # AsIO
    "dataobj",    # DataObj  - data objects
    "fileio",     # FileIO
    "asmem",      # AsMem    - memory
    "assem",      # AsSem    - semaphores
    "asarcfg",    # AsArCfg  - AR configuration
    "sys_lib",    # SYS_lib
    "ashw",       # AsHW     - hardware info
]
