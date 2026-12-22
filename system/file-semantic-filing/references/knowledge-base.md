# 知识库（Knowledge Base）

## r1525A-2 · 合并只在"确认同一实体"时做：吸收页留盘做别名解析，链路上限 8 跳，绝不按名称相似度合并（来源：docs.openclaw.ai `plugins/knowledge/corrections`（合并小节），2026-12-22 r1525A 实拉；逐串命中 `When two pages of the same type are confirmed to be one entity` / `The absorbed page stays on disk` / `Records that name it are not rewritten` / `Its own field values win; conflicts are reported` / `Bodies are never merged automatically` / `Chains resolve up to 8 hops to an active page` / `Cycles, dead ends, and longer chains are invalid` / `never merge on name similarity alone` / `Automatic merging, merging claims or relationships, and merging across types are not supported` / `exact normalized title (weak)`）

- **★合并的准入条件只有一条：已确认是同一实体**（用户说了，或来源里写明）。名称相似、标题归一化相同只是**弱信号**，不能作为合并依据。→ 判据：合并请求里必须能指出"谁确认的/哪句话说的"，指不出就退回逐条修正。
- **★被吸收的页不消失，改成跳转**：吸收页留在盘上，此后所有**指向它的引用不改写**，读取时解析到存活页。→ 判据：批量改写引用是最容易漏的活；"留页做别名＋读时解析"把 N 处改写降成 1 处登记。
- **★字段冲突要报不要并**：存活页拿吸收页缺的标题、别名、标签、证据与字段；**它自己已有的字段值优先**，冲突单独报告。正文**永不自动合并**，要合并得人工给一份新正文。→ 判据：自动"取并集"会把两个不同口径的值混成一个。
- **★别名链最多 8 跳，环/断头/超长一律判无效**：指向它们的记录会被隐藏。→ 判据：合并回滚（undo）只撤销它加的东西，**保留之后的人工编辑，也不回退标题与正文**，所以链越长越难回滚。
- **★不做的三件事要写进契约**：不自动合并、不合并 claim 与关系、不跨类型合并。→ 判据：把"不支持"写清楚，比事后解释"为什么不一致"便宜。
- **判重**：库内 `别名跳转` · `8 跳` · `never merge on name similarity` 均 0；与 §r1524C-1（删除验收）不同轴——那条管删，本条管并。**提升层**：工作流（实体合并流程）／可复用 Skill（合并前四问：谁确认的、谁被吸收、字段冲突列了吗、正文要不要人工合）。触发词：实体合并、同一实体、别名、absorbed、名称相似、合并回滚。

## r1525C-3 · 记录身份只认 frontmatter：ID 不从文件名或标题推导，未知字段原样保留，坏文件留盘进诊断而不是删掉（来源：docs.openclaw.ai `plugins/knowledge/records-and-ontology`，2026-12-22 r1525C 实拉；逐串命中 `never from the filename, title, or alias` / `Unknown frontmatter survives reads and page saves` / `Duplicate IDs stay listed` / `exact lookup returns no record` / `stay on disk and appear in diagnostics` / `stay inspectable and are marked invalid` / `Filing elsewhere is a diagnostic, not a move or an invalid record`）

- **★身份来自记录本体（frontmatter 的 ID），不是文件名、标题或别名**：改名/挪目录不该改变身份；反过来，同名的两个文件也不是同一条记录。→ 判据：任何"按文件名匹配记录"的脚本都是潜在的错配源。
- **★未知字段读进来要原样写回去**：旧版本读到新字段时保留不丢，才算前向兼容；"只写我认识的字段"会把别人的数据吃掉。
- **★坏数据留在盘上进诊断，不要"顺手清理"**：信封或 YAML 非法的文件保留原样并出现在诊断里；本体数据或引用无效的记录仍可检视，标记为 invalid。→ 判据：自动删除"读不出来的文件"，等于把可修复的错误变成不可恢复的丢失。
- **★重复 ID：列出来，但精确查询不返回**：让重复可见而不是静默取第一条，才是最省事的处理。
- **★位置只是诊断**：归档到非主目录属于诊断项，**既不是移动也不是无效**；不要把"放错地方"直接判为坏记录。
- **判重**：库内 `frontmatter` 身份条 · `未知字段保留` · `坏文件留盘` 均 0；与 §r1525A-2（实体合并）分工——那条管两个记录何时是一个，本条管一条记录凭什么算它自己。**提升层**：工作流（文件型数据库的容错）／可复用 Skill（记录身份与容错检查单）。触发词：frontmatter、记录 ID、前向兼容、诊断、invalid、重复 ID、归档位置。
