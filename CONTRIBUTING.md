# 貢獻指南（Contributing）

本倉庫為個人維護之 fork，只接受與維護目標相符之調整，且不對上游自動開 PR。

## 開發與驗證流程

1. 變更前請先閱讀 [`AGENTS.md`](AGENTS.md) 與 [`ROADMAP.md`](ROADMAP.md)。
2. 改動後在本機 Windows 環境執行：

```powershell
pwsh -NoProfile -File tools/dev_check.ps1
```

3. 確認沒有包含 API Key、Token、本機真實帳號路徑或敏感資料。
4. PR 與推送一律指向 `SanHsien/x-post-reader`。
