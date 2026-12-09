# wb-experiment-design — 知识库（下沉内容）

> SKILL.md 只保留执行决策级核心；本文件是完整知识库。按需 Grep 定位关键词，不要整文件常驻。

## r1207B · 论文只在 README 留有“复现关键窄缺口”时才进场，且 README 优先不许被静默替换

来源：GitHub `lllllllama/rigorpilot-skills`·`skills/paper-context-resolver/SKILL.md`（SHA `f65d98f1b927f48c0db2e2e5369326c1b9943e17`）与 `references/paper-assisted-reproduction.md`（SHA `f838380c47771f665fcaa8e867b25a55566e4b2c`），2026-12-10 r1207B 一手 raw 实拉；逐串命中 `Use only when the README and repository files leave a narrow reproduction-critical gap` / `README-first` / `The gap concerns dataset version, split, preprocessing, evaluation protocol, checkpoint mapping, or runtime assumptions` / `paper link explicitly provided by the README` / `official project page or official paper page` / `arXiv or OpenReview primary paper record` / `Google Scholar only to help locate the primary source` / `do not silently replace README` / `record the conflict` / `preserve the README-first policy` / `clear distinction between direct evidence and inference`

- **★先读 README 与仓库，读不出具体问题时不要翻论文**：只有二者留下一个“复现关键窄缺口”，且已经形成具体未答问题，才允许查原文。全文摘要、创新点解释、相关工作综述、“最佳设置”猜测都不在范围内。→ 判据：**“帮我总结这篇论文”不是复现请求**；没有具体缺口时查论文，只会把复现从 README 的工程口径拖到论文的叙事口径。
- **★允许查的只有五类窄问题**：数据集版本或切分、预处理/后处理、评估协议、checkpoint 或模型变体映射、关键运行假设。→ 判据：**问题必须能改变“这次跑的是不是同一个实验”**；不改变复现口径的问题一律不查。
- **★源序固定为 README 明示链接 → 官方项目/论文页 → arXiv/OpenReview 一手记录 → Google Scholar 仅用于定位**：Scholer 不是证据源，只是找到一手记录的入口。→ 判据：**引用 Scholar 页面当证据 = 把二手索引当原文**；最终引用必须落到一手记录。
- **★README 与论文冲突时不静默替换 README**：记录冲突、分别说明两边各说什么、最终报告保留 README-first 政策。→ 判据：**“论文写的是 A，所以我改成 A”是未记录的口径政变**；正确产出是“README 说 A、论文说 B、本次按 README 跑并标注差异”。
- **★回答要分清直接证据与推断**：输出只给复现相关答案，附窄化后的源清单；推断部分显式标注，不混进直接引文。→ 判据：**读者要能看出哪句是原文、哪句是我们补的**。
- **提升层**：工作流（复现取证路径）/ 可复用 Skill（论文辅助复现核对单）。

触发词：paper-context-resolver、README-first、narrow reproduction-critical gap、dataset version、evaluation protocol、checkpoint mapping、runtime assumption、primary paper record、Google Scholar only locate、record the conflict、direct evidence vs inference。
