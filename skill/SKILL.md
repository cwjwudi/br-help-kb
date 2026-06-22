---
name: br-help-kb
description: >-
  Query B&R Automation Studio Help for library functions/function blocks and
  AR/system error numbers. Use when writing ST/C code, looking up AsBrStr/AsIO
  signatures, or diagnosing AR error codes. Never guess library signatures or
  error meanings — always query this knowledge base first.
---

# B&R Help Knowledge Base

Structured lookup of **B&R library functions/function blocks** and **AR/system error numbers** from Automation Studio Help. Do not guess signatures or error texts.

## Prerequisites

The `br-help-kb` MCP server must be configured in Cursor (see `cursor-mcp.example.json`). If MCP is unavailable, use the CLI:

```bash
python mcp-server/cli.py lib-get brsitoa
python mcp-server/cli.py error 2073
python mcp-server/cli.py lib-search "string copy"
```

## When to use

- Writing or reviewing ST/C that calls B&R libraries (`AsBrStr`, `AsIO`, `standard`, etc.)
- Looking up function/function block parameters, I/O direction, data types, call syntax
- Diagnosing AR/system error numbers from build logs, PVITransfer, or PLC logger
- Answering "what does error #### mean?" or "what parameters does X take?"

## MCP tools

| Tool | When to use |
|------|-------------|
| `lib_get_object` | Full reference for one function/FB (parameters, syntax, summary) |
| `lib_search` | Find functions/FBs by keyword across curated libraries |
| `lib_list` | Browse libraries or list objects in one library |
| `error_lookup` | Resolve one AR/system error number |
| `error_search` | Search errors by text, hex, or group |
| `get_version` | Project + Help source version and KB counts |

## Curated libraries (phase 1)

`standard`, `operator`, `runtime`, `brsystem`, `AsBrStr`, `AsBrWStr`, `AsBrMath`, `AsTime`, `AsIODiag`, `AsIO`, `DataObj`, `FileIO`, `AsMem`, `AsSem`, `AsArCfg`, `SYS_lib`, `AsHW`.

## Workflow

### Library function lookup

1. Confirm object name (e.g. `brsitoa`, `TON`).
2. Call `lib_get_object(name)` — if ambiguous, pass `library=`.
3. Answer from returned `parameters`, `syntax`, `summary`.
4. Cross-check with project code; KB is read-only reference.

### Error diagnosis

1. Note the numeric error id from logs or PVITransfer.
2. Call `error_lookup(id)`.
3. Report `shortText`, `description`, `troubleshooting`, `group`, `hex`.
4. If not found, use `error_search` with keywords from the log.

## Rules

- **Never invent** parameter names, types, defaults, or error texts not returned by the KB.
- Parameter table columns: **direction** (IN/OUT), **name**, **type**, **description**.
- `lib_get_object` may return `ambiguous: true` when the same name exists in multiple libraries — ask user or pass `library=`.
- This KB covers **curated libraries + AR/system errors only**; mappView widgets remain in `mappview-widgets` MCP.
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
