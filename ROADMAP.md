# 路線圖

> 本 repo 後續工作的單一真相源。做完一項，就在同一個 commit 刪掉那一列；新工作只加在這裡。

## 現況

`2026-12-31` fork 自 `escape9th/x-post-reader`（`ff67d14`，PR `2`，Issue `2`），完成採納前安全掃描、重導向白名單與例外收斂修復、離線單元測試、Windows CI、CodeQL 與三水位上游追蹤；尚未安裝至全域 Agent 目錄。

## 近期：可以直接動手

| 項目 | 為什麼 | 驗收方式 | 建議執行者 | 證據 |
| --- | --- | --- | --- | --- |

## 中期：等條件成立再做

| 項目 | 觸發條件 | 驗收方式 | 建議執行者 | 證據 |
| --- | --- | --- | --- | --- |
| 審查上游新增 commit／PR／Issue | `Upstream check` 轉紅 | 更新 `docs/DECISIONS.md`、`docs/UPSTREAM.md` 與 `tools/upstream_baseline.json`；重跑測試與安檢 | 維護者 | `.github/workflows/upstream-check.yml` |
| 以公開測試貼文實測 Windows UTF-8 與代理路徑 | 決定導入 `agent-reach` 前 | 執行 `tweet`/`replies`/`thread` 各一次並記錄延遲與缺頁標示 | 維護者 | `scripts/xpost.py` |

## 刻意不做

| 不做什麼 | 理由 | 什麼情況下重新考慮 |
| --- | --- | --- |
| 讀取瀏覽器 Cookie | 違背本 fork 免 Cookie 與安全原則 | 永不 |
| 寫入／發文 API | 維持純唯讀閱讀工具定位 | 永不 |

## 維護方式

自有 fork，直推 `main`（不對上游開 PR）。改動後跑 `pwsh -NoProfile -File tools/dev_check.ps1`。
