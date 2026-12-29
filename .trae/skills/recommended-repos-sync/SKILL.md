---
name: recommended-repos-sync
description: Sync the Awesome-OpenRepos user-recommended repo table from the OpenGithubs/weekly source. Use when the user asks to 同步推荐仓库, 更新推荐列表, or pull the latest recommendlist-Readme.md. Do not use for authoring new single project detail pages.
---

# Recommended Repos Sync

Keep the workspace README.md user-recommended project table up to date with the upstream source.

## Source of truth

- Upstream list: `https://github.com/OpenGithubs/weekly/blob/main/recommedlist-Readme.md`
- Raw markdown: `https://raw.githubusercontent.com/OpenGithubs/weekly/main/recommedlist-Readme.md`
- Local target: `<workspace>/README.md` — section `## 用户推荐项目列表 (N个)`, 7-column Markdown table.

## Table columns

`| 推荐日期 | 项目名 | 推荐标签 | 项目地址 | 分类 | 项目介绍 | 详情页 |`

- 推荐日期: `YYYY-MM-DD`
- 推荐标签: raw backtick string, e.g. `` `潜力` · `项目活跃` ``
- 项目地址: `[owner/name](https://github.com/owner/name)`
- 详情页: `[详情](recommend/<file>.md)` — convert upstream path `/OpenGithubs/weekly/blob/main/recommend/<file>.md` to relative `recommend/<file>.md`.

## Procedure

1. Before touching anything, run `git pull` in the workspace root to bring the local README up to date with any merged changes from the remote. Skip only if the workspace is not a git repo or has no remote configured.
2. Fetch the raw upstream markdown (WebFetch or `curl`). Save the full text to a temp file. Upstream now publishes a plain 7-column Markdown table directly; every data row begins with `| YYYY-MM-DD | ...` and detail links are already relative (`[详情](recommend/<file>.md)`).
3. Run `scripts/sync.py` to parse upstream table rows, diff against the local README, and print the new rows. The script:
   - reads upstream lines starting with `| YYYY-MM-DD |` that contain a github.com link,
   - reads the local README and collects all existing `[owner/name](https://github.com/...)` labels (normalize `\_` and `%5F` when matching),
   - emits only upstream rows whose repo is not already present locally, preserving upstream order (already date-descending).
4. Insert the emitted rows directly under the table header (after `| --- | ... |`), before the first existing row. Update the `(N个)` count to `existing + new`.
5. Do not create per-project `recommend/*.md` detail files in this repo — those live upstream. Keep this skill to table sync only.

## Rules

- Never duplicate a repo already listed. Match on the `owner/name` label, ignoring `\_` vs `_` and `%5F` encodings.
- Preserve the upstream wording and category verbatim; do not paraphrase.
- Keep rows in date-descending order; new rows go at the top of the table, existing rows stay where they are.
- Pipe characters inside cell text must be escaped as `\|`.
