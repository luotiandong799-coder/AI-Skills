# 技能库批量盘点、合并与话语重构 SOP（含防中断与门禁预检）

> 来源：2026-12-24 反重力 AI 全库整理会话（143 → 126，154 步完整思考链与工具轨迹）实战经验提炼，并由 WorkBuddy 补入其额度中断后暴露的 4 个失误教训。
> 配套硬规则：`00_技能话语与分类规范.md`（AFSS v1.0 话语与分类定式，本文件不重复其条文）、`AGENTS.md` §0.21 / §0.22、rules/06。

## 一、动手前：先读门禁源码、跑基线、锁真解释器

1. **先读门禁脚本源码再动刀**：改技能库前先读 `_tools/skill_gap_audit.py`、`module_classify.py`、`verify_skill_index.py`、`dsh_sync.py` 的硬判据（限额、禁词、KB 检查逻辑、锚点），明确「什么会被拦」再设计改动，不凭猜测。
2. **跑改动前基线**：先执行一遍现有门禁记录基线（原本就存在的告警 vs 本次引入的告警分开算），避免把历史问题误判为自己的回归。
3. **锁定带依赖的真 Python**：
   - PATH 上 `python` 可能是 Windows Store 占位 stub（退出码 9009），或裸 uv Python（无 `yaml`）。
   - 首选：`C:\Users\ph_oe42p4rsdk13\.workbuddy\binaries\python\envs\default\Scripts\python.exe`（实测 3.13 带 `yaml`）；备选：`ph_5uawk7xm6j0e\skills\envs\default\Scripts\python.exe`（部分环境无 yaml，用前先 `import yaml` 探测）。
4. **审计产物隔离在 scratch**：盘点脚本、inventory JSON、相似度报告、批次审查文件一律放会话 scratch 目录，**不放进技能仓库工作树**；开工若发现前人遗留的 `_tmp_*` 先核实清理，防 untracked 污染与误提交。

## 二、全量盘点：多维画像 + 真实证据定去留（不凭名字像不像）

1. **画像字段**：路径、`version`、`module/modules`、description 长度/语言/负边界、正文行数、KB 大小与 r 条目数、子目录与文件树、相邻技能首段正文。相似度（如 Jaccard ≥0.22）**只作候选初筛**，不作合并依据。
2. **去留四态判据（结合实证）**：

   | 证据 | 判定动作 |
   |---|---|
   | 共享同一接入样板 + 同流程不同阶段（如 12 个 CNKI 微技能） | 合并进主技能 `references/stages/`，去重复样板，触发词取并集 |
   | 功能高度重叠且规则互相冲突（如多套学术降 AIGC） | 并入主力润色技能，互补的专门轨（英文轨/双轨打分/防御写作）保留并锐化边界 |
   | 本机依赖缺失但脚本/dry-run 仍可校验（如无 Visio 的 auto-visio） | 合并进相邻可用技能的 `references/` + `scripts/` 保留资产，标注环境前提，不彻底销毁 |
   | 频率低但 `usage-log.json` 有真实调用、或被规则/流程显式引用 | **保留**，只补规范字段，不因「小/冷门」误删 |
   | 名字相近但通道/机制不同（微信 GUI 控制 vs Claw 推送 vs 消息回复大脑；`pi-perception` vs `multimodal-intelligence`） | **不合并**，在 `不适用：` 中互相转介 |
   | 平台内置技能、专用目录（`.system` 等） | 不碰 |

## 三、分叉、密钥与引用面保护（动刀前必做）

1. **分叉冲突面预判**：有本地未推 commit 或与远端分叉时，先 `git diff-tree --no-commit-id --name-only -r <commit>` 分别列出本地/远端改动文件，确认重叠面再 `pull --rebase`；只处理重叠项，不盲目大 stash。
2. **公开仓库密钥隔离 SOP（重要）**：
   - 发现 `decision_model.py` 等文件含未提交 API key/凭据改动，而仓库为 public → **绝不 `git add`**。
   - 若 rebase 或切分支要求干净树：先把该文件原样复制到留档目录（如 `留档\...\decision_model.py.local`）→ rebase → **立即从留档复制回工作区恢复本地配置**。
   - 提交用显式路径或 `git add -A` 后 `git restore --staged <敏感文件>` 剔除；旧历史已含密钥则如实提醒用户轮换（不强推改历史）。
3. **四维引用扫描**：合并/删除前全局扫描被删技能名，覆盖：① 其他 `SKILL.md` 与 `references/`；② 根目录 `00_*.md` 索引/手册；③ `_tools/*.py` 脚本与 `module-memory/`；④ 外部 `rules/`、`agent-guild/`、`AGENTS.md`、`MEMORY.md`、活跃任务指针。
   - **活跃文档、索引、脚本、路由表**：全部改为新技能名/新路径。
   - **历史共学记录、历史日志原文**：保留历史事实不改（只改索引类指针页）。
4. **他方自留地保护**：合并/规范化涉及其他成员（如豆包）自留地技能时，用户明确授权的字段（如 `description`）可改，**正文一字不动**，并在共学广播和预读指针中显式声明「正文未动、仅改 frontmatter」，维护跨 agent 信任。

## 四、零信息丢失整包合并 SOP

1. **整目录资产迁移，不打平**：把被并包的 `references/`、`scripts/`、`assets/` 与二进制模板（如 `.vsdx`）整体迁入目标技能对应目录；**禁止只拷 SKILL.md 丢脚本和模板**。
2. **命名空间隔离防撞名**：若被并包文件多或与主包 `references/` 同名（如 `knowledge-base.md`、同名专题 md），不要盲覆盖——迁入目标 `references/<专题子目录>/`（如 `references/governance/`）隔离。
3. **撞名 KB 显式合并**：两个 `knowledge-base.md` 不互相覆盖，做内容合并或主 KB 挂接；所有从旧正文拆出的独立 `rXXXX` 全文文件随包迁移。
4. **相对链接同步重写**：正文迁入新层级后，把 `references/formats.md` 等相对路径改为新位置；在 SKILL.md 中引用子目录文件写全 `references/<子目录>/...`。
5. **微技能正文下沉去样板**：剥离被并技能的 YAML frontmatter，去掉各阶段重复的接入/证据样板段，保留各自独有步骤脚本与参数，触发词与原别名在主技能 description 和正文路由表中取并集。
6. **合并后立即跑结构门**：每完成一批合并先跑 `skill_gap_audit.py`（不带 `--full` 的快速门）验证断链和 frontmatter，及时修，不攒到最后。

## 五、百级技能话语批量优化：分批紧凑审读 → 病灶归纳 → 字典化重写

1. **不逐文件 Read 上百次**：用脚本抽取紧凑摘要，每 40–45 个一批（如 126 个拆 3 批），每行只给 `rel | version | module/modules | 行数 | DESC(字数): 全文 | HEAD: 正文首3行截200字`。3 次读取即可审完全库，上下文开销极小。
2. **先审出具体病灶再写脚本**：常见病灶有 desc 里重复路径段、尾部关键词垃圾堆砌、超长（>320）、纯英文、缺 `适用/不适用`、缺 `version`、正文 H1 后无直答句。病灶确认后写 `DESCS = {rel: text, ...}` 显式字典一次性应用——**可审、可 diff、可定点修，胜过黑盒正则乱改**。
3. **尖括号即时自纠**：四段式禁 `<` `>`，含比较关系时不要用 `<4.0` 或 `画面>字幕`，改写为「低于 4.0」「画面优先于字幕与标题」；规则维护类脚本改完自己也过一遍 `skill_gap_audit.py`。

## 六、新规则落地闭环：单源 → 硬门 → 多载体同步（带回滚说明）

1. **五层同步**：单源规范 md → 机检脚本硬编码限额与禁词（挂 pre-commit / pre-push）→ `dsh_sync.py` 增加目标文件与锚点校验 → 主 `AGENTS.md` 新增独立小节（**必须自带「回滚：删本节并恢复限额即可」**）→ `MEMORY.md` 只加**单行短指针**（控 4000 字上限），同步总线 `universal.md`、共学预读与广播（含他方自留地说明）、DSH `prompt-inject.md` 的 md5 与内联锚点。
2. **幂等索引脚本 + assert**：批量改大索引表（如 `00_总目录` §3/§3.6/§4）用 `re.subn(...)` 并 `assert 替换次数 == 1`、计数 `assert sum(...) == 总数`，防正则失配静默写坏表格；比手改超长单行表格安全。
3. **junction 清理红线**：同步各客户端 skills junction 时，先算「期望集合」与现有集合差集；多余 junction **只用 `rmdir` 删链接本身，绝不用 `rmtree` / `Remove-Item -Recurse`**（防穿透删 D 盘真身）。核对 customSkillDirs 指向的 8 类目录后，不以 `.workbuddy/skills` 单目录条目数少就误判缺技能。

## 七、反面教训补强（本次中断暴露的 4 个坑，后续必防）

1. **分阶段 commit 落检查点，不把全库改动押到最后**：大批次重构按「① 合并与引用迁移完成 → commit；② 话语批量优化完成 → commit；③ 规则与门禁上线 → commit」分段提交（commit 前可跑本地门禁）。否则像本次会话跑到 154 步额度耗尽时，几百个文件改动全漂在未提交工作区，随时可能被并发自动化卷走或冲突。
2. **合并/删目录后必跑 pre-push 同款 KB 差量门**：日常 `skill_gap_audit.py --full` **不含** `--kb-diff`！凡涉及合并/改名/删目录，push 前必须本地先跑：
   `python _tools/skill_gap_audit.py --full --kb-diff origin/main`
   并注意其比较的是 `origin/main..HEAD` 的已提交差异（未 push 的旧本地 commit 里新增的 `## rXXXX` 也会被算入）。若被并技能的 r 条目移到了子目录 KB，必须在目标技能主 `references/knowledge-base.md` 也补上对应 `## rXXXX` 小节（可写摘要+指向子目录全文的指针），否则 pre-push 判硬缺口拒推。
3. **MEMORY 上限对「所有真实副本」逐个验**：`check_memory_limit.py` 不带参数只查默认那一个路径（personal 目录）；若 `~/.workbuddy/MEMORY.md` 等其他副本也被改过，必须显式传路径跑：
   `python _tools/check_memory_limit.py "C:\Users\ph_oe42p4rsdk13\.workbuddy\MEMORY.md" --fix`
4. **收尾门禁清单一次跑全，不只跑同步脚本**：全套顺序 = `module_classify.py --fix` → `verify_skill_index.py --fix` → `dsh_sync.py`（同步真身）→ `dsh_sync.py --check` → `skill_gap_audit.py --full --kb-diff origin/main` → `check_memory_limit.py`（所有副本）→ 干净树提交 → `pull --rebase` → push（一次）。长链操作分步打印退出码，某步失败立即停，不带病往下跑。
