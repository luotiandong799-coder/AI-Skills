# r1485C · SkillReducer 两段式 / 组织形态运行时指标 / 渐进披露省钱假设不成立

## 一、21 站实拉（/tmp/r1485/C，逐站重拉）

OK 17：skills.sh 906,312｜anthropic 821,287｜ghtrending 586,291｜hf 403,253｜waytoagi 379,197｜**agentskills 249,164（本轮首次拿到实体，A/B 均超时）**｜openclaw 209,143｜pipedream 184,963｜modelscope 141,883｜dsplugin 118,081｜n8n 87,087｜deeplearning 73,514｜langflow 45,779｜activepieces 44,641｜skillhub 7,414｜ali 2,285｜dify 2,202
ERR 4：skillsmp 403 ｜ zhipu 502 tunnel ｜ ghtopics 429 ｜ fullstack 502

## 二、arXiv：`progressive disclosure AND agent`

NEW 10 篇，取 4 篇 abs：`2603.29919`、`2607.04576`、`2606.11543`、`2607.13285`。前三篇落地；`2607.13285` Harness Handbook（行为到代码的定位索引）属工程基建，与个人技能库使用面距离远，判不落。

## 三、落地 3 点

| # | 文件 | 版本 | 独点 | 提升层 | 双键查重 |
|---|---|---|---|---|---|
| C-1 | engineering/wb-skill-authoring | 1.540.9→**1.540.11** | 55,315 技能实测：26.4% 无路由描述、正文 >60% 不可执行、引用单次数万 token；路由层对抗差分补齐 + 正文分层渐进披露 + 忠实性校验 | 可复用 Skill | `SkillReducer` 0 · `路由描述` 0 |
| C-2 | engineering/wb-skill-authoring（同文件第二节） | ↑ 同版本 | 组织形态改动先看运行时行为（触及资源 1.18→3.85、有效使用 1.33→3.92），再看通过率（+4.1%）；收益依任务而定 | 工作流 | `SkillJuror` 0 · `触及资源` 0 |
| C-3 | defaults/wb-context-compressor | 4.110.2→**4.110.3** | 709 页预注册消融：强 agent 直接从问题定位页面，不加载索引，"先读目录"的省 token 假设不成立 | 工作流 | `Progressive Disclosure` 0 · `先读目录` 0 |

- 三篇正文另存 `references/r1485C_*.md`，KB 加归档指针。

## 四、腾行与复核

- skill-authoring 494→落 502→置 511（两节）→沉 r1261C-3（2,848B）+ r1226A-4（2,777B）→495
- context-compressor 498→落 505→沉 r1292A-3（3,897B）→495（另沉 r1213A-2 为 94B 碎片）
- KB 四处下沉 2 份→1 份；预算五轴 0 违规；缺口审计硬缺口 0

## 五、功能套件复核

- `wb-max-token-saver`：C-1 的"正文 60% 不可执行 / 引用单次数万 token"给它补了量化口径，但无新机制，不新增子技能；建议下批把"可执行句占比"作为自查项纳入，本轮先记在 wb-skill-authoring。
- `wb-context-compressor`：C-3 直接改其"先读索引"默认假设，已升 4.110.3。
- `wb-ponytail`：无新口径。
- 结论：三件套维持，未增删。
