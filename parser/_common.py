"""Shared HTML parsing helpers for B&R Help knowledge extraction."""

from __future__ import annotations

import re
from pathlib import Path

from bs4 import BeautifulSoup, Tag

# <p> classes that are never the function summary.
_NON_SUMMARY_CLASSES = {"redundancy", "tips", "important", "syntax", "note"}


def text_of(element: Tag | None) -> str:
    """Collapse an element's text into a single clean line."""
    if element is None:
        return ""
    return re.sub(r"\s+", " ", element.get_text(" ", strip=True)).strip()


def make_soup(path: Path) -> BeautifulSoup:
    return BeautifulSoup(path.read_text(encoding="utf-8", errors="replace"), "lxml")


def rel_path(help_root: Path, path: Path) -> str:
    try:
        return str(path.relative_to(help_root)).replace("\\", "/")
    except ValueError:
        return str(path).replace("\\", "/")


def extract_summary(soup: BeautifulSoup) -> str:
    """First meaningful <p> after the <h1> heading."""
    h1 = soup.find("h1")
    if h1 is None:
        return ""
    for par in h1.find_all_next("p", limit=6):
        classes = set(par.get("class") or [])
        if classes & _NON_SUMMARY_CLASSES:
            continue
        text = text_of(par)
        if text:
            return text
    return ""


def extract_syntax(soup: BeautifulSoup) -> str:
    return text_of(soup.find("span", class_="syntax"))


def parse_parameter_table(soup: BeautifulSoup) -> list[dict[str, str]]:
    """Parse a B&R `parameter_tab` table: I/O | Parameter | Data type | Description."""
    table = soup.find("table", class_="parameter_tab")
    if table is None:
        return []
    params: list[dict[str, str]] = []
    for row in table.find_all("tr"):
        if row.find("th") is not None:
            continue  # header row
        cells = row.find_all("td", class_="parameter_tab")
        if len(cells) < 4:
            cells = row.find_all("td")
        if len(cells) < 4:
            continue
        name = text_of(cells[1])
        if not name:
            continue
        params.append(
            {
                "direction": text_of(cells[0]),
                "name": name,
                "type": text_of(cells[2]),
                "description": text_of(cells[3]),
            }
        )
    return params
