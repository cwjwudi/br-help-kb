#!/usr/bin/env python3
"""B&R Help knowledge-base MCP server (libraries + system errors)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(PROJECT_ROOT))

from kb import HelpKnowledgeBase
from project_version import AS_HELP_SOURCE_VERSION, PROJECT_VERSION

try:
    from mcp.server.fastmcp import FastMCP
except ImportError:
    print("Missing dependency: pip install mcp", file=sys.stderr)
    raise

mcp = FastMCP("br-help-kb")
kb = HelpKnowledgeBase()


def _dump(data: object) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)


@mcp.tool()
def lib_get_object(name: str, library: str = "") -> str:
    """Get a B&R library function or function block: parameters, syntax, summary."""
    result = kb.get_object(name, library=library or None)
    if not result:
        return _dump(
            {
                "error": f"Object not found: {name}",
                "hint": "Use lib_search or lib_list to browse available library objects.",
            }
        )
    return _dump(result)


@mcp.tool()
def lib_search(query: str, kind: str = "", limit: int = 30) -> str:
    """Search library functions/function blocks by keyword."""
    results = kb.search_objects(query, kind=kind or None, limit=limit)
    return _dump({"query": query, "count": len(results), "results": results})


@mcp.tool()
def lib_list(library: str = "") -> str:
    """List libraries, or list objects within one library."""
    if library:
        objects = kb.list_objects(library=library)
        if not objects:
            return _dump({"error": f"Library not found or empty: {library}"})
        return _dump({"library": library, "count": len(objects), "objects": objects})
    libraries = kb.list_libraries()
    return _dump({"count": len(libraries), "libraries": libraries})


@mcp.tool()
def error_lookup(error_id: str) -> str:
    """Look up an AR/system error number by id."""
    result = kb.lookup_error(error_id)
    if not result:
        return _dump(
            {
                "error": f"Error number not found: {error_id}",
                "hint": "Use error_search to browse system error texts.",
            }
        )
    return _dump(result)


@mcp.tool()
def error_search(query: str, limit: int = 30) -> str:
    """Search AR/system errors by text, hex, or group."""
    results = kb.search_errors(query, limit=limit)
    return _dump({"query": query, "count": len(results), "results": results})


@mcp.tool()
def get_version() -> str:
    """Get project release and B&R Help source version."""
    return _dump(
        {
            "projectVersion": PROJECT_VERSION,
            "helpSourceVersion": AS_HELP_SOURCE_VERSION,
            "knowledgeVersion": kb.version,
            "libraryCount": len(kb.libraries),
            "objectCount": len(kb.object_index),
            "errorCount": len(kb.errors),
        }
    )


if __name__ == "__main__":
    mcp.run()
