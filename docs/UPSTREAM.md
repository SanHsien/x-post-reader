# 上游追蹤與同步（Upstream）

- 上游倉庫：`https://github.com/escape9th/x-post-reader.git`
- 水位檔：`tools/upstream_baseline.json`（commit / PR / issue 三水位）
- 同步原則：`git merge --no-ff upstream/main`（不 rebase），留意保留 `scripts/xpost.py` 與 `mcp/server.py` 的安全強化。
- `upstream` 遠端已設 `push: no_push`。
