---
name: br-help-kb
description: >-
  Query B&R Automation Studio Help for library functions/function blocks and
  AR/system error numbers. Use when writing ST/C code, looking up AsBrStr/AsIO/AsFifo
  signatures, or diagnosing AR error codes. Never guess library signatures or
  error meanings — always query this knowledge base first.
---

# B&R Help Knowledge Base

Structured lookup of **B&R library functions/function blocks** and **AR/system error numbers** from Automation Studio Help. Do not guess signatures or error texts.

## Prerequisites

The `br-help-kb` MCP server must be configured in Cursor (see `cursor-mcp.example.json`). If MCP is unavailable, use the CLI:

```bash
python mcp-server/cli.py lib-get fifoCreate --library AsFifo
python mcp-server/cli.py lib-search AsFifo
python mcp-server/cli.py error 2073
```

## When to use

- Writing or reviewing ST/C that calls B&R libraries (`AsBrStr`, `AsIO`, `AsFifo`, `AsDb`, etc.)
- Looking up function/function block parameters, I/O direction, data types, call syntax
- Browsing or searching which libraries exist in Help
- Diagnosing AR/system error numbers from build logs, PVITransfer, or PLC logger

## MCP tools

| Tool | When to use |
|------|-------------|
| `lib_get_object` | Full reference for one function/FB (parameters, syntax, summary) |
| `lib_search` | Find libraries and functions/FBs by keyword; optional `library=` filter |
| `lib_list` | Browse all indexed libraries or list objects in one library |
| `error_lookup` | Resolve one AR/system error number |
| `error_search` | Search errors by text, hex, or group |
| `get_version` | Project + Help source version and KB counts |

## Library coverage (v0.2)

Indexes **all** Help library folders that expose `FunctionName` pages (including via `ExternalSection`). Current Help 6.5.1 build: **94 libraries**, **1008** functions/FBs. Use `get_version()` for live counts.

Examples: `standard`, `AsBrStr`, `AsIO`, `AsFifo`, `AsDb`, `AsETH`, `FileIO`, `AsIORTI`, motion libraries (`MTAdvanced`, …).

## Workflow

### Library function lookup

1. Confirm object name (e.g. `fifoCreate`, `TON`) or library name (e.g. `AsFifo`).
2. Call `lib_search(query)` to find library/object matches.
3. Call `lib_get_object(name)` — if ambiguous, pass `library=`.
4. Answer from returned `parameters`, `syntax`, `summary`.

### Library browse

1. Call `lib_list()` for all indexed libraries.
2. Call `lib_list(library="AsFifo")` for objects in one library.

### Error diagnosis

1. Note the numeric error id from logs or PVITransfer.
2. Call `error_lookup(id)`.
3. Report `shortText`, `description`, `troubleshooting`, `group`, `hex`.
4. If not found, use `error_search` with keywords from the log.

## Rules

- **Never invent** parameter names, types, defaults, or error texts not returned by the KB.
- Parameter table columns: **direction** (IN/OUT), **name**, **type**, **description**.
- `lib_get_object` may return `ambiguous: true` when the same name exists in multiple libraries — ask user or pass `library=`.
- mappView widgets remain in `mappview-widgets` MCP.
- Help source version is recorded in `get_version()`; if behavior differs from the project AS version, prefer on-target verification.

## Answer format

**Library object:**

| Parameter | Direction | Type | Description |
|-----------|-----------|------|-------------|

Include **syntax** and **library** name when present.

**Error:**

| Field | Value |
|-------|-------|
| id | … |
| hex | … |
| shortText | … |
| group | … |

## Rebuild knowledge base

When B&R updates Help on the build machine:

```bash
pip install -r parser/requirements.txt
python parser/parse_libraries.py "<Help-en path>"
python parser/parse_errors.py "<Help-en path>"
```

Commit updated `knowledge/*.json` so other machines need no local Help install.
