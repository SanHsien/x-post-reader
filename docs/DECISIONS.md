# 設計決策（Decisions）

## 2026-12-31：建立 `SanHsien/x-post-reader` 並修補重導向與例外處理

- **起點**：`escape9th/x-post-reader@ff67d14ada6bc906640520a9d5de93a2c8cc18d8`（MIT、PR `2`、Issue `2`）。
- **安全強化**：原 `scripts/xpost.py` 直接以 `urllib.request.urlopen` 存取 API，未限制重導向主機或協定；新增 `_validate_api_url` 與 `_AllowlistedRedirectHandler`（僅允許 `https` + 三個預期主機），並以 `urllib.parse.quote` 編碼 `handle`。
- **拒絕吞例外**：`mcp/server.py` 的 `search()` 原以 `except Exception:` 吞掉全部錯誤，改為僅捕捉 HTTP `404`。
- **無套件宣告檔 waiver**：核心 CLI 為純標準庫；`mcp<2` 僅為選用 MCP 入口。
