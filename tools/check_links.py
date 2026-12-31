#!/usr/bin/env python3
"""檢查維護文件之間的相對連結。

只驗證本 fork 維護的 Markdown 文件（根目錄 *.md、docs/*.md、.github/**/*.md）
中的相對連結、圖片與 HTML <img> 來源路徑；外部網址與頁內錨點略過。
不掃描上游技能與測試內容目錄，避免上游文件調整造成維護閘門誤報。

    python tools/check_links.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
LINK_PATTERN = re.compile(r"(?<!\!)\[[^\]]*\]\(([^)]+)\)")
IMAGE_PATTERN = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
HTML_SRC_PATTERN = re.compile(r"""(?is)<img[^>]+src=["']([^"']+)["']""")
_FENCED_CODE_RE = re.compile(r"(?m)^[ \t]*(`{3,}|~{3,})[^\n]*\n[\s\S]*?^[ \t]*\1[ \t]*$")
SKIP_PREFIXES = ("http://", "https://", "mailto:", "tel:", "#")
SKIP_NAMES = {
    "upstream-review-report.md",
    "dependency-freshness-report.md",
}


def iter_documents(root: Path = ROOT) -> list[Path]:
    documents: list[Path] = []
    documents.extend(root.glob("*.md"))
    docs_dir = root / "docs"
    if docs_dir.is_dir():
        documents.extend(docs_dir.glob("*.md"))
    github_dir = root / ".github"
    if github_dir.is_dir():
        documents.extend(github_dir.rglob("*.md"))
    return sorted(
        path for path in documents if path.is_file() and path.name not in SKIP_NAMES
    )


def _missing_relative(path: Path, target: str, root: Path = ROOT) -> str | None:
    target = target.strip()
    if target.startswith("<"):
        target = target[1:].split(">", 1)[0]
    else:
        target = target.split(None, 1)[0] if target else ""
    if not target or target.startswith(SKIP_PREFIXES):
        return None
    file_part = unquote(target.split("#", 1)[0])
    if not file_part:
        return None
    resolved_root = root.resolve()
    resolved = (path.parent / file_part).resolve()
    if not resolved.is_relative_to(resolved_root):
        return f"{target} → 連結逃出 repo 根目錄"
    if resolved.exists():
        return None
    try:
        shown = resolved.relative_to(resolved_root)
    except ValueError:
        shown = resolved
    return f"{target} → 找不到 {shown}"


def check_document(path: Path, root: Path = ROOT) -> list[str]:
    problems: list[str] = []
    text = _FENCED_CODE_RE.sub("", path.read_text(encoding="utf-8"))
    for pattern in (LINK_PATTERN, IMAGE_PATTERN, HTML_SRC_PATTERN):
        for match in pattern.finditer(text):
            missing = _missing_relative(path, match.group(1), root)
            if missing:
                problems.append(missing)
    return problems


def main(root: Path = ROOT) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    documents = iter_documents(root)
    if not documents:
        print("找不到任何維護用 Markdown 檔")
        return 1

    failures = 0
    for path in documents:
        problems = check_document(path, root)
        rel = path.relative_to(root)
        if problems:
            failures += 1
            for problem in problems:
                print(f"FAIL {rel}: {problem}")
        else:
            print(f"OK   {rel}")

    print(f"\n共 {len(documents)} 份維護文件，{failures} 份有缺檔。")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
