# Changelog

## 0.2.0 — 2026-06-22

- Index **all** B&R Help library folders (94 libraries, 1008 functions/FBs from AS Help 6.5.1).
- Parser: scan every `Data/libraries/*` TOC, follow `ExternalSection` links, support `FBs`/`FBKs` sections.
- `lib_search`: also returns matching **libraries**; optional `library=` filter and `include_libraries` flag.
- `lib_list`: returns library summary when listing objects in one library.
- `get_version`: reports `indexMode`, scanned/skipped library counts.

## 0.1.0 — 2026-06-22

- Initial release: curated library KB (17 libraries, 248 objects) and AR/system error KB (2762 errors) from AS Help 6.5.1.
- MCP server: `lib_get_object`, `lib_search`, `lib_list`, `error_lookup`, `error_search`, `get_version`.
- CLI mirror for all tools.
- Skill: `skill/SKILL.md`.
