# 設計決策（Decisions）

## 2026-12-31：建立 `SanHsien/x-post-reader` 並修補重導向與例外處理

- **起點**：`escape9th/x-post-reader@ff67d14ada6bc906640520a9d5de93a2c8cc18d8`（MIT、PR `2`、Issue `2`）。
- **安全強化**：原 `scripts/xpost.py` 直接以 `urllib.request.urlopen` 存取 API，未限制重導向主機或協定；新增 `_validate_api_url` 與 `_AllowlistedRedirectHandler`（僅允許 `https` + 三個預期主機），並以 `urllib.parse.quote` 編碼 `handle`。
- **拒絕吞例外**：`mcp/server.py` 的 `search()` 原以 `except Exception:` 吞掉全部錯誤，改為僅捕捉 HTTP `404`。
- **無套件宣告檔 waiver**：核心 CLI 為純標準庫；`mcp<2` 僅為選用 MCP 入口。

## 2026-12-31：處理上游 issue 1（搜尋回 503）

- **重現**：`search`、`search-users` 都回 503，內容是「X/Twitter search is unavailable due to current API limitations.」，本 fork 修不了，只能把原因說清楚。
- **上游 PR 2 的重試沒有採用**：對同一帳號連續查六次，`user` 六次都是 404，幾分鐘後才成功；`timeline` 是四次 404、兩次 500。短時間內重試沒有幫助。
- **自行撰寫**：錯誤只印一行原因；補上程式原本就提示、卻不存在的 `--cursor`，MCP 工具也補上同名參數。
