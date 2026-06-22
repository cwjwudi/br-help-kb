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
        skipped = kb.source.get("librariesSkipped", [])
        return _dump(
            {
                "error": f"Object not found: {name}",
                "hint": "Use lib_search or lib_list to browse available library objects.",
                "librariesIndexed": len(kb.libraries),
                "librariesSkippedWithoutFunctions": len(skipped),
            }
        )
    return _dump(result)


@mcp.tool()
def lib_search(
    query: str,
    kind: str = "",
    library: str = "",
    include_libraries: bool = True,
    limit: int = 30,
) -> str:
    """Search B&R libraries and/or library functions by keyword."""
    objects = kb.search_objects(
        query,
        kind=kind or None,
        library=library or None,
        limit=limit,
    )
    payload: dict[str, object] = {
        "query": query,
        "objectCount": len(objects),
        "objects": objects,
    }
    if include_libraries:
        libraries = kb.search_libraries(query, limit=min(limit, 30))
        payload["libraryCount"] = len(libraries)
        payload["libraries"] = libraries
    return _dump(payload)


@mcp.tool()
def lib_list(library: str = "") -> str:
    """List all indexed libraries, or list objects within one library."""
    if library:
        lib = kb.resolve_library(library)
        if lib is None:
            return _dump({"error": f"Library not found or empty: {library}"})
        objects = kb.list_objects(library=library)
        return _dump(
            {
                "library": lib.get("name", ""),
                "folder": lib.get("folder", ""),
                "summary": lib.get("summary", ""),
                "count": len(objects),
                "objects": objects,
            }
        )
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
            "indexMode": kb.source.get("indexMode", "unknown"),
            "libraryCount": len(kb.libraries),
            "objectCount": len(kb.object_index),
            "errorCount": len(kb.errors),
            "librariesScanned": len(kb.source.get("librariesScanned", [])),
            "librariesSkippedWithoutFunctions": len(kb.source.get("librariesSkipped", [])),
        }
    )


if __name__ == "__main__":
    mcp.run()
