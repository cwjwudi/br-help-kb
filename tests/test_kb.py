"""Tests for B&R Help knowledge base."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp-server"))
sys.path.insert(0, str(ROOT / "parser"))
sys.path.insert(0, str(ROOT))

from kb import HelpKnowledgeBase
from parse_libraries import parse_parameter_table
from parse_errors import parse_error_number_heading
from _common import make_soup, extract_summary, extract_syntax

FIXTURES = Path(__file__).parent / "fixtures"
KNOWLEDGE = ROOT / "knowledge"


def test_knowledge_files_exist():
    assert (KNOWLEDGE / "library-index.json").exists()
    assert (KNOWLEDGE / "error-index.json").exists()


def test_library_coverage_thresholds():
    data = json.loads((KNOWLEDGE / "library-index.json").read_text(encoding="utf-8"))
    assert data["source"].get("indexMode") == "all"
    assert data["libraryCount"] >= 90
    assert data["functionCount"] >= 900


def test_error_coverage_thresholds():
    data = json.loads((KNOWLEDGE / "error-index.json").read_text(encoding="utf-8"))
    assert data["errorCount"] >= 2000


def test_brsitoa_fixture_parameters():
    if not (FIXTURES / "brsitoa.html").exists():
        pytest.skip("fixtures not copied; run tests/copy_fixtures.py")
    soup = make_soup(FIXTURES / "brsitoa.html")
    params = parse_parameter_table(soup)
    names = {p["name"] for p in params}
    assert {"value", "pString", "length"} <= names
    assert extract_syntax(soup).startswith("length = brsitoa")


def test_error_2073_fixture():
    if not (FIXTURES / "syserror_br2000_2073.htm").exists():
        pytest.skip("fixtures not copied")
    number, hex_val = parse_error_number_heading("Error number: 2073 (16#819)")
    assert number == "2073"
    assert hex_val == "16#819"


def test_kb_get_brsitoa():
    kb = HelpKnowledgeBase()
    result = kb.get_object("brsitoa")
    assert result is not None
    assert result["object"]["name"] == "brsitoa"
    assert len(result["object"]["parameters"]) >= 3


def test_kb_get_fifo_create():
    kb = HelpKnowledgeBase()
    result = kb.get_object("fifoCreate", library="AsFifo")
    assert result is not None
    assert result["library"] == "AsFifo"
    assert result["object"]["name"] == "fifoCreate"
    assert len(result["object"]["parameters"]) >= 6


def test_kb_search_libraries():
    kb = HelpKnowledgeBase()
    libraries = kb.search_libraries("AsFifo")
    assert any(item["name"] == "AsFifo" for item in libraries)


def test_kb_error_2073():
    kb = HelpKnowledgeBase()
    err = kb.lookup_error("2073")
    assert err is not None
    assert "RTC" in err.get("shortText", "")


def test_kb_missing_error():
    kb = HelpKnowledgeBase()
    assert kb.lookup_error("99999999") is None


def test_cli_version_smoke():
    proc = subprocess.run(
        [sys.executable, str(ROOT / "mcp-server" / "cli.py"), "version"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0
    data = json.loads(proc.stdout)
    assert data["libraryCount"] >= 90
    assert data["objectCount"] >= 900
    assert data["errorCount"] >= 2000
    assert data["indexMode"] == "all"
