# r1596A · 2026-12-25（14 站全量实拉 + openclaw 12.18 §Memory + §Skills）

## 一、14 站实拉台账（14/14 成功，首跑全 200）

- dify 180378 dcec32127e16 / n8n 521571 2061aaf402cf / langflow 45779 3d1512129f2c / activepieces 237393 71fc4693e8bb / pipedream 178008 35695e37c2b9 / anthropic-skills 237887 6e6c0a8c509d / skills-sh 943937 169a3bd6007d / skillhub 339735 959dbce355f1 / deeplearning 163940 896d41cd2f4b / trending 626112 1d48a953a857 / topics-ai 544950 fcdbb417eed3 / openclaw 291054 0759a0e185f7 / waytoagi 380705 d8c6b6ded0bc / deepseek-plugin 118093 00ac605cdd57。

## 二、openclaw 版本差集

- 新开 12.18 页（541,274 B / 12,825 行 Markdown 源）：本轮取 §Memory 4906–5456 + §Skills 5456–5655；12.17（114,456 B）、12.16（105,278 B）已拉待后两轮。

## 三、落地 6 点（双键查重通过，PR 号全仓 0 命中；#225663 已被 prompt-surface r1558A 占用弃落）

1. **r1596A-1** `defaults/wb-context-compressor` **4.111.18→4.111.19**（#225144）：手动总结与自动压缩都要保留 agent 指令+人格 alongside 项目指令。提升层：工作流/可复用 Skill。
2. **r1596A-2** `defaults/wb-context-compressor` **同版 +0**（#225165）：压缩后分叉（/btw、插件会话）用摘要+保留消息，不用归档旧历史。提升层：工作流/工具。
3. **r1596A-3** `meta/mi-memory` **1.7.6→1.7.7**（#225646）：更新最近匹配事实而非另存第二条；匹配不明确先问哪条。提升层：工作流/可复用 Skill。
4. **r1596A-4** `engineering/ei-reliability` **3.91.24→3.91.25**（#223149）：重试防重复用回执 ID；回执可能丢则首调自带 ID 并复用。提升层：工具/工作流。
5. **r1596A-5** `system/si-safety-governance` **1.3.22→1.3.23**（#229067）：无 memory_store 权限/未报告可用工具时不外发 embedding/保存；跳过不跨重启。提升层：安全边界/工具。
6. **r1596A-6** `system/session-context-audit` **1.23.3→1.23.4**（#228304）：闲置/每日重置只把近期消息带一次，不连续带入多个新会话。提升层：工作流/工具。

## 四、弃落主因

- #225663（先读技能全文再动手）已在 `system/prompt-surface` r1558A 落地。
- #225241（压缩前大工具输入换占位符）、#228103（限流打断保留原指令）、#225659（前置检查前移）、#227003（不可读链接不中断扫描）方向偏平台细节或增量不足，留观。
- embedding 尺寸/模型相关条目属模型路由/平台配置方向，不投入。

## 五、门禁

- 四件门禁全 rc=0：142 个 SKILL.md，硬缺口 0，软告警 15；三份自动镜像总表随 commit 并入。
