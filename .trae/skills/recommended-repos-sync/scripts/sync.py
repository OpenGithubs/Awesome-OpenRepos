#!/usr/bin/env python3
"""Diff upstream recommended-repo table against local README table.

Upstream format (as of 2026-12): a plain 7-column Markdown table. Every data
row begins with `| YYYY-MM-DD | ...`. Detail links are already relative,
e.g. `[详情](recommend/<file>.md)`.

Usage:
    python3 sync.py <upstream_raw.md> <local_README.md>

Prints Markdown table rows for upstream entries not already present in the
local README, in upstream order (already date-descending). Insert them under
the table header.
"""
import re
import sys


def norm(label: str) -> str:
    return label.replace("\\_", "_").replace("%5F", "_")


def existing_repos(readme_path: str):
    with open(readme_path) as f:
        readme = f.read()
    return {
        norm(mm.group(1))
        for mm in re.finditer(r"\[([^\]]+)\]\((https://github\.com/[^)]+)\)", readme)
        if "详情" not in mm.group(1)
    }


def upstream_rows(path: str):
    with open(path) as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("| 20") and "github.com" in line:
                yield line


def row_label(row: str) -> str:
    mm = re.search(r"\[([^\]]+)\]\((https://github\.com/[^)]+)\)", row)
    return mm.group(1) if mm else ""


def main():
    upstream, readme = sys.argv[1], sys.argv[2]
    existing = existing_repos(readme_path=readme)
    new = [r for r in upstream_rows(upstream) if norm(row_label(r)) not in existing]
    for r in new:
        print(r)
    print(f"\n# {len(new)} new rows; existing={len(existing)}", file=sys.stderr)


if __name__ == "__main__":
    main()
