# x-post-reader（Windows 維護 Fork）

[English / 簡中原文](README.en.md) · 繁體中文

本倉庫 fork 自 [`escape9th/x-post-reader`](https://github.com/escape9th/x-post-reader)（MIT，起點 `ff67d14`），提供免登入、免 API Key 的 X/Twitter 公開貼文閱讀 CLI（純 Python 標準函式庫）、Agent Skill 與選用 MCP Server。

## 本 Fork 安全與可靠性強化

- **`scripts/xpost.py`**：
  - 新增 `_AllowlistedRedirectHandler`：強制 `https` 協議與白名單主機（`api.fxtwitter.com`、`api.vxtwitter.com`、`cdn.syndication.twimg.com`），阻擋異常重導向或 `file://` SSRF。
  - `handle` 路徑參數以 `urllib.parse.quote(..., safe="")` 編碼，防止路徑穿越或查詢參數注入。
  - 修正 `cmd_replies` 當 `status` 為 `None` 時的 `AttributeError`、`cmd_batch` 未關閉檔案句柄，並收窄 `stdout/stderr.reconfigure` 例外攔截。
- **`mcp/server.py`**：
  - `search()` 不再以 `except Exception:` 吞掉全部錯誤，改為僅在 HTTP `404` 時回傳空索引提示，其他錯誤照實拋出。
  - 補齊 `get_replies` 空 `status` 防呆與 `handle` URL 編碼。
- **錯誤與翻頁**：
  - API 回錯誤時只印一行原因並以失敗結束，不再噴出整段程式錯誤。
  - 補上 `--cursor`：原本會提示用它看下一頁，但沒有這個選項。
  - 2026-12-31 實測：公開 API 關閉了搜尋（HTTP 503）；`user`、`timeline`、`media` 對存在的帳號也時好時壞（404 或 500），隔幾分鐘再試；`followers`、`replies`、`trending` 這次都正常。
- **測試與治理**：新增 `tests_fork/test_xpost_reader.py` 離線單元測試（mock HTTP）、Windows CI、CodeQL、Dependabot 與三水位上游追蹤。

## 快速用法

```powershell
python scripts/xpost.py tweet https://x.com/user/status/1234567890
python scripts/xpost.py replies <url-or-id> --count 20
python scripts/xpost.py thread <url-or-id>
```

> 說明：`mcp/server.py` 為選用元件，需自行安裝 `mcp<2`（詳見 [`mcp/README.md`](mcp/README.md)）；`scripts/xpost.py` 僅用標準函式庫。使用外部公開鏡像 API，無 SLA 保證，請遵守來源平台條款。

## 相關文件

- [`FORK.md`](FORK.md) ｜ [`docs/DIVERGENCE.md`](docs/DIVERGENCE.md) ｜ [`docs/DECISIONS.md`](docs/DECISIONS.md) ｜ [`ROADMAP.md`](ROADMAP.md) ｜ [`REVIEW.md`](REVIEW.md)
