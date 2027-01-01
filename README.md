# AI-Skills 技能仓库（唯一真身 ph_z3ykfymlbg0z/skills）

WorkBuddy / DSH / 豆包 / Codex / 反重力AI 共用的技能与记忆仓库（GitHub：`ph_rccwisknofob/AI-Skills`）。
**四层导航**：① 技能 = 8 类物理目录（`类别/技能名/SKILL.md`）② 能力视图 = 十三模块逻辑标签（`module:` / `modules:`）③ 分类总表 = `module-memory/00_技能分类总表.md` ④ 总入口 = [`00_总目录_所有AI入口.md`](00_总目录_所有AI入口.md)（任何 AI 先读它）。

> ⚠️ **分类与命名硬规矩（2026-12-23 用户强制 · 全 AI 必知必守）**：全文见 [`00_做前预读_共学三方纪律.md`](00_做前预读_共学三方纪律.md) §八 与 [`00_总目录_所有AI入口.md`](00_总目录_所有AI入口.md) §7 ⑥；机检门禁 `_tools/skill_gap_audit.py`（pre-commit / pre-push 自动跑，不过直接拒提交拒推送）。
> - 学习留痕只许 `memory/co-learn/<doubao|workbuddy>/<YYYY-MM-DD>/<YYYY-MM-DD>_<主题>.md`
> - 技能只落 8 类目录之一，**根目录禁止平铺**
> - 每个 `SKILL.md` 必写 `module:`（13 码之一）+ `modules:`（含主模块）
> - 计数只许脚本生成：`python _tools/module_classify.py --fix`

## 目录结构

| 路径 | 内容 |
| --- | --- |
| `agent/ defaults/ engineering/ media/ meta/ research/ system/ writing/` | 8 类技能（142 个 SKILL.md），见下表 |
| `module-memory/` | 十三模块镜像：`00_总索引.md`、`00_技能分类总表.md`（自动生成）、13×`MEMORY.md`；本地真身 `ph_z3ykfymlbg0z\ph_dlu3mgxynqs6\module-memory\` |
| `memory/co-learn/` | 共学区：`doubao/` `workbuddy/` 按 `YYYY-MM-DD/YYYY-MM-DD_主题.md` 落盘，规则见 [`memory/co-learn/README.md`](memory/co-learn/README.md) |
| `research/rsi-research/` | 非技能研究资产：RSI（递归自我改进）可复算评估与审计体系 v3.3，入口 [`research/rsi-research/README.md`](research/rsi-research/README.md)（26 文件：规则层/证据层/输出层 + 复算与自检脚本；15 号评审包已两层索引拆分） |
| `_tools/` | 校验与同步脚本（见「门禁与常用命令」） |
| `.githooks/` | pre-commit / pre-push 门禁（`core.hooksPath=.githooks` 已启用） |
| `00_*.md` | 根规则 / 入口：总目录、做前预读、记忆治理广播、每日学习规则、工具优胜劣汰治理、记忆管理规则等 |

## 一、8 类物理归档（技能落点）

| 类别 | 说明 | 代表技能（全量以 `00_总目录` §3 / `module-memory/00_技能分类总表.md` 为准） |
| --- | --- | --- |
| `agent/` | 跨 agent 协作 / 拷问 / 提示词库 | agent-guild · grill-me · prompt-library-40 · ai-input-enhancement |
| `defaults/` | 每会话默认长期开启 | wb-ponytail · wb-max-token-saver · wb-context-compressor · ci-context · wb-storage-audit · wb-flow-automation |
| `engineering/` | 工程执行 / 验证 / 可靠 / 技能工程 / 文档情报 / 教学 | wb-execute-discipline · wb-debug-loop · wb-spec-driven · wb-artifact-verification · wb-agent-evaluation · wb-code-review · wb-review-gate · wb-release-maintain · wb-skill-authoring · wb-doc-file-intel · vi-fact-verification · ei-reliability · wb-tdd · … |
| `writing/` | 写作 / 论文 / 简历 / 润色 / 采购 / 表达 | wb-doc-writing · humanizer-zh · resume-ai-help · cangjie-skill · visual-report-html · supply-chain-thesis-master · caigou-procurement · … |
| `media/` | 图像 / 音视频 / 生图 / PPT / 取证 | wb-visual-gen · image-processor · rg-ffmpeg-tools · wb-media-forensics · wb-ppt-production · pi-audio · … |
| `research/` | 调研 / 搜索 / 抓取 / 学术检索 | web-scrape · local-semantic-search · last30days-cn · user-centric-research · wb-hv-research · cnki-*(12) · … |
| `system/` | 系统 / GitHub / 浏览器自动化 / 安全 / MCP | si-safety-governance · si-safety · mcp-builder · github · browser-automation · windows-agent-workstation · … |
| `meta/` | 元技能 / 决策 / 复盘 / 记忆 / 进化 | mi-memory · personal-ai-os · di-decision-tradeoff · thinking-model-router · ri-retrospective · agent-evolution · pdi-forecasting · … |

## 二、十三模块逻辑分类（跨 8 类的能力视图 · 126/126 全标）

| 码 | 模块 | 主技能数 |
| --- | --- | ---: |
| `TI` | 思考 | 7 |
| `DI` | 决策 | 1 |
| `EI` | 执行 | 18 |
| `VI` | 验证 | 10 |
| `RI` | 复盘 | 3 |
| `MI` | 记忆 | 3 |
| `KI` | 知识 | 31 |
| `CI` | 上下文 | 5 |
| `OI` | 编排 | 22 |
| `PI` | 感知 | 12 |
| `SI` | 安全 | 12 |
| `AI` | 自适应 | 1 |
| `PDI` | 预测 | 1 |

- 辨读与口径说明：`OI` = 编排模块（Orchestration），截图或 OCR 把 `OI` 识别成「喂」不是源文件写错（源码给模块码加反引号也是为了减少字体粘连误读）。`module:` 首字段 = 主模块；`modules:` = 全部标签（含主模块）。逐技能清单见 [`module-memory/00_技能分类总表.md`](module-memory/00_技能分类总表.md)；索引与读取路由见 [`module-memory/README.md`](module-memory/README.md)；实时计数由 `python _tools/module_classify.py --check` 对账（本表 2026-12-28 按实测 126 修正，旧表 142 为过期值）。旧文所称 `00_总目录 §3.6` 已迁至 `module-memory/00_总索引.md`。
- **主技能数≠学习优先级**：`DI/AI/PDI` 主技能数虽只有 1，但模块记忆已 95–153KB；每日学习按 `python _tools/learning_loop.py weakness` 的真实薄弱点梯队选题（见 §0.23 与 `00_DeepLearningAI每日学习规则.md`）。
- 物理 8 类归档不变，十三模块只做逻辑分类 / 触发路由 / 缺口识别。

## 三、门禁与常用命令（仓库根目录运行）

```bash
python _tools/skill_gap_audit.py                 # 结构硬门：frontmatter + 13 模块标签（13 码）+ 共学命名（pre-commit 自动）
python _tools/skill_gap_audit.py --full          # 追加 module_classify --check（pre-push 自动）
python _tools/module_classify.py --check         # 总表 / 总索引计数对账
python _tools/module_classify.py --fix           # 重生成 00_技能分类总表.md（改技能 / 改标签后必跑）
python _tools/verify_skill_index.py              # 00_总目录 §3 / §4 + 附录C 三表对账（--fix 重写三表）
```

## 四、同步约定

- push：SSH over 443（`~/.ssh/config` 已配 `github.com → ssh.github.com:443`），一次推送，不重试、不启 VPN、禁止强推；`core.hooksPath=.githooks` 已启用。
- 云主机学习后无 GitHub 凭据：本地 push 后云主机 `git fetch && git merge --ff-only origin/main` 保持同基（见 `memory/co-learn/00_云本同步协议.md`）。
- 本地实时技能目录 `ph_z3ykfymlbg0z\skills`（junction → `C:\Users\ph_cjy3ufiwksv2\.workbuddy\skills`）保持**平铺**（WorkBuddy 加载所需）；仓库为**分类归档**，禁止在仓库根平铺技能。