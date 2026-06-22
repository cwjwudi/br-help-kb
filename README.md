# br-help-kb

B&R Automation Studio Help knowledge base for **library functions/function blocks** and **AR/system error numbers**. Provides MCP tools and a CLI so agents never guess library signatures or error meanings.

## Scope (v0.2)

- **Libraries:** all Help `Data/libraries/*` folders with indexed functions/FBs (**94 libraries**, **1008 objects** in Help 6.5.1)
- **Errors:** AR/system errors from `diagnostics_support/sys_error` (**2762** errors)

Does **not** replace `mappview-ai-kb` (mappView widgets stay separate).

Some Help folders (AR runtime tooling, meta indexes, libraries without `FunctionName` pages) are scanned but skipped when no functions can be indexed.

## Quick start (query only — no Help required)

```bash
pip install -r mcp-server/requirements.txt
python mcp-server/cli.py version
python mcp-server/cli.py lib-get fifoCreate --library AsFifo
python mcp-server/cli.py lib-search AsFifo
python mcp-server/cli.py error 2073
```

## Rebuild knowledge (machine with Help installed)

```bash
pip install -r parser/requirements.txt
python parser/parse_libraries.py "C:/Program Files (x86)/BRAutomation/AS6/Help-en"
python parser/parse_errors.py "C:/Program Files (x86)/BRAutomation/AS6/Help-en"
```

Commit updated `knowledge/*.json` for other machines.

## Cursor MCP registration

Add to workspace `.cursor/mcp.json` (relative paths):

```json
{
  "mcpServers": {
    "br-help-kb": {
      "command": "python",
      "args": ["br-help-kb/mcp-server/server.py"],
      "cwd": "${workspaceFolder}"
    }
  }
}
```

See `cursor-mcp.example.json`. Skill: `skill/SKILL.md`.

## MCP tools

| Tool | Purpose |
|------|---------|
| `lib_get_object` | Function/FB parameters, syntax, summary |
| `lib_search` | Keyword search across libraries and functions (`library=`, `include_libraries`) |
| `lib_list` | List all libraries or objects in one library |
| `error_lookup` | Resolve error number |
| `error_search` | Search error texts |
| `get_version` | Version, index mode, KB counts |

## Tests

```bash
pip install -r parser/requirements.txt pytest
python tests/copy_fixtures.py   # optional offline fixture copy
python -m pytest tests/ -q
```

## Layout

```text
parser/          # Help → JSON (build time only)
knowledge/       # Committed JSON (runtime)
mcp-server/      # FastMCP + CLI
skill/           # Agent skill
tests/
```
