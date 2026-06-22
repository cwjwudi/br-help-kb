#!/usr/bin/env python3
"""Parse curated B&R library Help (XML TOC + function HTML) into library-index.json."""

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
from help_paths import COMMON_LIBRARIES, DEFAULT_HELP_ROOT, LIBRARIES_SUBDIR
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


def is_function_section(text: str) -> bool:
    normalized = text.lower().strip()
    if "example" in normalized:
        return False
    if normalized in {"functions", "function blocks"}:
        return True
    return "function block" in normalized and "function" in normalized


def iter_function_pages(section: ET.Element) -> list[dict[str, str]]:
    pages: list[dict[str, str]] = []
    for page in section.findall(".//Page"):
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
            }
        )
    return pages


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

    fb_section = None
    for section in top_section.findall("Section"):
        if is_function_section(section.get("Text", "")):
            fb_section = section
            break
    if fb_section is None:
        return None

    objects: list[dict] = []
    for page in iter_function_pages(fb_section):
        html_path = lib_dir / page["file"]
        if not html_path.exists():
            continue
        soup = make_soup(html_path)
        summary = extract_summary(soup)
        function_name = normalize_function_name(page["text"], page["functionName"])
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

    summary = text_of(make_soup(lib_dir / f"{lib_dir.name}.html").find("p")) if (lib_dir / f"{lib_dir.name}.html").exists() else ""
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

    libraries: dict[str, dict] = {}
    missing: list[str] = []

    for folder in COMMON_LIBRARIES:
        lib_dir = libraries_root / folder
        if not lib_dir.is_dir():
            missing.append(folder)
            continue
        parsed = parse_library_xml(lib_dir, help_root)
        if parsed:
            libraries[parsed["name"]] = parsed

    function_count = sum(len(lib.get("objects", [])) for lib in libraries.values())
    knowledge = {
        "version": AS_HELP_SOURCE_VERSION,
        "source": {
            "product": "B&R Automation Studio Help",
            "documentationVersion": AS_HELP_SOURCE_VERSION,
            "pathHint": str(LIBRARIES_SUBDIR).replace("\\", "/"),
            "librariesRequested": COMMON_LIBRARIES,
            "librariesMissing": missing,
        },
        "libraryCount": len(libraries),
        "functionCount": function_count,
        "libraries": libraries,
        "objectIndex": build_object_index(libraries),
    }

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(knowledge, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Parsed {len(libraries)} libraries, {function_count} objects -> {output}")
    if missing:
        print(f"Missing library folders: {', '.join(missing)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
