#!/usr/bin/env python3
"""Parse B&R library Help (XML TOC + function HTML) into library-index.json."""

from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import (
    extract_summary,
    extract_syntax,
    make_soup,
    parse_parameter_table,
    rel_path,
    text_of,
)
from help_paths import DEFAULT_HELP_ROOT, LIBRARIES_SUBDIR, discover_library_folders
from project_version import AS_HELP_SOURCE_VERSION

DEFAULT_OUTPUT = PROJECT_ROOT / "knowledge" / "library-index.json"


def normalize_function_name(text: str, fallback: str) -> str:
    text = text.strip()
    if text:
        return re.sub(r"\(\)$", "", text).strip()
    return fallback


def infer_kind(name: str, summary: str) -> str:
    haystack = f"{name} {summary}".lower()
    if "function block" in haystack:
        return "functionblock"
    return "function"


def resolve_external_xml(base_xml: Path, rel: str) -> Path:
    return (base_xml.parent / rel).resolve()


def collect_function_page_refs(xml_path: Path, visited: set[Path]) -> list[dict[str, str | Path]]:
    resolved = xml_path.resolve()
    if resolved in visited or not resolved.is_file():
        return []
    visited.add(resolved)

    root = ET.parse(resolved).getroot()
    pages: list[dict[str, str | Path]] = []
    base_dir = resolved.parent

    for page in root.findall(".//Page"):
        identifiers = page.find("Identifiers")
        if identifiers is None:
            continue
        library_el = identifiers.find("Library")
        if library_el is None:
            continue
        function_name = library_el.get("FunctionName", "").strip()
        if not function_name:
            continue
        pages.append(
            {
                "text": page.get("Text", "").strip(),
                "file": page.get("File", "").strip(),
                "functionName": function_name,
                "baseDir": base_dir,
            }
        )

    for ext in root.findall(".//ExternalSection"):
        rel = ext.get("XmlFile", "").strip()
        if rel:
            pages.extend(collect_function_page_refs(resolve_external_xml(resolved, rel), visited))

    return pages


def dedupe_function_pages(pages: list[dict[str, str | Path]]) -> list[dict[str, str | Path]]:
    deduped: list[dict[str, str | Path]] = []
    seen: set[str] = set()
    for page in pages:
        key = str(page["functionName"]).lower()
        if key in seen:
            continue
        seen.add(key)
        deduped.append(page)
    return deduped


def parse_library_xml(lib_dir: Path, help_root: Path) -> dict | None:
    xml_files = sorted(lib_dir.glob("*.xml"))
    if not xml_files:
        return None

    root = ET.parse(xml_files[0]).getroot()
    top_section = root.find("Section")
    if top_section is None:
        return None

    library_name = lib_dir.name
    identifiers = top_section.find("Identifiers")
    if identifiers is not None:
        library_el = identifiers.find("Library")
        if library_el is not None and library_el.get("Name"):
            library_name = library_el.get("Name", library_name)

    visited: set[Path] = set()
    page_refs = dedupe_function_pages(collect_function_page_refs(xml_files[0], visited))
    if not page_refs:
        return None

    objects: list[dict] = []
    for page in page_refs:
        html_path = Path(page["baseDir"]) / str(page["file"])
        if not html_path.is_file():
            html_path = lib_dir / str(page["file"])
        if not html_path.is_file():
            matches = list(lib_dir.rglob(Path(str(page["file"])).name))
            if matches:
                html_path = matches[0]
        if not html_path.is_file():
            continue

        soup = make_soup(html_path)
        summary = extract_summary(soup)
        function_name = normalize_function_name(str(page["text"]), str(page["functionName"]))
        objects.append(
            {
                "name": function_name,
                "kind": infer_kind(function_name, summary),
                "summary": summary,
                "parameters": parse_parameter_table(soup),
                "syntax": extract_syntax(soup),
                "sourcePath": rel_path(help_root, html_path),
            }
        )

    if not objects:
        return None

    summary_html = lib_dir / f"{lib_dir.name}.html"
    summary = ""
    if summary_html.is_file():
        summary = text_of(make_soup(summary_html).find("p"))
    return {
        "name": library_name,
        "folder": lib_dir.name,
        "summary": summary,
        "sourcePath": rel_path(help_root, xml_files[0]),
        "objects": sorted(objects, key=lambda item: item["name"].lower()),
    }


def build_object_index(libraries: dict[str, dict]) -> list[dict]:
    index: list[dict] = []
    for library in libraries.values():
        for obj in library.get("objects", []):
            index.append(
                {
                    "library": library["name"],
                    "folder": library["folder"],
                    "object": obj["name"],
                    "kind": obj["kind"],
                    "summary": obj.get("summary", ""),
                    "parameterCount": len(obj.get("parameters", [])),
                }
            )
    return sorted(index, key=lambda item: (item["library"].lower(), item["object"].lower()))


def main() -> int:
    help_root = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_HELP_ROOT
    output = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_OUTPUT
    libraries_root = help_root / LIBRARIES_SUBDIR

    library_folders = discover_library_folders(libraries_root)
    libraries: dict[str, dict] = {}
    skipped: list[str] = []

    for folder in library_folders:
        lib_dir = libraries_root / folder
        parsed = parse_library_xml(lib_dir, help_root)
        if parsed:
            libraries[parsed["name"]] = parsed
        else:
            skipped.append(folder)

    function_count = sum(len(lib.get("objects", [])) for lib in libraries.values())
    knowledge = {
        "version": AS_HELP_SOURCE_VERSION,
        "source": {
            "product": "B&R Automation Studio Help",
            "documentationVersion": AS_HELP_SOURCE_VERSION,
            "pathHint": str(LIBRARIES_SUBDIR).replace("\\", "/"),
            "indexMode": "all",
            "librariesScanned": library_folders,
            "librariesIndexed": sorted(lib.get("folder", "") for lib in libraries.values()),
            "librariesSkipped": skipped,
        },
        "libraryCount": len(libraries),
        "functionCount": function_count,
        "libraries": libraries,
        "objectIndex": build_object_index(libraries),
    }

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(knowledge, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Parsed {len(libraries)} libraries, {function_count} objects -> {output}")
    if skipped:
        print(f"Skipped {len(skipped)} library folders without indexed functions")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
