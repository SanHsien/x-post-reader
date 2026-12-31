# AGENTS.md

本倉庫是 `SanHsien/x-post-reader`（fork 自 `escape9th/x-post-reader`，MIT），提供免 Cookie 的 X/Twitter 公開貼文閱讀 CLI、Skill 與選用 MCP Server。

## 硬性邊界

- 僅對 `SanHsien/x-post-reader` 推送或開 PR，禁止對上游開 PR。
- **嚴禁加入讀取瀏覽器 Cookie 之功能**；所有對外請求須經過 `_validate_api_url` / `_AllowlistedRedirectHandler` 白名單防護。
- 修改上游持有檔案須同步登記 [`docs/DIVERGENCE.md`](docs/DIVERGENCE.md)；`tools/check_upstream_updates.py` 為艦隊正本，勿就地修改。
- 後續工作集中記於 [`ROADMAP.md`](ROADMAP.md)。

## 驗證指令

```powershell
pwsh -NoProfile -File tools/dev_check.ps1
```
