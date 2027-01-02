---
name: recommended-repos-sync
description: 全量同步 OpenGithubs/weekly 已合并 PR 的推荐项目到 Awesome-OpenRepos README。Use when the user asks to 同步推荐仓库、更新推荐列表、全量同步合并 PR 项目或拉取最新 recommedlist-Readme.md。Do not use for authoring new single project detail pages.
---

# Recommended Repos Sync

保持本仓库 `README.md` 的用户推荐项目表与 `OpenGithubs/weekly` 全部已合并 PR 的推荐项目一致。

## 数据源

- 上游总列表：`https://github.com/OpenGithubs/weekly/blob/main/recommedlist-Readme.md`（raw 同路径）
- 上游推荐文件：`weekly` 仓库 `recommend/*.md`（排除 `README.md`）
- PR 归属：`weekly` 仓库 git 历史中每个推荐文件引入提交对应的合并 PR
- 本地目标：`<workspace>/README.md` 中 `## 用户推荐项目列表 (N个)` 下方的 8 列表格

## 表格格式

`| #PR | 推荐日期 | 项目名 | 推荐标签 | 项目地址 | 分类 | 项目介绍 | 详情页 |`

- `#PR`：`[#N](https://github.com/OpenGithubs/weekly/pull/N)`；无合并 PR（直接推送）填 `-`
- `推荐日期`：该 PR 的**合并日期** `YYYY-MM-DD`，数据取自 GitHub 已合并 PR 接口（`https://github.com/OpenGithubs/weekly/pulls?q=is%3Apr+state%3Amerged` 对应 API `GET /repos/OpenGithubs/weekly/pulls?state=closed` 的 `merged_at` 转 UTC+8），不取推荐文件日期、项目提交日期或 PR 创建日期；无 PR 行沿用原值
- `推荐标签`：保留反引号原串，如 `` `潜力` · `项目活跃` ``
- `项目地址`：`[owner/name](https://github.com/owner/name)`
- `详情页`：绝对路径 `[详情](https://github.com/OpenGithubs/weekly/blob/main/recommend/<file>.md)`
- 每行固定 8 列（含首尾竖线共 9 个 `|`），不使用相对路径

## 同步流程

1. 先同步两端仓库：

```bash
git -C <workspace>/Awesome-OpenRepos pull origin main
git -C <weekly_dir> pull origin main     # 本地无克隆时先 clone OpenGithubs/weekly
```

2. 运行校验脚本：

```bash
python3 .trae/skills/recommended-repos-sync/scripts/sync.py <weekly_dir> README.md
```

脚本以总列表行为基准，结合 `recommend/*.md` 与 git 历史计算应有状态，并输出差异：缺失的上游行、PR 列不一致、推荐日期与合并日期不一致、总列表漏收的合并 PR 文件、本地多余行、排序与计数异常。

3. 按输出修正 README：
   - 补齐缺失的上游行与漏收的合并 PR 文件；漏收文件从推荐文件解析：
     - 项目名：`# 项目短标题:` 压缩为定位短语
     - 项目地址：`- **项目地址**：` 的仓库地址
     - 项目介绍：`- **项目简介**：` 一句话（保留全角标点）
     - 推荐日期：取 GitHub API 中该 PR 的 `merged_at` 转 UTC+8 日期；无 PR 时沿用文件名日期；分类与标签按内容与 stars 判断（图例见 README）
   - PR 列以脚本映射为准，直接提交的保留 `-`
   - 已有行的推荐日期按各 PR 的 `merged_at`（UTC+8）刷新，脚本已自动校验
   - 删除本地多余或重复仓库行
4. 排序：全表按 PR 编号倒序（数字大在前），`-` 行排在末尾；同一 PR 保持推荐文件原有顺序。
5. 更新标题 `## 用户推荐项目列表 (N个)` 的 N 为表格数据行数。

## Rules

- 一个仓库一行，按项目地址列 `owner/name` 去重，忽略 `\_` 与 `%5F` 编码差异
- 文案、分类、标签逐字沿用上游总列表或推荐文件，不改写
- 来源覆盖全部已合并 PR 的 `recommend/*.md`：总列表漏收的条目同样要补入
- PR 归属：引入提交标题以 `(#N)` 结尾取该 PR；否则取引入提交之后最早的 first-parent 合并提交 `Merge pull request #N`；引入提交本身在 main 第一父链上视为无 PR，填 `-`
- 推荐日期统一按 PR 合并日期：来自 GitHub 已合并 PR 接口的 `merged_at` 转 UTC+8 日期（有 `GITHUB_TOKEN` 环境变量时脚本自动带上减少限流），与上游总列表的推荐文件日期不一致时以合并日期为准
- 表格单元格内管道符转义为 `\|`
- 排序固定为 PR 编号倒序，不再按推荐日期排序
