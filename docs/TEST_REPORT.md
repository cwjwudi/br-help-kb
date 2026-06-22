# br-help-kb 测试报告

**日期：** 2026-06-22  
**版本：** 0.1.0（Help 源 6.5.1）  
**环境：** Windows 10，Python 3.14.6，pytest 9.1.1  
**仓库提交：** `7cd158e`（初始 feat 提交）

---

## 1. 测试目标

验证 `br-help-kb` MCP/CLI 服务能否从已入库的 `knowledge/*.json` 中**正确返回**：

1. 常用库函数/功能块的参数、类型、语法（与 B&R Help 原文一致）
2. AR/系统错误号的 id、hex、shortText、group（与 Help 原文一致）
3. 搜索、列表、版本统计与缺失项的错误处理

---

## 2. 自动化测试（pytest）

**命令：**

```bash
python -m pytest tests/test_kb.py -v
```

**结果：** ✅ **9 / 9 通过**（0.26s）

| 用例 | 说明 | 结果 |
|------|------|------|
| `test_knowledge_files_exist` | `library-index.json`、`error-index.json` 存在 | PASS |
| `test_library_coverage_thresholds` | libraryCount ≥ 15，functionCount ≥ 150 | PASS（17 / 248） |
| `test_error_coverage_thresholds` | errorCount ≥ 2000 | PASS（2762） |
| `test_brsitoa_fixture_parameters` | 离线 fixture 参数表解析 | PASS |
| `test_error_2073_fixture` | 错误号标题解析 2073 / 16#819 | PASS |
| `test_kb_get_brsitoa` | KB 层 `get_object("brsitoa")` | PASS |
| `test_kb_error_2073` | KB 层 `lookup_error("2073")` 含 RTC | PASS |
| `test_kb_missing_error` | 不存在错误号返回 None | PASS |
| `test_cli_version_smoke` | CLI `version` 子进程 | PASS |

---

## 3. CLI 端到端验证

### 3.1 `version`

**命令：** `python mcp-server/cli.py version`

**实际返回：**

```json
{
  "projectVersion": "0.1.0",
  "helpSourceVersion": "6.5.1",
  "knowledgeVersion": "6.5.1",
  "libraryCount": 17,
  "objectCount": 248,
  "errorCount": 2762
}
```

**判定：** ✅ 统计与 knowledge JSON 一致。

---

### 3.2 AC-1：`lib-get brsitoa`（与 Help 原文对照）

**Help 源文件：** `Data/libraries/asbrstr/fbks/brsitoa.html`

| 字段 | Help 原文 | 服务返回 | 一致 |
|------|-----------|----------|------|
| library | AsBrStr | AsBrStr | ✅ |
| summary | Converts a DINT value into a character string | 同左 | ✅ |
| value | IN / DINT | IN / DINT | ✅ |
| pString | IN / UDINT (pointer to STRING) | IN / UDINT (given as a pointer to STRING) | ✅ |
| length | OUT / UINT | OUT / UINT | ✅ |
| syntax | `length = brsitoa(value,adr(Str))` | 同左 | ✅ |

**判定：** ✅ **通过**

---

### 3.3 AC-2：`lib-get TON --library standard`

**Help 源文件：** `Data/libraries/standard/fbks/ton.html`

| 字段 | 期望 | 实际 | 一致 |
|------|------|------|------|
| kind | functionblock | functionblock | ✅ |
| 参数数 | 4（IN, PT, Q, ET） | 4 | ✅ |
| syntax | TON(IN,PT,Q,ET) | TON(IN,PT,Q,ET) | ✅ |

**判定：** ✅ **通过**

---

### 3.4 AC-3：`lib-search "memcpy"`

**期望：** 命中 AsBrStr 的 `brsmemcpy`  
**实际：** 返回 1 条，`library=AsBrStr`, `object=brsmemcpy`  
**判定：** ✅ **通过**

---

### 3.5 AC-4：`lib-list`

**期望：** 列出 17 个常用库  
**实际：** 返回 17 条（Standard, Operator, Runtime, AsBrStr, …, Sys_lib）  
**判定：** ✅ **通过**

---

### 3.6 AC-5：`error 2073`（与 Help 原文对照）

**Help 源文件：** `Data/diagnostics_support/sys_error/files/syserror_br2000_2073.htm`

| 字段 | Help 原文 | 服务返回 | 一致 |
|------|-----------|----------|------|
| id | 2073 | 2073 | ✅ |
| hex | 16#819 | 16#819 | ✅ |
| shortText | ERROR: Read time from RTC failed | 同左 | ✅ |
| group | 2000 - 2900 AR system | 同左 | ✅ |
| helpId | （XML HelpID）2102073 | 2102073 | ✅ |
| description | （Help 页为空） | "" | ✅ |
| troubleshooting | （Help 页为空） | "" | ✅ |

**判定：** ✅ **通过**（空字段与 Help 源一致，非解析遗漏）

---

### 3.7 AC-6：`error-search "RTC failed"`

**期望：** 至少命中 2073  
**实际：** 返回 2073 一条，shortText 正确  
**判定：** ✅ **通过**

---

### 3.8 AC-7：不存在错误号

**命令：** `python mcp-server/cli.py error 99999999`  
**期望：** stderr 提示 + exit code 1  
**实际：** `Error not found: 99999999`，exit=1  
**判定：** ✅ **通过**

---

## 4. MCP Server 工具层验证

**方法：** 直接 import `server` 模块，调用 FastMCP 注册的工具函数（不经过 stdio 传输）。

```python
from server import lib_get_object, error_lookup
lib_get_object('brsitoa')  # 含 brsitoa
error_lookup('2073')       # shortText 含 RTC failed
```

**结果：** ✅ 工具函数返回 JSON 字符串，内容与 CLI 一致。

---

## 5. 知识库规模（build 产物）

| 指标 | 值 |
|------|-----|
| 请求库数 | 17 |
| 成功解析库 | 17 |
| 库对象总数 | 248 |
| 系统错误数 | 2762 |
| Help 版本 | 6.5.1 |

**常用库列表：** Standard, Operator, Runtime, brsystem, AsBrStr, AsBrWStr, AsBrMath, AsTime, AsIODiag, AsIO, DataObj, FileIO, AsMem, AsSem, AsARCfg, Sys_lib, AsHW

---

## 6. 已知限制（非失败）

1. **错误页空字段：** 部分 AR 错误（如 2073）在 Help 中 `description` / `troubleshooting` 本身为空；服务如实返回空字符串。
2. **库范围：** 仅 curated 17 库；未覆盖 Help 全部 127 个库文件夹。
3. **mappView：** 未改动 `mappview-ai-kb`；控件查询仍用独立 MCP。
4. **跨机器：** 其他机器只需 `knowledge/*.json` + `pip install mcp`；重建 KB 需本机 Help 路径。

---

## 7. 回归检查

| 检查项 | 结果 |
|--------|------|
| `mappview-ai-kb` 未修改 | ✅（未触碰该目录） |
| pytest 全绿 | ✅ 9/9 |
| CLI 黄金用例 AC-1～AC-7 | ✅ 全部通过 |
| MCP 工具函数可 import | ✅ |

---

## 8. 总结

| 类别 | 结果 |
|------|------|
| 自动化测试 | ✅ 9/9 PASS |
| CLI 端到端 | ✅ 7/7 PASS |
| Help 原文对照 | ✅ brsitoa、2073、TON 与源 HTML 一致 |
| MCP 工具层 | ✅ PASS |

**结论：** `br-help-kb` v0.1.0 服务返回内容与 B&R Help 6.5.1 源文档一致，可用于 Agent 查询库函数签名与 AR/系统错误号。**建议在其他机器仅 clone 本仓库并配置 `.cursor/mcp.json` 即可使用，无需本地 Help。**

---

## 9. 复现命令

```bash
cd br-help-kb
pip install -r parser/requirements.txt -r mcp-server/requirements.txt pytest
python -m pytest tests/test_kb.py -v
python mcp-server/cli.py version
python mcp-server/cli.py lib-get brsitoa
python mcp-server/cli.py lib-get TON --library standard
python mcp-server/cli.py error 2073
python mcp-server/cli.py error-search "RTC failed"
```
