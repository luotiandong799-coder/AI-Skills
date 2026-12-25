# r1594B · 2026-12-25（14 站全量重拉 + openclaw 12.15 §Models and Providers 首挖）

## 一、14 站实拉台账（14/14 成功；skills-sh 503 重试 1 次成功）

| 站点 | 字节 | sha12 | 词数 | 备注 |
|---|---|---|---|---|
| dify | 180378 | 9a7310c1511d | 10932 | 同 |
| n8n | 521571 | 7eba22361a38 | 54500 | 同 |
| langflow | 45779 | 2bba65999a96 | 1026 | 同 |
| activepieces | 237393 | 1b96767796d2 | 15893 | 哈希变 |
| pipedream | 178008 | 3790384cb441 | 7214 | 同 |
| anthropic-skills | 238201 | dde58e318169 | 7215 | 哈希变 |
| skills-sh | 943937 | 212419b33741 | 19564 | 503 重试1次 OK（哈希同） |
| skillhub | 339733 | d28eed232cbb | 21469 | 哈希变 |
| deeplearning | 163941 | f8d73e3fddda | 11224 | 同 |
| trending | 626116 | f4ad776fd643 | 2774 | 哈希变 |
| topics-ai | 544989 | 08a18311c583 | 1943 | 哈希变 |
| openclaw | 291054 | bb62e8240469 | 6722 | 同 |
| waytoagi | 380705 | 6f14c5eb11a5 | 27121 | 同 |
| deepseek-plugin | 118093 | dea4f41900b9 | 10329 | 同 |

GitHub Trending（18 仓）：与 A 轮同一套（`nextlevelbuilder/ui-ux-pro-max-skill`、`google-gemini/demolab`、`google/skills`、`NVIDIA/NOCA`、`earendil-works/pi`、`stablyai/orca`、`kalil0321/reverse-api-engineer`、`f/prompts.chat`、`hacksider/Deep-Live-Cam`、`alibaba/open-code-review`、`BerriAI/litellm`、`fastrepl/anarlog`、`anthropics/skills`、`pingdotgg/t3code`、`anthropics/sandbox-runtime`、`pydantic/monty`、`Thysrael/Horizon`、`x119/OpenIHU`）。

## 二、openclaw 版本差集

- `releases/2026.12.15.md`：本轮挖 §Models and Providers 6644–7490（约 846 行，9 个 Accordion、70 条 bullet：Switching models in long conversations / Local models and provider setup / Thinking levels, speed and agent behavior / Steering replies, retries and fallback models / Claude Code and Claude CLI / Codex conversations and project instructions / Google Antigravity and native ACP chats / Prompt caching, token counts and costs / Images, video, music and speech）。
- 按用户既定方向（不投入模型路由/网关/多模型切换/本地部署）只筛上下文、护栏、权限隔离与诊断类条目。

## 三、落地 6 点（双键查重通过，PR 号全仓 0 命中）

1. **r1594B-1** `engineering/ei-reliability` **3.91.21→3.91.22**（#217857 / #217861）：可选严格循环检测（`repetitionGuard=aggressive`）能抓顺序变化的重复行（可能误伤有意重复）；`repetitionRecovery=continue-once` 让被拦的模型从已保存工具结果再试一次（多一次请求、可能更贵、默认关）。
2. **r1594B-2** `defaults/wb-context-compressor` **4.111.17→4.111.18**（#222296）：启动/回到 native ACP agent 时通过裁剪更早历史腾空间，不截当前消息与指令。
3. **r1594B-3** `defaults/ci-context` **2.31.40→2.31.41**（#222417 / #219476）：bootstrap hooks 提供的嵌套 AGENTS.md 字符数单列；`/context` 标出确认用了 `AGENTS.override.md` 的情况，不确定的字符数标 unverified，被跳过的文件在 `/context json` 记 `overridden`（消费方需当合法 `injectionStatus` 值）。
4. **r1594B-4** `engineering/wb-artifact-verification` **2.607.19→2.607.20**（#223923）：视频生成重试用同一本地路径的替换图片/片段/音频，音乐生成检查参考图是否改过；重试前保持文件可用；直链交给提供方的不做变更检查。
5. **r1594B-5** `system/si-safety-governance` **1.3.18→1.3.19**（#218002 / #218250）：受限 Antigravity 聊天/子代理在可隔离掉 Antigravity 自有工具与定制时可免原生运行时同意启动；隔离失败就停不开不受限会话；需账号验证时诊断指向该会话 logs 目录；state 目录须在 Git 仓库外。
6. **r1594B-6** `engineering/wb-debug-loop` **1.471.20→1.471.21**（#222772 / #222816）：例行警告（缺模型元数据、WebSocket 自动退 HTTPS）只写日志不打断聊天；带额外指引的警告、重试状态与最终失败照常显示。

## 四、弃落（§Models and Providers 未落条，主因：模型切换/路由方向不投入）

- 模型切换/回退方向不投入：#208983（切直连模型送更短历史保原目标+近期）、#222383（直连模型保留整段直到压缩、摘要可超常规交接上限）、#222445（压缩后切模型首个跟进被旧摘要覆盖已修）、#222553/#222655（切 CLI 送选定历史不改保存的聊天、回 Codex 线程补齐遗漏）、#223972（历史回放可超 100 条按尺寸上限）、#222172（steer 可发给 fallback 模型而不改已选模型）、#211877/#6870（共享行为配置不可用即停不换模型）、#220092、#223387、#223952、#221766、#217981、#218192、#218402、#218820、#215464、#218795、#214198、#223189、#222603、#219175、#224184、#210773、#217261、#165481、#220524——方向不投入或平台细节。
- 高潜未落（留给后续轮）：#222444/#222576（摘要失败仍显示 provider 错误，修好可在同聊天重试）、#214648/#222464（被丢弃的前台压缩摘要也计 token 与费用）、#222393（严格 prompt cache 校验挡住纠错摘要重试）、#219137/#163259（新缓存全未用告警、>100% 无效计数剔除）、#222460/#222296（Antigravity 限流/服务错重试一次、有进展的 404 也重试一次）、#222080/#220633（配置重载打断重试时从保存的对话续、不重跑已完成工具）、#222284/#219137（隐藏恢复指令留到压缩以复用缓存）、#218235/#218773（切回 ACP 后补压缩期间他模型的消息）、#219507/#224107（过期检查点后 caption 仍可用）、#224199/#223818（新截图优先于旧图）、#223818/#222226（可选沙箱网页搜索默认排除）。
- 其余数据库/成本/平台细项（#223189、#222142、#218192、#217972、#219224 等）判据弱，不投。

## 五、功能套件

wb-ponytail 498 行 / wb-max-token-saver 499 行 / wb-context-compressor 499 行（4.111.18，本轮吸收 r1594B-2）——覆盖完整，无增删。

## 六、门禁

四件 rc=0（142 个 SKILL.md，硬缺口 0，软告警 15）。
