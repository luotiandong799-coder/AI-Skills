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

## r1221B-1 · 性能数字先过七问：调好、算上限、数错误、交替重跑、看端到端、确认工作真发生（来源：GitHub `backnotprop/pstack`·`skills/benchmark-checklist/SKILL.md`（SHA `88546fa684c003625a13d61b975ced97b8fcb90e`），2026-12-10 r1221B 本轮实拉；逐串命中 `Write the claim you expect to make, in the words you would ship` / `Was it tuned?` / `Did it break limits?` / `Did it error?` / `Does it reproduce?` / `Does it matter?` / `Did it even happen?`）

- **★跑之前先把“准备对外说的那句话”写下来**：例如“60k 行数据集上 p50 快 30%”；七问全部用来检验这句话。先读测量脚本，标清它计时什么、计数什么、忽略什么；再看 `uptime` 负载与核数，机器忙就查谁在跑，停不掉就交替跑两侧让噪声均摊并在报告里说明。→ 判据：**没有可推翻的句子，跑完只会围着数字编解释**。
- **★两侧都要按生产实际调好，否则比的是配置不是实现**：release 构建、生产 flags/env、批处理与事务设置、连接池、冷热缓存、同版本同数据；某一侧跑默认值，而 limiter 恰好是设置（每行一次 commit、debug 构建、缺索引），这侧就是未调优，调完再比；调不了就不许选赢家。→ 判据：**拿“今天代码原样”缩小结论，不能替代把选项调好**，因为用户采用的是一个选项，不是今天的默认值。
- **★先做上限算术，再信数字**：字节/秒对磁盘与网络带宽、ops/秒×单次成本对核数、省下的时间对原环节耗时；删掉只占 10% 的环节，整段最多快约 11%。超过物理上限的结果测的是缓存、空操作或 bug，不是这项工作。→ 判据：**不算上限就无法判断“快”是否可能**。
- **★错误与“工作真发生”必须单独计数**：统计失败与非成功响应，校验输出正确而不只是存在；拒绝通常很快、超时与重试很慢。再确认计时段内请求到达服务端、行真的写入、字节真的读取、结果真的被使用；生成器没人迭代、promise 没人 await、JIT 可丢弃的结果、超时，都会给出“没发生的工作”的数字。→ 判据：**不数错误、不确认工作发生，速度提升可能只是“少干了/没干成”**。
- **★每侧至少 5 次且交替 A/B/A/B，报中位数与范围**：让预热、懒初始化、缓存与漂移不偏向任何一侧；差距小于运行间波动就是“无可测差异”，接近时用 rank-sum 或 harness 自带统计。再在旁边测用户真正等待的端到端路径（真实数据量、真实并发），把微基准结果写成整段占比。→ 判据：**微基准快 2 倍，若只占请求 1%，端到端最多快 1%**。
- **★结论四选一，并把 limiter 与缺口一起写**：faster / slower / no measurable difference / inconclusive；数字带单位、运行次数、范围、limiter；说不出 limiter、某侧未调优、无法核对错误或“工作真发生”时，必须判 inconclusive 并点名缺口。PR 正文只留一个主数字，运行明细放链接工件。→ 判据：**“显著更快”但说不出被什么限制，等于没测**。
- **与 `wb-agent-evaluation` r1218C-3 的分工**：那条管“跑前预注册判定线/噪声底、数字三件套与替代解释”，本条补**两侧调优、上限算术、错误计数、工作发生确认、交替 5 次重跑与端到端占比**，重叠约 55%，独有增量 >45%。→ **提升层**：工作流（性能基准验收）/ 可复用 Skill（七问检查单）。触发词：benchmark checklist、why not double、was it tuned、break limits、did it error、did it even happen、alternating runs、median and range、end-to-end share、inconclusive。
