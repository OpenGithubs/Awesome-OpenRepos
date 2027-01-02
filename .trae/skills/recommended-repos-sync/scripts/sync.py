#!/usr/bin/env python3
"""Check/sync Awesome-OpenRepos README against OpenGithubs/weekly merged PR picks.

Upstream format (as of 2027-01): 8-column Markdown table, rows start with
`| [#N](...) | YYYY-MM-DD |` or `| - | YYYY-MM-DD |`.

Usage:
    python3 sync.py <weekly_dir> <local_README.md>

Prints a diff report: missing upstream rows, PR column mismatches, recommend
files missing from the upstream list (merged PR picks not yet listed), extra
local rows, PR-descending order, merge-date and `(N个)` count checks.

Merge dates come from the GitHub merged PRs API
(https://github.com/OpenGithubs/weekly/pulls?q=is%3Apr+state%3Amerged), i.e.
`merged_at` converted to UTC+8.
"""
import datetime
import glob
import json
import os
import re
import subprocess
import sys
import urllib.request

API_PULLS = (
    "https://api.github.com/repos/OpenGithubs/weekly/pulls"
    "?state=closed&per_page=100&page={page}"
)

PR_RE = re.compile(r"^\| \[#(\d+)\]\(https://github\.com/OpenGithubs/weekly/pull/\d+\) \|")
SLUG_RE = re.compile(r"recommend/([^)]+)\.md")
REPO_RE = re.compile(r"\[([^\]]+)\]\((https://github\.com/[^)]+)\)")


def norm(label: str) -> str:
    return label.replace("\\_", "_").replace("%5F", "_")


def data_rows(lines):
    rows = []
    for line in lines:
        if line.startswith("| [#") or line.startswith("| - |"):
            rows.append(line)
    return rows


def repo_of(row: str) -> str:
    cells = row.split("|")
    if len(cells) < 9:
        return ""
    m = REPO_RE.search(cells[5])
    return norm(m.group(1)) if m else ""


def pr_of(row: str):
    m = PR_RE.match(row)
    return m.group(1) if m else None


def slug_of(row: str):
    m = SLUG_RE.search(row)
    return m.group(1) if m else None


def git(weekly: str, *args):
    return subprocess.run(
        ["git", "-C", weekly, *args], capture_output=True, text=True
    ).stdout.strip()


def build_mapping(weekly: str):
    """Map recommend slug -> merged PR number (or None) via git history."""
    fp = set(git(weekly, "rev-list", "--first-parent", "HEAD").split())
    mapping = {}
    for p in glob.glob(os.path.join(weekly, "recommend", "*.md")):
        name = os.path.basename(p)
        if name.lower() == "readme.md":
            continue
        slug = name[:-3]
        line = git(weekly, "log", "--diff-filter=A", "--format=%H\t%s", "-1", "--",
                   f"recommend/{name}")
        if not line:
            mapping[slug] = None
            continue
        h, subject = line.split("\t", 1)
        m = re.search(r"\(#(\d+)\)\s*$", subject)
        if m:
            mapping[slug] = m.group(1)
            continue
        if h in fp:
            mapping[slug] = None
            continue
        out = git(weekly, "log", "--ancestry-path", "--first-parent", "--merges",
                  "--format=%H\t%s", f"{h}..HEAD").splitlines()
        pr = None
        if out:
            mm = re.search(r"Merge pull request #(\d+)", out[-1])
            if mm:
                pr = mm.group(1)
        mapping[slug] = pr
    return mapping


def pr_cell(pr):
    if not pr:
        return "-"
    return f"[#{pr}](https://github.com/OpenGithubs/weekly/pull/{pr})"


def fetch_merged_prs():
    """Fetch all merged PRs from GitHub API: number -> merged_at (UTC)."""
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "sync-script"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    merged = {}
    page = 1
    while True:
        req = urllib.request.Request(API_PULLS.format(page=page), headers=headers)
        with urllib.request.urlopen(req, timeout=30) as resp:
            batch = json.load(resp)
        if not batch:
            break
        for pr in batch:
            if pr.get("merged_at"):
                merged[str(pr["number"])] = pr["merged_at"]
        if len(batch) < 100:
            break
        page += 1
    if not merged:
        raise RuntimeError("no merged PRs returned by GitHub API")
    return merged


def merge_dates():
    """Map PR number -> UTC+8 merge date from GitHub merged PRs API."""
    dates = {}
    for num, merged_at in fetch_merged_prs().items():
        dt = datetime.datetime.fromisoformat(merged_at.replace("Z", "+00:00"))
        dates[num] = dt.astimezone(datetime.timezone(datetime.timedelta(hours=8))).date().isoformat()
    return dates


def sort_key(row: str):
    pr = pr_of(row)
    return int(pr) if pr else -1


def main():
    weekly, readme = sys.argv[1], sys.argv[2]
    mapping = build_mapping(weekly)
    mdates = merge_dates()

    up_lines = open(os.path.join(weekly, "recommedlist-Readme.md"), encoding="utf-8").read().splitlines()
    local_lines = open(readme, encoding="utf-8").read().splitlines()
    up_rows = data_rows(up_lines)
    local_rows = data_rows(local_lines)

    expected = []
    seen_up_slugs = set()
    mismatches = []
    for r in up_rows:
        slug = slug_of(r)
        if slug:
            seen_up_slugs.add(slug)
            pr = mapping.get(slug)
            if r.startswith("| - |") and pr:
                patched = r.replace("| - |", f"| {pr_cell(pr)} |", 1)
                mismatches.append((slug, "-", pr))
                expected.append(patched)
                continue
        expected.append(r)

    up_slugs = {slug_of(r) for r in up_rows if slug_of(r)}
    missing_files = sorted(s for s in mapping if s not in up_slugs)

    loc_by_slug = {slug_of(r): r for r in local_rows if slug_of(r)}
    loc_repos = {repo_of(r) for r in local_rows if repo_of(r)}

    print(f"upstream rows={len(up_rows)} local rows={len(local_rows)} "
          f"recommend files={len(mapping)}")
    print(f"PR patched from merge history: {len(mismatches)}")
    for slug, old, new in mismatches:
        print(f"  PR 补全 {slug}: {old} -> {new}")
    print(f"merged-PR files missing in upstream list: {len(missing_files)}")
    for slug in missing_files:
        pr = mapping.get(slug) or "-"
        title = ""
        p = os.path.join(weekly, "recommend", slug + ".md")
        for line in open(p, encoding="utf-8"):
            m = re.match(r"#\s*(?:项目短标题[:：]\s*)?(.+)", line)
            if m:
                title = m.group(1).strip()
                break
        print(f"  + {slug} (PR {pr}) {title}")

    missing_local = []
    for r in expected:
        slug = slug_of(r)
        if slug and slug in loc_by_slug:
            if pr_of(r) != pr_of(loc_by_slug[slug]):
                print(f"  PR 不一致 {slug}: local={pr_of(loc_by_slug[slug])} expected={pr_of(r)}")
            continue
        rp = repo_of(r)
        if rp and rp in loc_repos:
            print(f"  repo 已存在但详情不同: {rp} expected slug={slug}")
            continue
        missing_local.append(r)
    for slug in missing_files:
        if slug in loc_by_slug:
            continue
        missing_local.append(f"<file recommend/{slug}.md PR={mapping.get(slug)}>")
    print(f"rows to add locally: {len(missing_local)}")
    for r in missing_local:
        print("  NEW", r[:150])

    for r in local_rows:
        slug = slug_of(r)
        if slug and slug not in up_slugs and slug not in mapping:
            print(f"  EXTRA local row (no upstream file): {r[:120]}")

    nums = [sort_key(r) for r in local_rows]
    if not all(nums[i] >= nums[i + 1] for i in range(len(nums) - 1)):
        print("ORDER: local table is NOT sorted by PR number descending")
    date_bad = []
    for r in local_rows:
        pr = pr_of(r)
        if pr and pr in mdates:
            d = r.split("|")[2].strip()
            if d != mdates[pr]:
                date_bad.append((pr, d, mdates[pr]))
    if date_bad:
        print(f"DATE: {len(date_bad)} rows not using merge date:")
        for pr, d, exp in date_bad[:10]:
            print(f"  #{pr}: local={d} merged={exp}")
    bad = [r[:60] for r in local_rows if r.count("|") != 9]
    if bad:
        print(f"COLUMNS: {len(bad)} rows do not have 8 columns: {bad[:5]}")
    m = re.search(r"用户推荐项目列表 \((\d+)个\)", "\n".join(local_lines))
    if not m or int(m.group(1)) != len(local_rows):
        print(f"COUNT mismatch: heading={m.group(1) if m else 'missing'} rows={len(local_rows)}")
    unknown = [s for s in loc_by_slug if s and s not in up_slugs and s not in mapping]
    if unknown:
        print(f"local rows with unknown slug: {unknown}")
    if not missing_local and not bad and not date_bad and nums == sorted(nums, reverse=True):
        print("OK")


if __name__ == "__main__":
    main()
