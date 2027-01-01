---
name: github
description: 通过 gh CLI 操作 GitHub 仓库：管理 issue、PR、CI workflow run、API 查询与代码搜索。适用：查 PR/Issue/CI 状态、调 gh api 或仓内搜代码。不适用：解决 GitHub HTTPS 被墙/推送超时（转 github-ssh-over-443）或本地 .git 损毁（转 git-repo-recovery）。
description_zh: 管理 GitHub Issues、PR 和 CI
description_en: Manage GitHub issues, PRs, and CI runs
version: 1.0.0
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
