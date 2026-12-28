#!/usr/bin/env python3
"""Diff upstream recommended-repo list against local README table.

Usage:
    python3 sync.py <upstream_raw.md> <local_README.md>

Prints Markdown table rows for upstream entries not already present in the
local README, sorted date-descending. Insert them under the table header.
"""
import re
import sys


def norm(label: str) -> str:
    return label.replace("\\_", "_").replace("%5F", "_")


def parse_upstream(path: str):
    with open(path) as f:
        text = f.read()
    blocks = re.split(r"(?m)^(\d{4}-\d{2}-\d{2})$", text)
    entries = []
    for i in range(1, len(blocks), 2):
        date = blocks[i]
        content = blocks[i + 1] if i + 1 < len(blocks) else ""
        lines = [l.strip() for l in content.splitlines() if l.strip()]
        if not lines:
            continue
        title = lines[0]
        tags = next((l for l in lines if l.startswith("`")), "")
        repo_label = repo_url = ""
        for l in lines:
            mm = re.search(r"\[([^\]]+)\]\((https://github\.com/[^)]+)\)", l)
            if mm and "详情" not in l:
                repo_label, repo_url = mm.group(1), mm.group(2)
                break
        detail = ""
        for l in lines:
            dm = re.search(r"\[详情\]\(([^)]+)\)", l)
            if dm:
                detail = dm.group(1)
                break
        repo_idx = next(
            (idx for idx, l in enumerate(lines) if "github.com" in l and "详情" not in l),
            None,
        )
        category = lines[repo_idx + 1] if repo_idx is not None and repo_idx + 1 < len(lines) else ""
        detail_idx = next((idx for idx, l in enumerate(lines) if "详情" in l), None)
        desc = lines[detail_idx - 1] if detail_idx is not None and detail_idx - 1 >= 0 else ""
        dm = re.search(r"/recommend/([^)]+\.md)$", detail)
        detail_rel = "recommend/" + dm.group(1) if dm else detail
        entries.append(
            dict(
                date=date, title=title, tags=tags, repo=repo_label,
                url=repo_url, detail=detail_rel, category=category, desc=desc,
            )
        )
    return entries


def existing_repos(readme_path: str):
    with open(readme_path) as f:
        readme = f.read()
    return {
        norm(mm.group(1))
        for mm in re.finditer(r"\[([^\]]+)\]\((https://github\.com/[^)]+)\)", readme)
        if "详情" not in mm.group(1)
    }


def cell(s: str) -> str:
    return s.replace("|", "\\|").strip()


def main():
    upstream, readme = sys.argv[1], sys.argv[2]
    existing = existing_repos(readme)
    new = [e for e in parse_upstream(upstream) if e["repo"] and norm(e["repo"]) not in existing]
    for e in new:
        print(
            f"| {e['date']} | {cell(e['title'])} | {cell(e['tags'])} | "
            f"[{e['repo']}]({e['url']}) | {cell(e['category'])} | {cell(e['desc'])} | "
            f"[详情]({e['detail']}) |"
        )
    print(f"\n# {len(new)} new rows; existing={len(existing)}", file=sys.stderr)


if __name__ == "__main__":
    main()
