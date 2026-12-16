# 学习轮 r761A · Code Mode 终止码与 doctor 纪律九条

- 日期：2026-11-11（r761 第 1 轮）
- 来源：`tools/code-mode/troubleshooting` 247,851B / `1001981a27f0`、`plugins/hooks/tool-policy` 280,419B / `377722376cac`、`gateway/security/hardened-baseline` 238,890B / `f3c8c61db16e`、`gateway/doctor/checks` 244,779B / `d85889ec8582`
- 落地：ed 3.374.0 → **3.375.0**（6 点）；kg 1.26.0 → **1.27.0**（3 点）

## 一、10 站实拉

| 站点 | 字节 | sha256[:12] | 变化 |
|---|---|---|---|
| dify | 243,127 | 7c3530c00bd9 | — |
| n8n | 491,205 | df06717b3d7f | — |
| langflow | 34,883 | 1916762f6efd | — |
| activepieces | 237,402 | 80b4fab96a18 | — |
| pipedream | 218,823 | 6ab03c7f2d92 | — |
| agentskills | 262,270 | 6d727554e77b | **+6,094（首次实质变化）** |
| skills.sh | 923,753 | 00c819cfbd31 | **−90（sha 变化）** |
| openclaw | 302,256 | 0cae27c4f21f | — |
| modelscope | 4,683 | 70e0d36f8336 | JS 壳 |
| waytoagi | 231,398 | bfc95256e032 | JS 壳 |

## 二、判重（双键）

- `failurePhase` / `bridgeDispatchStarted` / `output_limit` / `toolKind` / `derivedPaths` 全零。
- agentskills 增量是 SKILL.md 规范页，**已有覆盖**：cc 第 593 行「version 不在 frontmatter 白名单·六字段」+ 第 749/952/1249 行 name≤64 / description≤1024 / body<500 行，故**整页不落**（纯重复）。
- skills.sh 变化仅在首页导航与 leaderboard 壳层，`npx skills add` 已在 ed 第 2588 行有完整 CLI 条目，**不落**。

## 三、落地 9 点

| # | 文件 | 点 | 提升层 |
|---|---|---|---|
| 1 | ed | 七类终止码；guest 改不了终止码；failurePhase input/bridge/guest 三分；bridge 出处只来自宿主；bridgeDispatchStarted 先核对再重发 | 工具 |
| 2 | ed | output_limit_exceeded 只给"无法序列化进有界投影"；普通超大成功结果截断仍成功 | 模型 |
| 3 | ed | 语法错在源准备阶段拒（1-based 行列、先语法后 module-access、必须重发不 replay）；`?.` 后除号需括号 | 可复用 Skill |
| 4 | ed | 执行器不自动切换；quickjs 需 bundled runtime；显式选择压过通用 disable 但不压过显式 deny | 工具 |
| 5 | ed | toolKind/toolInputKind 宿主权威判别；derivedPaths 仅 best-effort；requester 缺字段=未证明；trigger 非授权 | 模型 |
| 6 | ed | 60 秒加固基线（回环+token、dmScope per-channel-peer、messaging profile+deny 四组、workspaceOnly、exec deny+ask always、elevated 关、visibility agent、agentToAgent 关） | 工作流 |
| 7 | kg | Doctor 只报问题；健康清单走 skills check / plugins list | 工作流 |
| 8 | kg | 归属证明不了就不改（legacy Tailscale 路由只报不改） | 模型 |
| 9 | kg | 清理不确定就保留 findings + 追加 cleanup 诊断；更新期推迟 MCP 并记录 follow-up | 可复用 Skill |

## 四、复核

- ed 3.375.0：1,738,642B / 5,465 行 / LF（crlf=0），新增 10 行。
- kg 1.27.0：109,120B / 426 行 / LF（crlf=0），新增 6 行。
