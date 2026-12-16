# 学习：Agent Reach 的排障契约与版本治理（2026-12-02 · 经 GitHub 工具实读）

## 信源

GitHub MCP 直读 `Panniantong/Agent-Reach`：`llms.txt`（3,079B）、`docs/troubleshooting.md`（6,453B）、`docs/install.md`（3,341B）、根目录清单。未使用 raw/curl。

## 新增落地点（5 点）

文件：`research/agent-reach/SKILL.md`（第二节「排障与版本治理」）

1. **错误码=下一步动作**：NEED_SETUP / NEED_LOGIN / UPSTREAM_BROKEN / TIMEOUT / RATE_LIMITED / NOT_FOUND / BAD_INPUT 各自对应固定动作；NEED_LOGIN 不得删凭据、UPSTREAM_BROKEN 不得循环重试、RATE_LIMITED 不得换账号或后端继续打（反封禁边界）。
2. **doctor 七态 + regressed**：search_ready 只证明搜索动作通过（24h 内非空），不等于读/字幕可用；"上次还好这次坏"只能由 `regressed: true` 断言。
3. **会话≠认证、阻塞分两级**：保存的登录态必须 `check <channel> --search` 才算数；PLATFORM_BLOCKED 停手找用户，BUSY 是单浏览器串行占用、排队而非重试；不得清风控锁或换 profile 硬闯。
4. **升级可回滚**：`uv tool install --force .../tags/v<prev>.zip` + `update --sync-only` 把程序/工具/skill 对齐回旧版；pinned 工具版本保持、移除的默认渠道跨更新不复装；`meta.update` 先告知再更新；9222 被占用用 `browser-port` 迁移而非关掉别人的工具。
5. **技能单真本 + 链接分发**：真本 `~/.agents/skills/agent-reach/SKILL.md`，其余 AI 目录是链接；`skill unlink` 让某目录不被 setup/update 触碰；改内容只改真本。

## 提升层

工具（错误码路由 / 状态机 / 回滚 / 端口）/ 工作流（验收口径、反封禁、共存优先）/ 可复用 Skill（单真本分发）。

## 复核

`verify_skill_index.py --fix`：全部通过。
