#!/usr/bin/env python3
"""CLI for testing the B&R Help knowledge base without MCP."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(PROJECT_ROOT))

from kb import HelpKnowledgeBase
from project_version import AS_HELP_SOURCE_VERSION, PROJECT_VERSION


def main() -> int:
    parser = argparse.ArgumentParser(description="Query B&R Help knowledge base")
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {PROJECT_VERSION} (Help {AS_HELP_SOURCE_VERSION})",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    lib_list_p = sub.add_parser("lib-list", help="List libraries or objects in one library")
    lib_list_p.add_argument("--library", default="")

    lib_get_p = sub.add_parser("lib-get", help="Get one library object")
    lib_get_p.add_argument("name")
    lib_get_p.add_argument("--library", default="")

    lib_search_p = sub.add_parser("lib-search", help="Search libraries and library objects")
    lib_search_p.add_argument("query")
    lib_search_p.add_argument("--kind", default="")
    lib_search_p.add_argument("--library", default="")
    lib_search_p.add_argument("--objects-only", action="store_true")
    lib_search_p.add_argument("--limit", type=int, default=30)

    error_p = sub.add_parser("error", help="Look up one system error")
    error_p.add_argument("id")

    error_search_p = sub.add_parser("error-search", help="Search system errors")
    error_search_p.add_argument("query")
    error_search_p.add_argument("--limit", type=int, default=20)

    version_p = sub.add_parser("version", help="Show version info")
    _ = version_p

    args = parser.parse_args()
    kb = HelpKnowledgeBase()

    if args.command == "lib-list":
        if args.library:
            lib = kb.resolve_library(args.library)
            if lib is None:
                print(json.dumps({"error": f"Library not found: {args.library}"}, ensure_ascii=False, indent=2))
                return 1
            data = {
                "library": lib.get("name", ""),
                "folder": lib.get("folder", ""),
                "summary": lib.get("summary", ""),
                "count": len(kb.list_objects(library=args.library)),
                "objects": kb.list_objects(library=args.library),
            }
        else:
            data = {"count": len(kb.list_libraries()), "libraries": kb.list_libraries()}
        print(json.dumps(data, ensure_ascii=False, indent=2))
    elif args.command == "lib-get":
        data = kb.get_object(args.name, library=args.library or None)
        if not data:
            print(f"Object not found: {args.name}", file=sys.stderr)
            return 1
        print(json.dumps(data, ensure_ascii=False, indent=2))
    elif args.command == "lib-search":
        objects = kb.search_objects(
            args.query,
            kind=args.kind or None,
            library=args.library or None,
            limit=args.limit,
        )
        payload: dict[str, object] = {
            "query": args.query,
            "objectCount": len(objects),
            "objects": objects,
        }
        if not args.objects_only:
            libraries = kb.search_libraries(args.query, limit=min(args.limit, 30))
            payload["libraryCount"] = len(libraries)
            payload["libraries"] = libraries
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    elif args.command == "error":
        data = kb.lookup_error(args.id)
        if not data:
            print(f"Error not found: {args.id}", file=sys.stderr)
            return 1
        print(json.dumps(data, ensure_ascii=False, indent=2))
    elif args.command == "error-search":
        data = kb.search_errors(args.query, limit=args.limit)
        print(json.dumps(data, ensure_ascii=False, indent=2))
    elif args.command == "version":
        print(
            json.dumps(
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
                },
                ensure_ascii=False,
                indent=2,
            )
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
