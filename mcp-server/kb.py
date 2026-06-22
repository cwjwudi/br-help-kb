"""Shared knowledge-base access for MCP server and CLI."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

KNOWLEDGE_DIR = Path(__file__).resolve().parent.parent / "knowledge"


class HelpKnowledgeBase:
    def __init__(self, knowledge_dir: Path | None = None) -> None:
        base = knowledge_dir or KNOWLEDGE_DIR
        with open(base / "library-index.json", encoding="utf-8") as f:
            library_data = json.load(f)
        with open(base / "error-index.json", encoding="utf-8") as f:
            error_data = json.load(f)

        self.version = library_data.get("version", "")
        self.source = library_data.get("source", {})
        self.libraries: dict[str, dict] = library_data.get("libraries", {})
        self.object_index: list[dict] = library_data.get("objectIndex", [])
        self.errors: dict[str, dict] = error_data.get("errors", {})

        self._library_by_folder = {lib.get("folder", "").lower(): lib for lib in self.libraries.values()}
        self._object_lookup: dict[str, list[tuple[str, dict]]] = {}
        for lib_name, library in self.libraries.items():
            for obj in library.get("objects", []):
                key = obj["name"].lower()
                self._object_lookup.setdefault(key, []).append((lib_name, obj))

    def resolve_library(self, name: str) -> dict | None:
        if name in self.libraries:
            return self.libraries[name]
        lower = name.lower()
        for lib in self.libraries.values():
            if lib.get("name", "").lower() == lower or lib.get("folder", "").lower() == lower:
                return lib
        return self._library_by_folder.get(lower)

    def get_object(self, name: str, library: str | None = None) -> dict[str, Any] | None:
        key = name.lower().strip()
        matches = self._object_lookup.get(key, [])
        if library:
            lib = self.resolve_library(library)
            if lib is None:
                return None
            for lib_name, obj in matches:
                if lib_name == lib["name"]:
                    return self._wrap_object(lib, obj)
            return None
        if len(matches) == 1:
            lib_name, obj = matches[0]
            return self._wrap_object(self.libraries[lib_name], obj)
        if len(matches) > 1:
            return {
                "ambiguous": True,
                "object": name,
                "matches": [
                    {"library": lib_name, "folder": self.libraries[lib_name].get("folder", "")}
                    for lib_name, _ in matches
                ],
                "hint": "Provide library= to disambiguate.",
            }
        return None

    def _wrap_object(self, library: dict, obj: dict) -> dict[str, Any]:
        return {
            "library": library.get("name", ""),
            "folder": library.get("folder", ""),
            "object": obj,
        }

    def list_libraries(self) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        for library in sorted(self.libraries.values(), key=lambda item: item.get("name", "").lower()):
            items.append(
                {
                    "name": library.get("name", ""),
                    "folder": library.get("folder", ""),
                    "summary": library.get("summary", ""),
                    "objectCount": len(library.get("objects", [])),
                }
            )
        return items

    def list_objects(self, library: str | None = None) -> list[dict[str, Any]]:
        if library:
            lib = self.resolve_library(library)
            if lib is None:
                return []
            return [
                {
                    "library": lib.get("name", ""),
                    "name": obj.get("name", ""),
                    "kind": obj.get("kind", ""),
                    "summary": obj.get("summary", ""),
                    "parameterCount": len(obj.get("parameters", [])),
                }
                for obj in lib.get("objects", [])
            ]
        return list(self.object_index)

    def search_libraries(self, query: str, *, limit: int = 30) -> list[dict[str, Any]]:
        q = query.lower().strip()
        if not q:
            return []
        results: list[dict[str, Any]] = []
        for library in self.libraries.values():
            haystack = " ".join(
                [
                    library.get("name", ""),
                    library.get("folder", ""),
                    library.get("summary", ""),
                ]
            ).lower()
            if q in haystack:
                results.append(
                    {
                        "name": library.get("name", ""),
                        "folder": library.get("folder", ""),
                        "summary": library.get("summary", ""),
                        "objectCount": len(library.get("objects", [])),
                    }
                )
                if len(results) >= limit:
                    break
        return results

    def search_objects(
        self,
        query: str,
        *,
        kind: str | None = None,
        library: str | None = None,
        limit: int = 30,
    ) -> list[dict[str, Any]]:
        q = query.lower().strip()
        if not q:
            return []
        lib_filter = self.resolve_library(library) if library else None
        results: list[dict[str, Any]] = []
        for entry in self.object_index:
            if kind and entry.get("kind", "").lower() != kind.lower():
                continue
            if lib_filter is not None and entry.get("library", "") != lib_filter.get("name", ""):
                continue
            haystack = " ".join(
                [
                    entry.get("library", ""),
                    entry.get("folder", ""),
                    entry.get("object", ""),
                    entry.get("summary", ""),
                    entry.get("kind", ""),
                ]
            ).lower()
            if q in haystack:
                results.append(entry)
                if len(results) >= limit:
                    break
        return results

    def lookup_error(self, error_id: str) -> dict[str, Any] | None:
        key = error_id.strip()
        if key in self.errors:
            return self.errors[key]
        if key.isdigit():
            normalized = str(int(key))
            if normalized in self.errors:
                return self.errors[normalized]
        return None

    def search_errors(self, query: str, *, limit: int = 30) -> list[dict[str, Any]]:
        q = query.lower().strip()
        if not q:
            return []
        results: list[dict[str, Any]] = []
        for error in self.errors.values():
            haystack = " ".join(
                [
                    error.get("id", ""),
                    error.get("hex", ""),
                    error.get("shortText", ""),
                    error.get("description", ""),
                    error.get("troubleshooting", ""),
                    error.get("group", ""),
                ]
            ).lower()
            if q in haystack:
                results.append(error)
                if len(results) >= limit:
                    break
        return results

    def compact_name_key(self, name: str) -> str:
        return re.sub(r"[\s_-]+", "", name.lower())
