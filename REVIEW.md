# REVIEW — x-post-reader

本文件記錄 `SanHsien/x-post-reader`（fork 自 `escape9th/x-post-reader`）的安全掃描、程式碼審查、已修復項目與本地驗證證據。

## 1. 基準與狀態

- 類型：上游 X/Twitter 讀取工具與 MCP 專案 fork（MIT License）
- 上游基準 SHA：`ff67d14ada6bc906640520a9d5de93a2c8cc18d8`（PR watermark `2`，Issue watermark `2`）
- 維護腳手架與修復 commit：`e7dd683`
- 全域安裝狀態：**未安裝**至任何本機 agent 全域目錄（僅作獨立 fork 與離線審查保存）。
- 備註：上游 `.gitignore` 忽略 `_*.txt` 與 `_*.md`，維護文件避開底線開頭檔名。

## 2. 安全掃描結果

### 2.1 `verify_agent_skill_pack_safety.py --pack`

- 結果：`[PASS]`（exit `0`；掃描 24 檔；`0 FAIL`、`0 UNSCANNED`、`1 REVIEW`）
- 人工複核 `REVIEW` 項目：
  1. `.git/hooks/pre-receive.sample:14`：Git 預設範例檔，非執行中程式碼。

### 2.2 `SkillSpector`（`--no-llm --format json`）

- `issues`：`0` 筆，`max_issue_severity`：`NONE`，`execution_successful`：`true`
- 覆蓋率：`10 / 10`（`100.0%`，`partially_inspected_files: 0`，`entirely_uninspected_files: 0`）
- `analysis_completeness.status`：`partial`（本機 SkillSpector 虛擬環境缺少 `tree_sitter_javascript`、`tree_sitter_bash`、`semver` 等 analyzer 模組，計 26 項 `analyzer_load_error`；另 `SKILL.md` 第 10、17、64、68 行有 4 項 `reference_missing`，屬執行期/文件路徑參照）。
- `risk_assessment`：`score: 0`、`severity: LOW`、`recommendation: CAUTION`。

## 3. 審查發現與修復

| ID | 嚴重度 | 檔案 | 問題描述 | 處置與狀態 |
| --- | --- | --- | --- | --- |
| XPR-01 | High | `scripts/xpost.py` | 外部 API HTTP 請求未限制 redirect 目標主機與協定，存在 SSRF / 非預期轉址風險 | 新增 `ALLOWED_API_HOSTS`（`api.fxtwitter.com`、`api.vxtwitter.com`、`cdn.syndication.twimg.com`）、`_validate_api_url`（強制 `https` 與 allowlist）與 `_AllowlistedRedirectHandler`（`_OPENER`），並補上單元測試（`e7dd683`，2026-12-31） |
| XPR-02 | Medium | `scripts/xpost.py`、`mcp/server.py` | 使用者輸入之 `handle` 直接拼接 URL 路徑，未做編碼 | 新增 `_encode_handle`（`urllib.parse.quote(..., safe="")`）並在兩處套用，附路徑注入測試（`e7dd683`，2026-12-31） |
| XPR-03 | Medium | `mcp/server.py` | `search()` 過度吞例外，無法區分 404 與其他 HTTP/網路錯誤 | 改為僅捕捉 `urllib.error.HTTPError` 且 `code == 404`，其餘例外照常向上拋出（`e7dd683`，2026-12-31） |
| XPR-04 | Low | `scripts/xpost.py`、`mcp/server.py` | `cmd_replies` / `get_replies` 在 `status` 為 `None` 時可能拋出 `AttributeError`；`cmd_batch` 開檔未使用 context manager；`reconfigure` 例外過寬；未使用的 `os` import 與 `noqa` | 已補空值守衛、改用 `with open(...)`、收窄 `except (AttributeError, OSError, ValueError):`、移除未使用 import 與 `noqa`、加上 `re.IGNORECASE`（`e7dd683`，2026-12-31） |
| XPR-05 | Low | `tests_fork/test_xpost_reader.py` | 呼叫 `check_divergence.main()` 時誤吃 `unittest` `sys.argv`；含未使用 `noqa` 與 `SIM117` | 已用 `mock.patch.object(sys, "argv", ["check_divergence.py"])` 並修正 `SIM117`（`e7dd683`，2026-12-31） |
| XPR-06 | Info | 維護腳手架與分歧管理 | 原 `README.md` 改名為 `README.en.md`，補齊中文 `README.md`、`FORK.md`、`docs/{UPSTREAM,DIVERGENCE,DECISIONS,DEVELOPMENT}.md`、`upstream_baseline.json`、canonical `check_upstream_updates.py`、`check_divergence.py`（含 `RENAME_ALIASES`）、`check_links.py`、`dev_check.ps1`、`ci.yml`、`codeql.yml`、`upstream-check.yml` | 已於 `e7dd683` 完成（2026-12-31） |
| XPR-07 | Medium | `.github/workflows/codeql.yml` | 初始 pin 的 `github/codeql-action` commit SHA 被截斷為 39 字元，導致遠端 CodeQL（run `52953749232`）失敗 | 已透過 `gh api` 取得完整 40 字元 SHA 並修正（`929da1f`，2026-12-31） |
| XPR-08 | High | `tests_fork/test_xpost_reader.py:64` | CodeQL 告警 #1 `py/incomplete-url-substring-sanitization`（測試 mock 以 `"api.fxtwitter.com" in url` 判斷主機） | 已改為 `urllib.parse.urlsplit(url).hostname == "api.fxtwitter.com"`，重跑 CodeQL 後告警歸零（`9f20279`，2026-12-31） |

## 4. 本地驗證結果（`e7dd683`）

- `pwsh -NoProfile -File tools/dev_check.ps1`：`DEV CHECK PASSED`（exit `0`）
  - 單元與契約測試：`Ran 10 tests in 0.242s`、`OK`（涵蓋 redirect allowlist、URL 驗證、handle 編碼、`cmd_replies` 空狀態、`cmd_batch` 關檔、`vxtwitter` fallback、連結與分歧檢查）。
  - 維護文件連結：共 17 份維護文件，0 份缺檔。
  - 分歧登錄：5 個上游檔案分歧，5 個已登錄於 `docs/DIVERGENCE.md`（`OK`）。
  - CLI smoke：`xpost --help` 正常輸出。
- `python -m ruff check scripts mcp tools/check_links.py tools/check_divergence.py tests_fork`：`All checks passed!`（exit `0`）。
- `PYTHONIOENCODING=cp1252` 連結檢查：exit `0`。

## 5. 遠端 CI 與安全告警（`9f20279`）

- `CI`（run `52954531997`）：`completed / success`（23s；`Tests and checks (windows-latest, py3.11)`、`Tests and checks (windows-latest, py3.12)` 通過）。
- `CodeQL`（run `52954532054`）：`completed / success`（1m4s；`Analyze (python)`、`Analyze (actions)` 通過）。
- `Upstream check`（run `52953749207`）：`completed / success`（13s）。
- `code-scanning` open alerts：`0`（原告警 #1 已於 `9f20279` 修復並由 CodeQL 自動關閉）；`dependabot` open alerts：`0`。
- 分支保護（`main`，`enforce_admins: false`）：已啟用 4 項必過 check contexts（`Tests and checks (windows-latest, py3.11)`、`Tests and checks (windows-latest, py3.12)`、`Analyze (python)`、`Analyze (actions)`）。

## 6. 殘留風險與限制

- 本工具依賴非官方第三方公開端點（`fxtwitter` / `vxtwitter` / `syndication.twimg.com`），若上游變更 API 或限流，需搭配 `upstream-check` 與 fallback 測試維護。
- 本次未對真實外部 X/Twitter 貼文執行線上整合測試；單元測試以 mock 驗證解析與安全守衛。
