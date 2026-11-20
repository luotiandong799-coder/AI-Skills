# 学习轮 r1004C · embedding 供应 JWT 契约 · project plan 治理 API · 条件 vs agent 语言判据与输出最少字段

日期：2026-11-21 ｜ 批次：r1004 第 3 轮（C）｜ 判重基准：r1004A/B + r1003/r1002/r1001 各 SKILL.md 尾节 + workbuddy 721 条（无新增）｜ 起始 HEAD=4ec21ac

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233247 | 0cc9f441c0db | 同 A/B |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235663 | ce244404ae1b | 同 |
| 5 | pipedream | OK | 212337 | 64cac461dbe8 | 同 |
| 6 | agentskills | **OK 200 恢复** | 248384 | 3ec2d05190c1 | A/B 轮 504 后本轮恢复，哈希同 r1003A；spec=sa r717C 全覆盖纯重复 |
| 7 | skills.sh | OK | 917997 | 9bf4ecfca43b | 同 |
| 8 | openclaw | OK | 305427 | d32cacacdfa6 | 同 |
| 9 | modelscope | OK | 4683 | 651cb026d65e | 恒空壳 |
| 10 | waytoagi | OK | 232680 | de5c804b0fc3 | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| ap admin-guide/guides/manage-concurrency.md | 2242 | 305495ba818b | 共享并发池概念=ed2384 覆盖、queued 不丢+指数退避=ed3106 覆盖；concurrencyPoolKey/Limit JWT claim 机制 0 命中→并入 si JWT 契约点 |
| pd list-actions.md | 42105 | 1e512c70f818 | 发现面 q/app 过滤/after-before 游标=mcp r1002C 检索契约概念覆盖，薄未单列 |
| pd create-app-override.md | 12991 | e1df01b2fcfa | sensitive password 400/cfmap/oauth_app_id nullable/owner o_/proj_/name unique per owner=r1003A 全覆盖纯重复 |
| pd delete-external-user.md | 6127 | a2fd4b9389b9 | 删用户连带全部账户资源=si480/si560 三档删除半径全覆盖纯重复 |
| ap endpoints/projects/update.md | 6192 | 8151e2994f11 | plan.piecesFilterType NONE/ALLOWED+pieces[]/globalConnectionExternalIds/maxConcurrentJobs null/displayName 禁点斜杠 0 命中→si（r1003C piece sets 第三层的具体 API，增量>40%） |
| ap agents/in-flows.md | 2591 | eed87faa2098 | "一句话不含 depends=条件不是 agent"/fewest fields 0 命中→ponytail（套件升级）；Run Agent published 版=ed r846C/ei410 覆盖 |
| ap agents/tools.md | 3857 | 0d7096f11264 | 三档钉死/flow 工具分工/自修改守卫/审计矩阵/缺查找面=ed r842C 六点全覆盖纯重复 |
| pd list-users.md | 9121 | 6a0f53d9c032 | q 按 external_id partial match/after-before 游标=发现面概念覆盖，薄未单列 |
| ap embedding/provision-users.md | 5426 | 18a99450a332 | RS256+kid+私钥不存 AP/version v3 v4 分叉 pieceSet vs piecesTags/tasks aiCredits 项目限额/concurrencyPool 成对/短 exp 换长/幂等供应 0 命中→si |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| embedding JWT 契约（v3/v4/pieceSet/并发池 claim/限额/短 exp/幂等） | 全库 0 命中（av253-256 signing key 存在≠可得只管密钥面） | 新，落地 si |
| project plan 治理 API（ALLOWED+pieces[]/globalConnectionExternalIds/null 并发） | r1003C 只提及 piece sets 第三层存在，无具体 API | 增量>40%，落地 si |
| 条件 vs agent 一句话判据+fewest fields | ponytail 确定性条件优先只有理念无语言判据，0 命中 | 新，落地 ponytail（套件升级） |
| agents/tools 六点 | ed r842C | 纯重复，不落 |
| create-app-override | si r1003A | 纯重复，不落 |
| delete-external-user 级联 | si480/si560 | 纯重复，不落 |
| 并发池概念/queued 退避 | ed2384/ed3106 | 概念重复，JWT claim 机制并入 si 新点 |
| Run Agent published 版 | ed r846C/ei410 | 覆盖，作 ponytail 点内衔接不单列 |

## 落地点（3 点，2 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | si-safety-governance 3.44.0 | embedding 供应 JWT 契约：RS256+kid+私钥不存 AP；version v4 pieceSet vs v3 legacy piecesFilterType/piecesTags（混用落空）；externalUserId/externalProjectId 映射你的软件 ID；tasks/aiCredits 项目级限额+role；concurrencyPoolKey+Limit 必须成对同 key 共享上限；短 exp 临时换长 token；幂等 skip-if-exists | 治理/工具 |
| 2 | si-safety-governance 3.44.0 | project plan 治理 API：piecesFilterType NONE/ALLOWED+pieces[] 项目级 piece 白名单（piece sets 第三层具体机制）；globalConnectionExternalIds 全局共享连接；maxConcurrentJobs null=平台默认非 0；displayName 禁点斜杠；type TEAM/PERSONAL/releasesEnabled/poolId | 治理/工具 |
| 3 | wb-ponytail 1.101.0 | 条件 vs agent 语言判据："一句话写得出且不含 depends=条件不是 agent"（确定性条件优先的可操作判据）；结构化输出只要下一步需要的最少字段（每多一个字段多一个出错点）；Run Agent 只跑 published 版 | 工作流/可复用 Skill |

## 套件核查

**ponytail 1.100.0→1.101.0（本轮语言判据+输出最小化增量升级）**；mts 1.149.0 / cc 3.965.0 无适用增量不动。

## 清理

C1004-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
