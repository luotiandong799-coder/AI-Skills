# Agent Reach 1.6.1 云主机实装与状态机复核（真机验收）

- 日期：2026-12-02 / 环境：云主机 vm（Linux）/ 方式：按官方 `docs/install.md` 实装并跑 doctor/check，再读安装包源码比对

## 实装事实

- `uv 0.8.9` 已装；`uv tool install https://github.com/Panniantong/Agent-Reach/releases/latest/download/agent-reach.zip` → **agent-reach 1.6.1**（14 包，含 bili-cli 0.6.2）
- `agent-reach setup` → 默认渠道 github/youtube/bilibili/v2ex/web 全 ok；技能真本 `/home/user/.agents/skills/agent-reach/SKILL.md`
- 全部命令输出单 JSON，`ok/result/error.hint`

## 真机证据

| 动作 | 结果 |
|---|---|
| `check github` | `gh` → NEED_SETUP（无凭证）→ 回落 `github-api` search 通过；read → RATE_LIMITED（60/hour 无 token） |
| `check web` | jina → UPSTREAM_BROKEN（Tunnel 502），exa → 通过；通道仍 `ready` |
| `check bilibili --search` | bili-cli 通过 → doctor 变 `search_ready` |
| `bilibili subtitle BV1xx411c7mD` | NEED_LOGIN，hint 明写"让用户本人 `agent-reach login bilibili` 扫码，不要代为登录" |
| `check nosuchchannel` | BAD_INPUT，hint"Run `agent-reach channels`" |
| `github nosuchaction` | BAD_INPUT 且列出 valid: search, read |
| `update --sync-only --check` | 接受该参数（确认存在） |

## 与技能原文的差异（已修订）

1. **"doctor 七态"不准确**：源码 `channel_status()` 共 9 个状态字面量（not_added / needs_setup / needs_login / cooldown / needs_user_action / broken / search_ready / ready / unverified；另 waiting_for_extension 仅扩展桥接）。
2. **PLATFORM_BLOCKED 不是状态名**：全失败动作都是 PLATFORM_BLOCKED 时返回 `needs_user_action`。
3. **RATE_LIMITED 无顶层 `retry_after_seconds`**：秒数被写进 `error.hint`（"Wait 3559 seconds…"）；内部有该字段但 CLI 层转成文本。
4. **验收证据逐动作且绑指纹**：`fresh_actions()` 校验 fingerprint（版本/代码签名/channel/profile/proxy/session_revision/工具版本）+ 24h；RATE_LIMITED 证据仅 1h。换代理或换号即失效。
5. **`ok` 是"至少一条后端路径通"**：web 的 jina 502 但 exa 通过 → 通道 ready；要看 `results[].attempts`。
6. **regressed 实测可用**：github search 先通过、后因限流失败 → doctor `regressed: true`。

## 落地

`research/agent-reach/SKILL.md`：标题由"七态"改"九态"，重写 doctor 判定优先级、新增 fresh_actions/fingerprint 与 attempts 两条，修正 RATE_LIMITED 字段描述，扩触发词。verify_skill_index 全通过。

## 未验证

BUSY / PLATFORM_BLOCKED 实际触发（需浏览器登录态与风控场景）；PLATFORM_BLOCKED→needs_user_action 仅由源码确认，未造真机样本。
