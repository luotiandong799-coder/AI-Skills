# 学习轮 r1001C · webhook 投递四态降级梯子 · FileStash 下载端点契约 · Connect 用量三通道分账

日期：2026-11-21 ｜ 批次：r1001 第 3 轮（C）｜ 判重基准：r1001A/B + r1000/r999/r998/r529 各 SKILL.md 尾节 + workbuddy 721 条（无新增）

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233194 | 1471f196c206 | 同 A/B |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235663 | 858f3be02432 | 同 |
| 5 | pipedream | OK | 212288 | 05c9902f51fb | 同 B |
| 6 | agentskills | FAIL 504 | - | - | .mdx 绕法 OK specification.mdx 7166B b9079c0c10b7（同 A/B，已覆盖不落） |
| 7 | skills.sh | OK | 915763 | cce6d35dfd8c | 同 A/B |
| 8 | openclaw | OK | 305427 | d32cacacdfa6 | 同 A/B |
| 9 | modelscope | OK | 4683 | 4d8841498d5e | 恒空壳 |
| 10 | waytoagi | OK | 232680 | e7776d5f14f6 | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| pd api-reference/regenerate-webhook-signing-key.md | 8397 | 056380ec49df | WebhookDeliveryState 四态 0 命中→1 点落地 ei；signing_key_set/regenerate 披露面=av253-256 纯重复不落 |
| pd api-reference/download-file.md | 6556 | 83dc9f12fabd | s3_key pattern/302 双响应 0 命中→增量落地 ed（ed9381 只管上传面） |
| pd api-reference/list-usage-records.md | 7589 | fc2d92099dd1 | credits 三通道 0 命中→1 点落地 ed |
| n8n-io/skills README.md | 8943 | bdc35ae5dff7 | SessionStart/PreToolUse hooks+14 skills+50 refs 按需加载——cc2927/ed1754 已覆盖 hook 机制，插件安装面数量堆积不落 |
| agentskills specification.mdx（绕法） | 7166 | b9079c0c10b7 | 已覆盖不落 |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| delivery_state happy/penalty/life_support/deactivated+有界诊断 | cc1876=记忆衰减 penalty（域不同）；si536=入站验签（面不同）；全库 0 命中 | 新，落地 ei |
| FileStash download s3_key/1day/u//302 presigned | ed9381=stashId 三态+presigned 30min 上传面（重叠~50%），下载端点契约增量>40% | 增量合并，落地 ed |
| usage credits 三通道+秒窗口+OAuth only | 全库 0 命中；connect:usage:read 服务端专属与 si r1001A 互证 | 新，落地 ed |
| signing_key_set/regenerate 披露面 | av253-256（r529C） | 纯重复，不落 |
| n8n 插件 hooks 架构 | cc2927/ed1754/ed2543 | 纯重复+数量堆积，不落 |

## 落地点（3 点，2 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | ei-reliability 2.38.0 | webhook 投递四态降级梯子（happy→penalty→life_support→deactivated）+since/last_error/consecutive_failures 有界诊断+active/delivery_backend(jvm/valkey)；"没收到事件"两域分诊（接收端坏 vs 平台停投）；deactivated 须显式恢复；平台诊断有界自留证据无限 | 工具/工作流/可复用 Skill |
| 2 | wb-execute-discipline 3.958.0 | FileStash 下载契约：GET /file_stash/download?s3_key（pattern ^1day/…/u/… TTL+用户段编码进路径）+200 二进制/302 presigned 双响应须跟随+过期回源重跑非重试下载 | 工具/工作流 |
| 3 | wb-execute-discipline 3.958.0 | 用量三通道分账：credits_used+action_run/proxy/source_emit nullable 分项+start_ts/end_ts 秒窗口 400 校验+仅 OAuth（usage:read 服务端专属）；null≠0 对账纪律；分通道归因定优化手段 | 工作流/工具 |

## 套件核查

ponytail 1.100.0 / mts 1.149.0 / cc 3.962.0：本轮增量落 ei/ed，三核心无适用增量，不升版。

## 清理

C1001-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
