# 開發與驗證（Development）

```powershell
pwsh -NoProfile -File tools/dev_check.ps1
```

測試位於 `tests_fork/test_xpost_reader.py`，全數以 mock HTTP 與契約測試離線驗證，不連外網。
