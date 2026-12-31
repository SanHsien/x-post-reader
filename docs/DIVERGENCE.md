# 分岔登記表（Divergence Registry）

本表與 `tools/check_divergence.py` 機械核對；凡自基準 commit 起修改或刪除之上游持有檔案皆須登記。

| 上游檔案 | 上游原狀 | 本 fork 狀態 | 為什麼分岔 | 跟進上游時怎麼處理 |
| --- | --- | --- | --- | --- |
| `.gitignore` | 無 fork 維護報告忽略項 | 末尾附加 `# Fork maintenance` 區塊 | 忽略 pytest/ruff 快取與自動報告 | merge 時保留 `# Fork maintenance` 區塊 |
| `README.md` | 上游雙語 README | 改為繁中維護版 | 符合艦隊 README 慣例 | 內容變更同步評估至 `README.en.md` |
| `README.en.md` | （上游原名 `README.md`） | 由 `README.md` 移名保留 | 保存上游原文 | 以 `git diff upstream/main:README.md README.en.md` 比對 |
| `scripts/xpost.py` | 無重導向白名單、未編碼 handle、未用 with 開檔、空 status 會拋錯 | 新增 `_AllowlistedRedirectHandler`、`handle` URL 編碼、`with open`、空 status 防呆、收窄例外 | 阻擋非預期重導向與 SSRF、提升 Windows 穩定度 | merge 時保留白名單與邊界修正 |
| `mcp/server.py` | `search()` 吞掉全部 `Exception`、未編碼 handle、空 status 會拋錯 | 僅捕捉 HTTP `404`、URL 編碼 handle、空 status 防呆、清理未使用 noqa | 避免靜默掩蓋網路與程式錯誤 | merge 時保留上述修正 |
