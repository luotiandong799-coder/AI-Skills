---
name: wb-artifact-verification
description: 用三条独立证据源与故障注入验证生成物（代码/脚本/文件）确实可用且验证器能检出错误，严禁有副作用验证。适用：check 生成结果、确认脚本能跑、验证改动通过。不适用：核实文案/数据来源真伪（转 vi-fact-verification）或仅做 PR 风格评审（转 wb-code-review）。
version: 2.607.4
agent_created: true
module: VI
modules: VI
---
# 生成物验证（独立 oracle + 差分 + 变异测试）
三层检查清单
### A. 生成层（结构/契约）
- 存在性 + sha256 + 行数（可溯源）
- `ast.parse` 通过；`python -m py_compile` 真过编译
- 必需函数/接口齐备，**参数名与顺序**符合约定
- 反退化扫描：`TODO`/`FIXME`/`...`/空 `pass` 函数体/占位符
- 自包含性：只 import 标准库（`sys.stdlib_module_names`）
- CLI/接口契约：`--help` exit 0；非法子命令/非法入参 → 非 0 退出
- 以模块方式导入并直接调用 API（不止测 CLI）
### B. 执行层（取值正确性）
每个用例：exit code + 输出可解析 + **schema 键集合完全一致** + **值 == 至少一个 oracle** + **边界值**（0 / 1 / 空 / 负数 / 极值）+ **确定性**（同命令跑两次字节一致）。
- 差分模糊测试：随机输入 × 2 个以上独立 oracle，全量比对（记录 seed 保证可复现）
- 内部一致性：若产物输出"结果 + 过程/证据"（如编辑脚本、对齐、trace），必须**重放过程验证能推出结果**，且过程代价 == 结果值
### C. 检出能力层（变异测试）
- 至少 5 个变异体，覆盖不同失败族：**数值 off-by-one / 过滤条件弱化 / 语义静默归零 / 契约字段改名 / 边界判断翻转**
- **每个检查必须先证明自己跑到了**（到达标记，见「验证完整性三查」1）——变异体"失败"若没打标记，可能是它自己 import/构建挂了，不是被抓住
- **等价变异体必须先识别再排除**：若变异后语义与原实现完全等价（例：删掉 `sorted(key=(-count, first_pos))` 里的 tie-break —— Python dict 插入序本就等于首次出现序），它**必然逃逸**。这不是验证器失明，必须显式标注为"等价变异体，不计入检出率"，否则会误判验证失败、也会掩盖真正的盲点。
- 每个变异体**独立目录 + 原始文件名 + 随机目录名**（见坑 4 与"侧盲"），`caught = 打完到达标记后存在任一 FAIL`
- 报告里记录 `caught_by`，用于确认是"真实的取值检查"抓到它，而不是无关路径错误
<!-- 2026-09-29 r290 下沉：生成侧直连端点/完整性三查/验证通道禁副作用 3 节 → references/knowledge-base.md §早期批 -->
<!-- 2026-10-03 r396A 下沉：失败路径必须被真的跑过 全节（约 206 行）→ references/knowledge-base.md §早期批（失败路径/三界面同一内核/便利入口改值/退出码三分类/结果类别自陈不证明什么） -->
> 正文预算管理：「"verified" 必须携带可定位的证据指针且由校验器机械强制：空指针行直接拒（全文见」（全文已零删减下沉 references/knowledge-base.md §下沉·"verified" 必须携带可定位的证据指针且由校验器机械强制：空指针行直接拒（全文见）
> 正文预算管理：「"索引层无数值" 是可交付结论，不是抓取失败：Flowise/LangFlow 索引层零」（全文已零删减下沉 references/knowledge-base.md §下沉·"索引层无数值" 是可交付结论，不是抓取失败：Flowise/LangFlow 索引层零）
> 正文预算管理：「单轮评测会系统性低估：只看首轮会把「多轮后能做成」误判为「做不成」；攻击轨迹库是比又一份」（全文已零删减下沉 references/knowledge-base.md §下沉·单轮评测会系统性低估：只看首轮会把「多轮后能做成」误判为「做不成」；攻击轨迹库是比又一份）
## 验收权限面：声明集合 ≠ 生效集合（全文见 references/knowledge-base.md §下沉·wb-artifact-verification·验收权限面）
## 留痕的四态覆盖等级与「有留痕 ≠ 完整留痕」（全文见 references/knowledge-base.md §下沉·wb-artifact-verification·留痕四态）
## 空结果必须带“为什么空”：抓取失败不得计成零结果（r1205A-2） · （全文已下沉 references/knowledge-base.md 同名小节，r1504A-1 正文预算下沉）
## 源码合并不等于运行版本（全文见 references/knowledge-base.md）
## Agentic 检索要同时收“答案 + 来源清单”，别只收一段结论（r1205C-2） · （全文已下沉 references/knowledge-base.md 同名小节，r1505B-3 正文预算下沉）
## 修复见证按“标记是否还在”判回归，文件哈希变了只算漂移；每平台各自签名（r1206A-3） · （全文已下沉 references/knowledge-base.md 同名小节，r1504A-1 正文预算下沉）
## 验收清单按触发器取子集：39（全文见 references/knowledge-base.md）
## 判据不能由被验对象改（全文见 references/knowledge-base.md）
## 验收戳要能表示 none（全文见 references/knowledge-base.md）
## 漏检要升级成规则，规则要有准入门（全文见 references/knowledge-base.md）
## 只报有回执的状态：sent /（全文见 references/knowledge-base.md）
## 完整性契约：部分输出=坏输出（全文见 references/knowledge-base.md）
## 长输出断点续写 · （全文已下沉 references/knowledge-base.md 同名小节，r1445B 正文预算下沉）
## r1217A-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1454C-2 正文预算下沉）
## 触发词与适用场景（全量）
对"生成出来的东西"做独立验证并给出明确的成功/失败判定。当用户要求"验证生成结果""验证这个脚本/代码能不能跑""验证是否成功""帮我确认结果对不对""check 一下生成物""验证执行结果"，或给出"先生成再验证再反馈"这类任务时使用。核心是三条互相独立的证据源（独立算法 oracle / 外部已知常数 / 随机差分模糊测试）+ 故障注入（变异测试）证明验证器本身有检出能力，禁止只跑一次"看起来没问题"就宣布成功。另含"证明检查真的跑到了"：非零退出不等于检出（import 报错/构建失败也非零），须打到达标记；被测方须侧盲；判不出结果时"不确定"是一等判定，不得默认通过、不得伪造因果。另含"验证通道禁止副作用"：验证命令不得借检查之名做发布/部署/推送/外发。触发词：验证、能不能跑、接受态绑定单报告、harness 塑形信念、belief-rollout 诊断、终端成功看不见分叉、BIWM、证据被 harness 压缩、attestationHash 排除 checkedAt、同状态同哈希、审计四元组、启用新规则域须复审刷新、间隔截顶防计时器溢出、缺席折叠成空集合、校验两端同源自证恒真、压缩切点避开 tool 对、缺口标注禁止猜测、被调用方 commit 调用方 session、flush vs commit、transaction already closed、expire_on_commit、extract_class_name、first Component subclass、run2 not found in First、data.type 优先于 vertex_type、fault-enforcing tests、测试通过不等于正确、counterfactual monitor、recoverable checkpoint、false-alarm 2.0-3.3%、cross-provider review、explicit failure states、truncation levels、read-only 假设要实测、projectId、optInAvailable、并列时间戳分页、游标缺 tie-breaker、模型产出作观测记录、准入策略按假阳性上限、分隔符被硬编码、序列化往返不对称、夹具必须封闭、MockTransport、example.invalid、外部依赖版本假设、rule pack 快照、规则集时效、STALE 判定、readiness 文件、检查项三态、n/a 需理由、证据过期 30 天、不可判定类目、总截止、三态可用性、未审计≠干净、mock 失败不算应用失败、按请求源序、disposable checkout、检查不得改树、策略先入提交、验证不造钥、答案+来源、sources、agent 检索来源、markerVerified、承重标记、漂移不等于回归、每平台出证。
> 学习轮/来源条目共 263 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。
## r1219B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1454C-2 正文预算下沉）
## r1219C-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1454C-2 正文预算下沉）
## r1230A-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1454C-2 正文预算下沉）
## r1234B-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1461A-3 正文预算下沉）
## r1238B-1 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1240C-1 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1241C-2 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1245C-3 · （全文已下沉至 references/knowledge-base.md 同名小节，r1472 预算下沉）
## r1249B-3 · （全文已下沉至 references/knowledge-base.md 同名小节，r1472 预算下沉）
## r1251C-1 · （全文已下沉至 references/knowledge-base.md 同名小节，r1472 预算下沉）
## r1253A-1 · 验收账本先行：GATES.md 每行 CHECK/EXPECT/EVIDENCE，判据只认声明的命令 oracle（来源：GitHub `Leonxlnx/unlazy` README（SHA `18f48c03dee2`，2026-12-12 r1253A 经 GitHub MCP 实拉；逐串命中 `Write the acceptance ledger first. Execute reviewed checks. Reverify returned work. Report only what the evidence supports.` / `A runnable gate passes only when its process exits 0 and EXPECT: matches combined output` / `The checker can prove only the command oracle you declare` / `print a success-only marker after all assertions pass` / `test an absence check against a known positive control` / `measure supplied figures instead of copying them into EXPECT:` / `--status is the only mode that is always non-executing` / `A valid abandonment is terminal handoff rather than success`）） · （全文已下沉 references/knowledge-base.md 同名小节，r1448B 正文预算下沉）
## r1255A-3 · 验收拆成两条互斥信道：代码审与像素审，再用哈希封印（来源：Aaryan1524/Visualize `README.md`，SHA bb506eed，2026-12-12 实拉）（全文已下沉 `references/knowledge-base.md` 同名小节，r1497A 正文预算下沉）
## r1258A-1（全文见 references/knowledge-base.md）
## r1258C-2（全文见 references/knowledge-base.md）
## r1263A-1 · （全文已下沉至 references/knowledge-base.md 同名小节，r1473 预算下沉）
## r1263B-3 · （全文已下沉至 references/knowledge-base.md 同名小节，r1474 预算下沉）
## r1264A-3（全文见 references/knowledge-base.md）
## r1267C-1（全文见 references/knowledge-base.md）
## r1268C-3 复现三锁（全文见 references/knowledge-base.md）
## r1272B-2 · 生成式（全文见 references/knowledge-base.md）
## r1274C-1 · （全文已下沉 `references/knowledge-base.md` 同名小节，r1443A 正文预算下沉）
## r1276B-2（全文见 references/knowledge-base.md）
## r1278C-2（全文见 references/knowledge-base.md）
## r1288B-3（全文见 references/knowledge-base.md）
## r1290B-1（全文见 references/knowledge-base.md）
## r1304A-1（全文见 references/knowledge-base.md）
## r1304A-2（全文见 references/knowledge-base.md）
## r1304A-3（全文见 references/knowledge-base.md）
## r1304A-4（全文见 references/knowledge-base.md）
## 与既有条分工（全文见 references/knowledge-base.md）
## r1304B-1 · 技能契约（全文见 references/knowledge-base.md）
## r1304B-2（全文见 references/knowledge-base.md）
## r1306B-1 · 已下沉 `references/knowledge-base.md` 同名小节（2026-12-19 r1441 批，为新增小节腾位）
## r1310B-3 · 可安装性要单独证（全文已下沉 `references/knowledge-base.md` 同名小节）
## r1437B-2（全文见 references/knowledge-base.md）
## r1440B-2 · （全文已下沉 `references/knowledge-base.md` 同名小节，r1442A 正文预算下沉）
## r1441B-3 · 固定（全文见 references/knowledge-base.md）
## r1442A-3（全文见 references/knowledge-base.md）
## r1443A-1（全文见 references/knowledge-base.md）
## r1443C-3（全文见 references/knowledge-base.md）
## r1444B-2（全文见 references/knowledge-base.md）
## r1444C-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1447C 正文预算下沉）
## r1445B-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1447C 正文预算下沉）
## r1446C-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1452A 正文预算下沉）
## r1447C-3（全文见 references/knowledge-base.md）
## r1448B-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1451A 正文预算下沉）
## r1450A-2（全文见 references/knowledge-base.md）
## r1451A-2（全文见 references/knowledge-base.md）
## r1452A-3（全文见 references/knowledge-base.md）
## r1454C-2（全文见 references/knowledge-base.md）
## r1460B-3（全文见 references/knowledge-base.md）
## r1460C-3（全文见 references/knowledge-base.md）
## r1461A-3（全文见 references/knowledge-base.md）
## r1472A-3 · 验收按（全文见 references/knowledge-base.md）
## r1472C-2 · 验收规则化：把预期效果写成 675 条可执行规则 + 整文件完整性双层 · （全文已下沉 references/knowledge-base.md 同名小节，r1504A-1 正文预算下沉）
## r1473A-2 · 包级完整性要 fail-closed 六查，回执只证明"完整"不证明"为真"（全文见 `references/knowledge-base.md` 同名节，r1481A 下沉）
## r1474B-2 · 让（全文见 references/knowledge-base.md）
## r1478B-3 · 判"这个瑕疵要不要修"只有一个标准：它是否改变结论（全文见 `references/r1478B-3_缺陷是否改变结论的配对判别.md`，零丢失）；★"发现了一个缺陷"≠"结论错了"，也≠"该改"；另：加一轮复核会修好一些、弄坏另一些。来源 arXiv 2611.10329《SIRIS》；判重 `SIRIS`/`limitation invalidates`/`配对扰动判别` 全库 0；提升层 工作流／可复用 Skill。
## r1481A-3（全文见 references/knowledge-base.md）
## r1490B-3（全文见 references/knowledge-base.md）
## r1491A-2（全文见 references/knowledge-base.md）
## r1491B-1（全文见 references/knowledge-base.md）
## r1492A-1（全文见 references/knowledge-base.md）
## r1492C-2（全文见 references/knowledge-base.md）
## r1494B-3（全文见 references/knowledge-base.md）
## r1495C-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1533A 正文预算下沉）
## r1496A-2（全文见 references/knowledge-base.md）
## r1496B-2 · 交付要附"检查程序＋执行轨迹"：检查来自需求编译，不是事后自评；未满足的检查必须显式列出来（来源：Hugging Face `ibm-research/programmatic-inference` 2026-12-14，17,629 字符，2026-12-21 r1496B 实拉全文；逐串命中 `Program Generator` / `Executor` / `an answer you can inspect` / `4.7 points at 3B and 5.3 points at 8B` / `42.1 vs 41.0`；与 §r1493B-1 的边界：那条只讲"失败只重试受影响调用"，本条讲检查从哪来、交付长什么样） · （全文已下沉 references/knowledge-base.md 同名小节）
## r1497C-2 · 一个总分掩盖"回答了哪个问题"：证据画像拆四维，`not_evaluable` 与 `stale` 当一等状态（来源：同上 `zhaoxinghua09-cell/skillgate` README 的 `Evidence Profile v0` 段；逐串命中 `One score hides which question was answered` / `separates publisher · provenance · evaluation · repo posture` / `makes not_evaluable and stale first-class` / `binds each dimension to a version + digest + validity window` / `binds to a tree digest` / `keeps publisher/provenance/repo posture as not evaluable where they were not checked`） · （全文已下沉 references/knowledge-base.md 同名小节，r1554A 正文预算下沉）
## r1500B-2 · 局部改动的范围门：先记 intended scope，再让确定性门确认"没改到范围外"才发布（来源：同上 `hustcer/pptx-nova` `README.md`「Scoped edit safety」段，逐串命中 `records the intended scope before writing and publishes the candidate only after a deterministic gate confirms that` / `requested targets were covered without reliable out-of-scope changes` / `source, candidate, and validation evidence still belong together` / `Failures are blocked with a specific next action instead of being silently delivered`） · （全文已下沉 references/knowledge-base.md 同名小节，r1554A 正文预算下沉）
## r1504A-1 · 取证按"证据类型"取最小充分集，不按相似度取 top-k：只列支持性来源等于没做反对检索（来源：`HiveForensics-AI/knolo-core` `docs/kar/README.md`（3,553 B，2026-12-21 r1504A 直连 raw 实拉）+ 仓库 README；逐串命中 `retrieves a minimum evidence set under explicit evidence requirements rather than returning another ranked list of similar passages` / `Evidence remains typed as support, opposition, qualification, temporal/applicability, or authority according to the declared plan` / `A coverage report says which supplied requirements are met, which are gaps, and which plans did not decide` / `SATISFIED means the declared evidence requirements were met. It does not mean a claim is proven`；双键检索 `反对证据` 0 · `限定条件证据` 0） · （全文已下沉 references/knowledge-base.md 同名小节，r1554A 正文预算下沉）
## r1505B-3（全文见 references/knowledge-base.md）
## r1511A-1 · 见 `references/r1511A-1_全文.md` 与 KB 同名小节（r1511A 落地·正文预算下沉）
## r1533A-3（全文见 references/knowledge-base.md）
## r1554A-2（全文见 references/knowledge-base.md）
## r1559A-2（全文见 references/knowledge-base.md）
## r1570B-4 · 产物要自证完整性：降级账写进产物、预演与实跑共用取数、输出边界按调用者身份划（全文见 `references/knowledge-base.md` §r1570B-4，本行仅留路径）
## r1570C-2 · 对外发布默认丢弃：显式成功令牌 + 发布时二次鉴权 + 失败路径单向不回退（全文见 `references/knowledge-base.md` §r1570C-2，本行仅留路径）
## §r1574B-4（全文见 references/knowledge-base.md）
## §r1576A-4（全文见 references/knowledge-base.md）
## §r1577C-3（全文见 references/knowledge-base.md）
## r1578A-2 · 告警清零不等于对象已恢复：警告是「当时那条检查」的结论（全文见 `references/knowledge-base.md` §r1578A-2，本行仅留路由）
## r1580A-4 完成状态只能在（全文见 references/knowledge-base.md）
## r1581A-4 静态检查要按文（全文见 references/knowledge-base.md）
## r1582C-3 · “成功但空壳”是交付验收的独立一型：空文件、占位文案、缓存窗口重复请求（来源：docs.openclaw.ai/releases/2026.12.12.md（466,006 B / 41,565 词，2026-12-24 r1582C 一手实拉）；逐串命中 `Uploads to a Chrome session on another computer no longer look successful while delivering empty files` / `use the bundled MCP server or one that supports streaming localFilePaths` / `Allow space for temporary copies on the Gateway or browser node` / `Fixes web_fetch silently returning ‘Loading…’ on some JavaScript pages` / `Even a short, complete page can trigger an extra request per cache window` / `This retry skips requests with custom headers` / `using one folder per job in the temporary uploads directory` / `Nested folders under media/inbound remain unsupported`；全文见 `references/knowledge-base.md` §r1582C-3，本行仅留路由）
## r1583A-5 · 外部标识落盘前先做字符集映射：症状是“重试永远失败”，不是报错（来源：docs.openclaw.ai/releases/2026.12.14（Updates and Maintenance 段，session ID 非法字符条）；逐串命中 `colon or another character Windows cannot use`／`transcript export retries`；全文见 references/knowledge-base.md §r1583A-5，本行仅留路由）
## r1583C-3 · “我读过”不等于“我可以发”：检视过的图片不自动共享，只有显式附件或自己生成的才外发（来源：docs.openclaw.ai/releases/2026.12.15（Security · Private images 段，Codex inspected images 条）；逐串命中 `no longer shares images just because it inspected them`／`MEDIA:<path>`／`explicit attachment`；全文见 references/knowledge-base.md §r1583C-3，本行仅留路由）
## r1584C-2 · 附件重发的新鲜度判据是 size/mtime，不是路径；校验能力缺失时发旧副本并说明（来源：docs.openclaw.ai/releases/2026.12.19（Messaging 段，同轮重写文件再发要发新版条）；逐串命中 `Sends the updated attachment when an agent rewrites a local file and sends it again in the same turn`／`detect a change in size or modification time`／`can still send the earlier copy`；全文见 references/knowledge-base.md §r1584C-2，本行仅留路由）
## r1585B-5（全文见 references/knowledge-base.md）
## r1614A-1（全文见 references/knowledge-base.md）
## r1614B-1（全文见 references/knowledge-base.md）
## r1615B-1（全文见 references/knowledge-base.md）
## r1615B-2（全文见 references/knowledge-base.md）
