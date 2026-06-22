#!/usr/bin/env python3
"""Parse AR/system errors from sys_error.xml + error HTML into error-index.json."""

from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import make_soup, rel_path, text_of
from help_paths import DEFAULT_HELP_ROOT, SYS_ERROR_XML
from project_version import AS_HELP_SOURCE_VERSION

DEFAULT_OUTPUT = PROJECT_ROOT / "knowledge" / "error-index.json"

_LABELS = {
    "error code": "errorCode",
    "short text": "shortText",
    "error description": "description",
    "trouble shooting suggestion": "troubleshooting",
}


def parse_error_number_heading(text: str) -> tuple[str, str]:
    """Extract numeric id and hex from 'Error number: 2073 (16#819)'."""
    match = re.search(r"Error number:\s*(\d+)\s*(?:\(([^)]+)\))?", text, re.IGNORECASE)
    if not match:
        return "", ""
    return match.group(1), (match.group(2) or "").strip()


def parse_error_html(path: Path) -> dict[str, str]:
    soup = make_soup(path)
    h1 = soup.find("h1")
    number, hex_value = parse_error_number_heading(text_of(h1))

    fields = {value: "" for value in _LABELS.values()}
    for table in soup.find_all("table"):
        rows = table.find_all("tr")
        if len(rows) < 2:
            continue
        label = text_of(rows[0]).lower()
        key = _LABELS.get(label)
        if key is None:
            continue
        fields[key] = text_of(rows[1])

    return {
        "id": number,
        "hex": hex_value,
        "shortText": fields["shortText"],
        "description": fields["description"],
        "troubleshooting": fields["troubleshooting"],
        "errorCode": fields["errorCode"],
    }


def iter_error_pages(root: ET.Element) -> list[dict[str, str]]:
    pages: list[dict[str, str]] = []
    for section in root.findall(".//Section"):
        group = section.get("Text", "").strip()
        for page in section.findall("Page"):
            file_path = page.get("File", "").strip()
            if not file_path or not file_path.startswith("files/syserror_"):
                continue
            identifiers = page.find("Identifiers")
            help_id = ""
            if identifiers is not None:
                help_el = identifiers.find("HelpID")
                if help_el is not None:
                    help_id = help_el.get("Value", "").strip()
            pages.append(
                {
                    "group": group,
                    "file": file_path,
                    "helpId": help_id,
                    "label": page.get("Text", "").strip(),
                }
            )
    return pages


def main() -> int:
    help_root = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_HELP_ROOT
    output = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_OUTPUT

    xml_path = help_root / SYS_ERROR_XML
    if not xml_path.exists():
        print(f"sys_error.xml not found: {xml_path}", file=sys.stderr)
        return 1

    root = ET.parse(xml_path).getroot()
    top_section = root.find("Section")
    if top_section is None:
        print("No top Section in sys_error.xml", file=sys.stderr)
        return 1

    sys_error_root = xml_path.parent
    errors: dict[str, dict] = {}
    skipped = 0

    for page in iter_error_pages(top_section):
        html_path = sys_error_root / page["file"]
        if not html_path.exists():
            skipped += 1
            continue
        parsed = parse_error_html(html_path)
        error_id = parsed.get("id") or page["label"].strip()
        if not error_id:
            skipped += 1
            continue
        errors[error_id] = {
            **parsed,
            "id": error_id,
            "helpId": page["helpId"],
            "group": page["group"],
            "sourcePath": rel_path(help_root, html_path),
        }

    knowledge = {
        "version": AS_HELP_SOURCE_VERSION,
        "source": {
            "product": "B&R Automation Runtime system errors",
            "documentationVersion": AS_HELP_SOURCE_VERSION,
            "pathHint": str(SYS_ERROR_XML.parent).replace("\\", "/"),
        },
        "errorCount": len(errors),
        "errors": dict(sorted(errors.items(), key=lambda item: int(item[0]) if item[0].isdigit() else item[0])),
    }

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(knowledge, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Parsed {len(errors)} system errors -> {output}")
    if skipped:
        print(f"Skipped {skipped} entries (missing html or empty id)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
