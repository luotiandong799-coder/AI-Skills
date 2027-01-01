---
name: contract-clause-review
display_name: 合同条款审查
version: 1.0.1
module: KI
modules: KI,VI
agent_created: true
description: 对纯文本合同做条款树解析（映射 12 项 playbook 与编号完整性）并按 CS-001~007 核对立场台账，只报字面差异不作法律定性。适用：合同/NDA 审查、缺项与台账体检。不适用：Word/PDF 转换路由（先走 wb-doc-file-intel）或替代执业律师签审。
tags:
- legal
- contract
- clause-tree
- playbook
- ledger
- 民法典
- 合同审查
---

# 合同条款审查（本地化版）

> **来源与许可**：本地化自 DSH 插件市场 PerryLink 家族（Apache-2.0，见 NOTICE）——
> `dsh-legal-clause` v0.2.3（条款树 + 12 键 playbook + 编号完整性）与
> `dsh-contract-stance` v0.2.14（CS-001~007 台账核对规则 + 引用纪律）。2026-12-06 合并为单一技能，
> 检查逻辑用零依赖 python 重写（scripts/clause_check.py），不引入第三方运行时代码。

## 何时用哪条路径

| 输入 | 路径 | 命令 |
|---|---|---|
| 合同纯文本（.txt，每条款一行、行首编号 `1.` / `1.2` / `1)`） | A 条款树 | `python scripts/clause_check.py tree <合同.txt> [--json 输出.json]` |
| 立场台账（JSON，「表头 + 每条款一行」） | B 台账核对 | `python scripts/clause_check.py ledger <台账.json> [--config 机构口径.json]` |
| Word / PDF / 扫描件原件 | 先转文本 | 用 office 技能（docx→text）转出纯文本，再走 A；扫描件需 OCR，如实告知局限 |

本机 python：`C:\Users\ph_y0xtmyr96oiu\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe`（脚本零依赖，任意 python3 均可跑）。

## 路径 A：条款树 + 12 键 playbook

1. **拆树**：按行首阿拉伯数字编号切分，续行并入上一条；一个编号都没有 → 报错（fail-closed），不猜。
2. **12 键映射**：标题命中权重 2、正文命中权重 1，取最高分键；匹配不上显式标 `unresolved`，不隐藏不丢弃。

| 类别 | 键 | 中文关键词（节选，全表在脚本内） |
|---|---|---|
| 风险 | confidentiality | 保密、机密、商业秘密 |
| 风险 | liability_limitation | 责任限制、赔偿上限、间接损失 |
| 风险 | indemnification | 赔偿、补偿、免责、使不受损害 |
| 控制 | termination | 终止、解除、期满、存续 |
| 控制 | assignment | 转让、分包、权利义务转移 |
| 控制 | governing_law | 适用法律、法律适用、管辖法律 |
| 控制 | dispute_resolution | 争议解决、仲裁、诉讼、管辖 |
| 商务 | payment_terms | 付款、支付、价款、发票、账期 |
| 商务 | price_adjustment | 调价、价格调整、涨价、物价波动 |
| 商务 | intellectual_property | 知识产权、专利、商标、著作权、版权 |
| 履约 | warranty | 保证、担保、质量承诺、现状提供 |
| 履约 | data_protection | 数据保护、个人信息、隐私、数据安全 |

3. **覆盖与缺口**：报告 present / missing / coverage%；只数「键是否出现」，不评条款写得好不好。
4. **编号完整性**：重复编号、顶级跳号、乱序三类问题逐条列出。

## 路径 B：立场台账七条规则（CS-001 ~ CS-007）

台账 = 合同表头（contractNo/contractName/party/version）+ rows（条款号、条款主题、条款原文、本方立场、风险等级、风险说明、退让底线、是否必保、谈判责任人）。模板见 `templates/ledger-template.json`。

| 规则 | 核对什么 | 级别 | 依据类型 |
|---|---|---|---|
| CS-001 | 每条条款都摘录原文 | warn | 原则性 |
| CS-002 | 本方立场取自机构配置的取值清单（未配置则 skipped） | info | 机构配置 |
| CS-003 | 风险等级取自机构配置的取值清单（未配置则 skipped） | info | 机构配置 |
| CS-004 | 必保条款同时写明退让底线与谈判责任人 | warn | 直接 |
| CS-005 | 条款号在台账内唯一（忽略空白比较） | warn | 原则性 |
| CS-006 | 表头写明合同名称与本方主体 | warn | 直接 |
| CS-007 | 条款原文不残留未替换的占位符 | warn | 原则性 |

机构口径通过 `--config` 传入（立场清单、风险等级清单、必保取值、占位符术语），出厂为空 → CS-002/003 进 `skipped` 并写明原因，**绝不静默当作「无差异」**。

## 硬纪律（违反即返工）

1. **只列差异，不作定性**：报告中禁止出现「合规 / 违规 / 无效 / 应当签署」等定性词；每份报告固定附免责声明。
2. **引用纪律**：《民法典》合同编规范订立、效力、履行与责任，**不规范谈判台账形式**——「这一栏是空的」不得读作「违反民法典」。原则性依据封顶 warn，机构配置依据封顶 info，任何规则不得标 error。
3. **不做诉讼时效类日期算术**：时效起算点是「知道或应当知道」的事实认定，台账不记录（民法典 §188/194/195/196），此类规则一律不加。
4. **空结果 ≠ 没有问题**：所有未执行的检查逐条进 skipped；「无差异」只在全部声明规则已执行时成立。
5. **只读原件**：不修改用户输入文件；产出（报告/JSON）另存新文件。
6. **台账抄错发现不了**：路径 B 的工作对象是台账自身，不是合同正文；需要核对正文时走路径 A 并人工对照。

## 输出

- 终端 Markdown 摘要（issues 按 规则/位置/发现/期望/建议 五列 + skipped 清单 + 免责声明）。
- `--json` 导出结构化结果：每条 issue 含 id、ruleId、severity、locator（行/栏）、found、expected、fix。
- 未决清单（谈判用）：missing 键 + warn 级 issues 汇总成一页，交谈判责任人逐条补。


## 2027-01-01 回归硬规则：英文关键词按词边界匹配，短词不得在单词内部命中

- 根因：`map_key` 原先用子串包含判断全部关键词，英文 `nda` 会在 `standard` 内命中、`fee` 会在 `coffee` / `feedback` 内命中，使 AUDIT、SERVICE FEEDBACK 等无关条款被误映射为 confidentiality / payment_terms，既虚增 12 键覆盖率又漏报 unresolved。
- 硬规则：英文关键词必须满足词边界（前不接字母数字、后按 `(?:s|es)?` 允许复数后不接字母数字）；仅 `indemn`、`terminat`、`confidential`、`expir`、`assign`、`warrant`、`guarantee`、`dispute`、`transfer`、`subcontract`、`survive`、`invoice`、`patent`、`trademark`、`payment`、`representation` 这些词干保留前缀匹配；中文关键词仍按子串匹配，标题权重 2、正文权重 1 与 key 归属顺序不变。
- 回归命令（仓库根目录）：

```bash
python3 writing/contract-clause-review/scripts/test_clause_check.py
```
