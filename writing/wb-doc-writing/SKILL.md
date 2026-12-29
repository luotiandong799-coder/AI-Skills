---
name: wb-doc-writing
description: 写作与评审技术设计文档、RFC、提案、迁移方案与 ADR 决策记录（缺口标记、Why&What 框、去名测试与冷读）；RFC 体裁按 RFC 7322 要素顺序与 BCP 14 全大写关键词做五步门禁（附可执行复核脚本）。适用：写/审技术方案或记录不可逆决策。不适用：agent 友好切片文档规则（转 doc-for-agents）或开发前编码规约（转 wb-spec-driven）。
version: 1.64.5
agent_created: true
module: KI
modules: KI,TI
---

# wb-doc-writing（技术文档写作与评审）

来源：GitHub `riekelt/technical-writer`（同作者另有 `principal-engineer` / `multi-agent-review`，均已在前轮落地）——其 9 个技能里取 4 个方法论点：`technical-writing` 核心纪律 / `reviewing-technical-prose` / `writing-design-docs` / `recording-decisions`。整包不装，只取独有点（2026-09-15 实拉）。

**为什么单独立技能**：全库有"做事前的规约"（`wb-spec-driven`）、"教人"（`wb-teaching`）、"验生成物"（`wb-artifact-verification`），**没有"写给人看的文档 / 评审别人的文档"**——而写报告、写方案、审材料是高频真实需求。

## 一、编辑即诊断（第一原理）
**编辑就是诊断。每一次编辑都要点名它修的那个具体缺陷；能修好它的最小编辑胜出。**

- **没有具名缺陷就改写自然或已批准的语言，这本身就是缺陷。** 看着"还能更好"不是缺陷；说不出改的是哪条问题，就不要改。
- 一次编辑只修一个具名缺陷，不顺手重排、不顺手改风格。
- **只改正文**：代码块、前言区（frontmatter）、表格数据、链接目标原样保留。
- **改写必须保持内容完全一致**——只许改表达，不许改事实。

### 控制三问（改写他人文本后必答）
1. **哪一句还像语言模型写的？**（语感自查）
2. **这次改写增加或丢掉了哪个事实、数字、日期、名称、来源、主张？**
3. **改写是否用新的修辞形式把刚删掉的模式又建了一遍？**

然后**把改写后的段落当源文本再扫一遍**（视角切换，防自证）。
> **增和删都算错，即使读起来更好。** 需要补事实才能把句子写完 → 去问作者，或换一句更简单的话。
> 同一句改两次还是僵硬 → 围绕该段主旨重写整段，不要继续磨单句。

### 逐字对照与评审语言
- **作者可达时，diff 就是提案**：先给改写稿再覆盖原文。不可达（仓库无人值守）时，commit 就是提案，评审做同样的事。
- **改写保持原文档语言**：荷兰语文档回荷兰文；英文特有的词表检查换成该语言自己的清单。

## 二、缺口标记法：删除 + 留洞，优于编造

三类标记，用途不同，都**不能**用编造或静默省略替代：

| 标记 | 用在哪 | 语义 |
|---|---|---|
| `**[source wanted: <该主张>]**` | 数字 / 事实**没有来源** | 事实保留，来源待补——**绝不编造引用，也绝不静默丢失这个事实** |
| `**[input wanted: <该句应作出的主张>]**` | 源文本**没有可恢复的主张**（铺垫句、释义句、意义句） | 正确改法是**删除该句 + 留下标记缺口**，不是硬凑一句 |
| `**[DRAFT - input wanted]**` | 段落**未完成** | 显式声明未完成，而不是省略不写 |

- **一篇满是标记缺口的改写，"无主张源文本"场景下是预期结果，不是失败。**
- 未被标记的缺口才是缺陷；标记过的缺口是刻意的。

## 三、不受理清单：误报防护（评审纪律的另一半）

**"禁用构造清单"本身不证明任何东西**——这些模式在好的人类写作里同样出现。**只有当同一段落中多个迹象同时出现时，才标记。**

以下**不报**（除非同段落多处并发）：
- 抛光过的语法与一致的格式
- **一次**重复的句子开头（只在重复毫无增益时才修）
- **一个**用于强调的短句（只有成排的碎片才是问题）
- 一般性的正式词汇（清单点名的是**特定词**，不是所有正式词都该简化）
- **事实性对比**："流水线设标签，开发者不设"是陈述，不是对偶修辞
- **读者会真正权衡的严肃替代方案**——它属于文档
- **起限定作用的修饰**：范围、假设、安全与法律说明要留，只有**堆叠**才砍
- 迁移文档 / 发版说明里**对上一版情况的引用**——在那里"变化"本身就是主题
- **引号内的词**：引用、标题、讨论该词的例句里，一律不改
- **解释性的隐喻**：只砍它周围的装饰
- 刻意的笨拙：清晰的碎片句或不对称句，不因为"能被抛光"就成为缺陷

## 四、评审报告格式（全文见 references/knowledge-base.md）
## 五、设计文档（提案类）（全文见 references/knowledge-base.md）
## 六、记录决策：ADR 与决策日志（全文见 references/knowledge-base.md）
## 六·A · RFC 体裁：要素顺序 + BCP 14 关键词门禁（可执行）
**先判体裁**：只是"写个方案给人看"→第五节设计文档；**要让外部实现者遵守约束（互操作、协议字段、注册表）→才走 RFC 体裁**。判据是"要素顺序 + Requirements Language 段"，不是"带编号的方案"。

五步判据（任一条不过就原地改，不许继续往下写）：
1. **要素顺序按 RFC 7322 §4 骨架核对**：Abstract → Status of This Memo → Copyright Notice → Table of Contents →（body：Introduction → Requirements Language → 主干 → IANA → Internationalization → Security → References）→ Appendix → Acknowledgements → Contributors → Author's Address。口径：**body 之外顺序必需、body 之内强荐**——正文内乱序可辩护、正文外乱序算缺陷；TOC 在 Copyright Notice 后、Introduction 前。
2. **Requirements Language 段要真引到 BCP 14**：用了全大写 MUST/SHOULD/MAY 就必须有该段（Introduction 同级或之后），段内同时引 RFC 2119 与 RFC 8174，并把 RFC 2119 列为 normative 参考；"按 RFC 2119 惯例"不算引到。
3. **约束只认全大写**（RFC 8174）：小写 must/should/may 只取普通英文义；正文表达"必须/严禁"却写小写 = 缺陷，改全大写或改陈述句；SHOULD 不得强推与互操作无关的方法。
4. **References 必须二分**：两类并存就拆 Normative / Informative 两个子节，只有一类时直接用那个名字；标签写 `[RFC2119]` 不写 `[RFC 2119]`，有 STD/BCP/FYI 子系列的连子系列号一起写。
5. **待分配值与缺口显式化**：`TBD1/TBD2` 只用于 IANA 待分配值并在 IANA Considerations 段集中交代；`[source wanted` / `[input wanted` 交付前清零或显式标 `[DRAFT - input wanted]`。
6. **可执行复核**：跑 `scripts/rfc_draft_check.py`（draft.md；退出码 0/1/2=无违例/有违例/无法解析），输出 MISSING_FRONT/ORDER/BCP14_NO_REQUIREMENTS_SECTION/BCP14_UNCITED/LOWER_MIXED_CASE/REFERENCES_NOT_SPLIT/TAG_SPACE/TBD_UNREGISTERED/UNFILLED_PLACEHOLDER 9 类码；`--self-test` 10 组样本含乱序、单节 References、`[RFC 2119]` 带空格、TBD 无 IANA、小写混用五类反例。
**来源**：RFC 7322 §4/§4.7/§4.8.2 与 RFC 8174（2026-12-29 实拉；`Outside the body of the memo, the order above is required` / `"[RFC2119]" rather than "[RFC 2119]"`）。

## 七、交付前清单（压缩版）（全文见 references/knowledge-base.md）
## 八、AI 改既有文档要“只动点名处、改已保存版、先看差异再保存”（全文见 references/knowledge-base.md）
## 与相邻技能的分工（防抢触发）（全文见 references/knowledge-base.md）
## 反模式（全文见 references/knowledge-base.md）
## r1219B-1 · （全文已下沉至 references/knowledge-base.md 同名小节，r1472 预算下沉）

## r1295C-1 · （全文已下沉至 references/knowledge-base.md 同名小节，r1472 预算下沉）

## r1300B · 论证接地 / 长文协作节奏 / 格式五问 / explore-exploit 分离（4 点，正文在 references/knowledge-base.md）

## r1361A-1 · 目录域不自算页码：生成端只能“标脏”，让 Word 打开时算（正文见 `references/knowledge-base.md` §r1361A-1；来源：Microsoft Learn《Generating Table of Contents and Applying a Custom Style》档案帖 3,830B 与《Open XML SDK v2 FAQ Part 1》§8/§9，2026-12-15 r1361A 实拉；逐串命中 `Creating a table of contents requires some kind of layout engine in order to determine page numbers` / `the Open XML SDK does not perform layout functionality` / `Set the dirty attribute to have a value of true within the fldChar element` / `Set the upateFileds element in Settings.xml to be true` / `let Word update the TOC on open` / `{ TOC \o "1-3" \h }`；全库 `updateFields` 0 / `目录域` 0）

## r1361A-2 · 编号是三层引用：抽象定义 → 实例 → 覆盖，计数“自上次重启以来”（正文见 `references/knowledge-base.md` §r1361A-2；来源：Microsoft Learn《在 Open XML WordprocessingML 中使用编号列表》33,533B 与 Technet Wiki《Office Word Basic operations: Open XML SDK 2.5》28,196B，2026-12-15 r1361A 实拉；逐串命中 `w:startOverride` / `w:lvlOverride` / `w:num w:numId="2"` / `w:abstractNumId` / `AbstractNum comes first and then NumberingInstance` / `The order seems to matter or it will not pass the ... validation test` / `calculated ... since the last restart` / `w:numPr`；全库 `startOverride` 0 / `abstractNumId` 0）

## r1361A-3 · 段落属性修订存的是“改前状态”；行插入不管单元格；移动靠 range id 配对（正文见 `references/knowledge-base.md` §r1361A-3；来源：Microsoft Learn《How to: Accept all revisions in a word processing document》4,693B（引 ISO/IEC 29500），2026-12-15 r1361A 实拉；逐串命中 `The child element of this element contains the complete set of paragraph properties which were applied to this paragraph before this revision` / `when these properties became a "former" set` / `This setting shall not imply any revision state about the table cells in this row or their contents` / `must be revision marked independently` / `w:moveFromRangeStart w:id="0" w:name="aMove"` / `pertains solely to the paragraph's existence as a distinct entity`；全库 `pPrChange` 0 / `moveFromRangeStart` 0）

## r1362A-1 · 页眉“跟着章标题走”是域不是文字：STYLEREF 按样式取当前页文本（全文见 references/knowledge-base.md）
## r1362A-2 · 页眉页脚是“三类型引用 + 继承”，不是三个独立开关（全文见 references/knowledge-base.md）
## r1362A-3 · 内容控件 sdt 是带身份与显示策略的容器，不是一段带框文字（全文见 references/knowledge-base.md）
## r1363A-1 · 脚注是「三处锚」：正文引用 run + footnotes 部件条目 +（全文见 references/knowledge-base.md）
## r1363A-2 · 分隔线是“特殊脚注”，在 footnotes 部件里是条目不是边框（全文见 references/knowledge-base.md）
## r1363A-3 · 脚注编号两级与重启三值（正文见 `references/knowledge-base.md` §r1363A-3；来源：ECMA-376 §17.11.19 与 Microsoft Learn《NumberingRestart》，2026-12-16 r1363A 实拉）

## r1364A-1 · 表格的“列”由 `tblGrid` 定义，合并只是格子的外观（全文见 references/knowledge-base.md）
## r1364A-2 · 横向与纵向合并写法不对称：横向省格子，纵向每行都要占位（全文见 references/knowledge-base.md）
## r1364A-3 · 重复标题行必须从第一行连续标记，否则整条属性被忽略；样式条件格式受（全文见 references/knowledge-base.md）
## r1365A-1 · 分页三开关的默认值不对称：孤行控制默认开，与下段同页 / 段内不断默认关（全文见 references/knowledge-base.md）
## r1365A-2 · 中西文与数字之间的“空隙”是自动间距，不是空格（`autoSpaceDE）（全文见 references/knowledge-base.md）
## r1365A-3 · 缩进是“逐属性继承”，中文首行两字符要用字符单位的（全文见 references/knowledge-base.md）
## r1366A-1 · 制表位是“逐层累加”，且悬挂缩进会隐式生成一个制表位（全文见 references/knowledge-base.md）
## r1366A-2 · 段落底纹是“底色 + 图案 + 图案色”三层叠出来的（全文见 references/knowledge-base.md）
## r1366A-3 · run 文字边框“同属性自动连成一个框”，不是逐 run 画框（全文见 references/knowledge-base.md）
## r1367A-1 · 奇偶页页眉的开关在 settings，且“默认值”原文自相矛盾（增量）（全文见 references/knowledge-base.md）
## r1367A-2 · 默认制表位间隔来自 settings，超出所有自定义制表位后按它的倍数生成（全文见 references/knowledge-base.md）
## r1367A-3 · 域是“三字符 + 可选分隔符”的结构，未闭合的域整段作废、结果退化成字面文本（正文见 `references/knowledge-base.md` §r1367A-3；来源：Microsoft Learn《fldChar 元素》，2026-12-16 r1367A 实拉；逐串命中 `a start character, which specifies the beginning of a complex field within the document content; and an end character` / `separated by the optional separator character, which defines the end of the field codes and the beginning of the field contents` / `The omission of this character shall be used to specify that the contents of the field are entirely field codes (i.e. the field has no result)` / `if a complex field is not closed before the end of a document story, then no field shall be generated and each individual run shall be processed as if the field characters did not exist` / `the contents of all field code run content shall not be displayed, and the field results shall be displayed as literal text` / `If a complex field character is located in an inappropriate location, then its presence shall be ignored`；全库 `fldChar` 3 处均为 r1361A-1 的 TOC 语境，无结构级规则）

## r1368A-1 · 节属性住在两个地方：末节在 body 末尾（全文见 references/knowledge-base.md）
## r1368A-2 · 五种分节符类型与 `continuous` 的页级属性继承（正文见 `references/knowledge-base.md` §r1368A-2）

## r1368A-3 · `multiLevelType` 只是给界面看的提示，不限制列表行为（全文见 references/knowledge-base.md）
## r1369A-1 · 分栏是“两套写法”，`cols/@equalWidth（全文见 references/knowledge-base.md）
## r1369A-2 · `mirrorMargins`：对开页左右边距对调（正文见 `references/knowledge-base.md` §r1369A-2）

## r1369A-3 · 表格行级两件事：`cantSplit` 只保证“整行从新页开始”（全文见 references/knowledge-base.md）
## r1370A-1 · 页面尺寸 `pgSz`：A4 在规范里是 11907×16839（全文见 references/knowledge-base.md）
## r1370A-2 · 页边距六个值：`header`/`footer` 是“页眉到纸边”的距离（全文见 references/knowledge-base.md）
## r1370A-3 · 行首标点两个开关默认相反：`kinsoku` 默认开（全文见 references/knowledge-base.md）
## r1370A-4 · 网格是节级的，但“吃不吃网格”是段落级的：`snapToGrid（全文见 references/knowledge-base.md）
## r1371A · Word 页码编号/行号/页边框三件套（3 点，正文见 `references/knowledge-base.md` §r1371A；来源：Microsoft Learn《pgNumType》《lnNumType》《pgBorders》三页，2026-12-16 r1371A 实拉）
## r1371C · Word 导入外部内容块 `w:altChunk`（1 点，正文见 `references/knowledge-base.md` §r1371C-3；来源：Microsoft Learn《altChunk》页，2026-12-16 r1371C 实拉）
## r1372A · 断字与全角压缩三件套（3 点，正文见 `references/knowledge-base.md` §r1372A；来源：Microsoft Learn《autoHyphenation》《hyphenationZone》《CharacterSpacingControl》三页，2026-12-16 r1372A 实拉）

## r1373B-1 · `consecutiveHyphenLimit` 的 `val=0（全文见 references/knowledge-base.md）
## r1373B-2 · `bordersDoNotSurroundFooter` 会被 `pgBorders/@offsetFrom` 静默作废（2 点，正文见 `references/knowledge-base.md` §r1373B-2）

## r1373B-3 · `bookFoldPrintingSheets` 是“每个书帖页数”，且规范示例里混进了全角引号（2 点，正文见 `references/knowledge-base.md` §r1373B-3）

## r1374B-1 · `doNotExpandShiftReturn`：两端对齐段落里“软换行结尾的行”默认也会被撑开，这个兼容开关才让它不撑（正文见 `references/knowledge-base.md` §r1374B-1；来源：Microsoft Learn《Don't Justify Lines Ending in Soft Line Break》wordprocessing.doNotExpandShiftReturn 134,285B，2026-12-16 r1374B 实拉；全库 `doNotExpandShiftReturn` 0、`soft line break` 0）

## r1374B-2 · `autoSpaceLikeWord95`：全角字母数字被当成汉字加间距，全角假名反被当成非汉字（正文见 `references/knowledge-base.md` §r1374B-2；来源：Microsoft Learn《Incorrectly Adjust Text Spacing for Specific Unicode Ranges》wordprocessing.autoSpaceLikeWord95 135,966B，2026-12-16 r1374B 实拉；全库 `autoSpaceLikeWord95` 0，`autoSpaceDE` 4 均为开关本体语境）

## r1374B-3 · `balanceSingleByteDoubleByteWidth`：固定宽字体下把半角空格与全角空格调成 1:2，中英混排才会对齐（正文见 `references/knowledge-base.md` §r1374B-3；来源：Microsoft Learn《Balance Single Byte and Double Byte Characters》wordprocessing.balanceSingleByteDoubleByteWidth 135,355B，2026-12-16 r1374B 实拉；全库 `balanceSingleByteDoubleByteWidth` 0）

## r1375B-1 · `docDefaults` 是样式层级最底一层：默认字体与默认段落属性在这里，不在 `Normal` 样式里（正文见 `references/knowledge-base.md` §r1375B-1；来源：Microsoft Learn《Document Default Paragraph and Run Properties（w:docDefaults）》wordprocessing.docdefaults 139,555B，2026-12-16 r1375B 实拉；全库 `docDefaults` 0）

## r1375B-2 · `latentStyles` 只存行为属性不存格式属性：六个 `def*` 默认位 ＋ `lsdException` 逐条例外（正文见 `references/knowledge-base.md` §r1375B-2；来源：Microsoft Learn《Latent Style Information（w:latentStyles）》wordprocessing.latentstyles 141,358B，2026-12-16 r1375B 实拉；全库技能文件 `latentStyles` 0）

## r1375B-3 · 禁则表两层可替换：`strictFirstAndLastChars` 加严日文表、`noLineBreaksBefore/After` 按语言整表覆盖（正文见 `references/knowledge-base.md` §r1375B-3；来源：Microsoft Learn《kinsoku》wordprocessing.kinsoku 139,813B，2026-12-16 r1375B 实拉；全库 `noLineBreaksAfter` 0、`strictFirstAndLastChars` 0）

## r1376B-1 · `w:tblLayout` 只选两种排布算法，属性名是 `type` 不是 `val`，省略即 `auto`（正文见 `references/knowledge-base.md` §r1376B-1；来源：Microsoft Learn《TableLayout 类（w:tblLayout）》wordprocessing.tablelayout 200/12,778 字，2026-12-16 r1376B 实拉；逐串命中 `it can either be displayed using a fixed width or autofit layout algorithm` / `If this element is omitted, then the value of this element shall be assumed to be` / `<w:tblLayout w:type="fixed"/>` / `Table Layout Exception` / `CT_TblLayoutType`；全库 `tblLayout` 2（均为附录/留痕，技能正文 0））

## r1376B-2 · `w:tblHeader` 让表头跨页重复，但必须与首行“连续”才生效（正文见 `references/knowledge-base.md` §r1376B-2；来源：Microsoft Learn《TableHeader 类（w:tblHeader）》wordprocessing.tableheader 200/12,280 字，2026-12-16 r1376B 实拉；逐串命中 `shall be repeated at the top of each new page on which part of this table is displayed` / `generate multi-row table headers` / `then this property shall be ignored` / `Parent Elements trPr` / `common boolean property definition in §17.17.4`；全库 `tblHeader` 2（均为附录/留痕，技能正文 0））

## r1376B-3 · `w:style` 分三段定义、支持六种样式类型，`styleId` 才是正文引用的键（正文见 `references/knowledge-base.md` §r1376B-3；来源：Microsoft Learn《Style 类（w:style）》wordprocessing.style 200/17,778 字，2026-12-16 r1376B 实拉；逐串命中 `can be divided into three segments` / `WordprocessingML supports six types of style definitions` / `a style ID (used by the document content to refer to the style)` / `<w:style w:type="table" w:default="1" w:styleId="TableNormal">` / `CT_Styles`；全库 `w:style` 1、`styleId` 3（均非本节语义））
## r1377B-1 · `w:hideMark` 让“单元格结束标记”不参与行高——纯底色／边框行压不薄就靠它（正文见 `references/knowledge-base.md` §r1377B-1；来源：Microsoft Learn《HideMark 类（w:hideMark）》wordprocessing.hideMark 200/17,155 字，2026-12-16 r1377B 实拉；逐串命中 `whether the end of cell glyph shall influence the height of the given table row` / `only printing characters in this cell shall be used to determine the row height` / `cannot ever be reduced below the size of the end of cell marker glyph` / `allowing it to collapse to the height of its contents`；全库 `hideMark` 0）

## r1377B-2 · 竖排文字有三个作用域：段落是 `w:textFlow`，单元格与节是 `w:textDirection`，值和名字都不能照抄（正文见 `references/knowledge-base.md` §r1377B-2；来源：Microsoft Learn《TextDirection 类》wordprocessing.textDirection 200/18,040 字，2026-12-16 r1377B 实拉；逐串命中 `<w:textFlow w:val="btLr" />` / `<w:textDirection w:val="tbRl" />` / `the text flow should go top to bottom, then right to left` / `the table cell shall inherit the text flow settings from the parent section` / `CT_TextDirection`；全库 `textDirection` 0、`textFlow` 0）

## r1377B-3 · `w:hMerge` 是旧式水平合并：省略即关闭前组，规范要求读到就转成 `gridSpan`（正文见 `references/knowledge-base.md` §r1377B-3；来源：Microsoft Learn《HorizontalMerge 类（hMerge）》wordprocessing.horizontalMerge 200/16,651 字，2026-12-16 r1377B 实拉；逐串命中 `maintained for compatibility with legacy word processing documents which defined tables in this manner` / `this form or horizontal merges should not be produced` / `should be translated to the appropriate gridSpan` / `<w:hmerge w:val="restart"/>` / `CT_HMerge`；全库 `hMerge` 0、`hmerge` 0）

## r1449B-2 · （全文已下沉至 references/knowledge-base.md 同名小节，r1473 预算下沉）
## r1469C-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1551C 正文预算下沉）

## r1472B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1551C 正文预算下沉）

## r1473B-1 · （全文已下沉至 references/knowledge-base.md 同名小节，r1473 预算下沉）
## r1473C-3 · 长文质量来自"能定位失败"，不是来自一次性写成：把写作过程记成图并自动归因（来源：arXiv 2612.10703 MetaWriter，2026-12-07） · （全文已下沉 references/knowledge-base.md 同名小节）
## r1481A-2 · 文档任务别让模型"看上下文猜格式"：同一批文档，写全属性 62.9% 通过，让它自己推断只剩 40.7%（来源：arXiv 2611.15189《WordInferBench》，280 个基础实例 × 3 种指令条件，13 类对象 81 个属性，6 个编码 agent；2026-12-20 r1481A 实拉 abs；双键判重 `2611.15189` 0 · `WordInferBench` 0） · （全文已下沉 references/knowledge-base.md 同名小节）
## r1500B-3 · 改写/本地化的完成判据不是"文字替换成功"：非正文文本要一起覆盖（全文见 references/knowledge-base.md）
## r1551C-1 · 交付前先跑"无上下文读者测试"：预测读者问题、换一个空白实例只给正文来答（全文见 references/knowledge-base.md）
## r1551C-2 · 长文别一次成稿：先搭全节占位骨架，再逐节"编号选项→按号取舍→最小改动"迭（全文见 references/knowledge-base.md）
