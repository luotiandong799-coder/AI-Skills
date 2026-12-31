---
name: github
description: 通过 gh CLI 操作 GitHub 仓库：管理 issue、PR、CI workflow run、API 查询与代码搜索。适用：查 PR/Issue/CI 状态、调 gh api 或仓内搜代码。不适用：解决 GitHub HTTPS 被墙/推送超时（转 github-ssh-over-443）或本地 .git 损毁（转 git-repo-recovery）。
description_zh: 管理 GitHub Issues、PR 和 CI
description_en: Manage GitHub issues, PRs, and CI runs
version: 1.2.0
display_name: github
display_name_en: github
visibility: public
module: OI
modules: OI,SI
---

# GitHub Skill（gh CLI 操作）

通过 `gh` 命令行工具操作 GitHub Issue、PR、CI Workflow Run 与 API 查询（在非 git 目录务必加 `--repo owner/repo`）。

Use the `gh` CLI to interact with GitHub. Always specify `--repo owner/repo` when not in a git directory, or use URLs directly.

## Pull Requests

Check CI status on a PR:
```bash
gh pr checks 55 --repo owner/repo
```

List recent workflow runs:
```bash
gh run list --repo owner/repo --limit 10
```

View a run and see which steps failed:
```bash
gh run view <run-id> --repo owner/repo
```

View logs for failed steps only:
```bash
gh run view <run-id> --repo owner/repo --log-failed
```

## API for Advanced Queries

The `gh api` command is useful for accessing data not available through other subcommands.

Get PR with specific fields:
```bash
gh api repos/owner/repo/pulls/55 --jq '.title, .state, .user.login'
```

## JSON Output

Most commands support `--json` for structured output.  You can use `--jq` to filter:

```bash
gh issue list --repo owner/repo --json number,title --jq '.[] | "\(.number): \(.title)"'
```

## 非交互与安全写纪律（合并自反重力/WB github 插件方法）

- **公开写操作必先确认**：评论、PR 评审/合并、建 Issue/Release、触发 Workflow 会实时通知外部协作者且不可撤回；未获用户明确指令严禁执行写命令，只读查询可随时执行。
- **非交互防挂起**：列表命令必带 `--limit N`，写命令显式传齐 `--title`、`--body`、`--base` 等全部参数，**严禁使用 `--web`**；查大 PR 先 `--name-only`、看失败 CI 先 `--log-failed` 控制输出体积。
- **本机代理提醒**：本机 `api.github.com` 直连受阻时，跑 `gh` 前显式设置 `HTTPS_PROXY=http://127.0.0.1:7897` 与 `HTTP_PROXY=http://127.0.0.1:7897`；`git fetch/push` 走独立 SSH over 443，不与 `gh` 混写在同一条命令链。

## 高频 API 进阶与 GraphQL 403 降级配方

- **GraphQL 写接口 403 自动降级 REST**：受限环境下 `gh pr create` / `gh issue create` 报 `HTTP 403` 时，立即改走 REST：
  ```bash
  gh api -X POST repos/{owner}/{repo}/pulls -f title="..." -f body="..." -f head=my-branch -f base=main
  gh api -X POST repos/{owner}/{repo}/issues/{number}/comments -f body="..."
  ```
- **提取 PR 行级评审意见**（`gh pr view` 不含行级评论，须走 REST）：
  ```bash
  gh api repos/{owner}/{repo}/pulls/123/comments --paginate --jq '.[] | {path, line, user: .user.login, body}'
  ```
- **免克隆单文件读取与更新**：
  - 只读单文件：`gh api "repos/{owner}/{repo}/contents/path/to/file?ref=main" --jq .content | base64 -d`
  - 单文件远端分支提交：先取 `git/ref/heads/main` 的 `sha` `POST git/refs` 建分支 → 取目标文件 `sha` → `PUT contents/path` 传 `branch`、`sha` 与 base64 `content`。
