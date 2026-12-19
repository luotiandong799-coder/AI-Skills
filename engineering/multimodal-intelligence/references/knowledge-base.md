---

# 下沉批次（来自 SKILL.md r1283C-2，原文搬运零改写）

## r1283C-2 · 多向量检索的对抗面：页面上的字就能劫持排序，改打分修不好（来源：Hugging Face Blog `https://huggingface.co/blog/k21993/spike-hijacking`《How late-interaction retrieval scores a page, and why one well-placed patch can take over the whole query》，2026-12-13 r1283C 实拉 45,985 字符；逐串命中 `takes it from rank 630 to rank 1` / `the one-line footer wins rank 1 for 54% of them` / `never reached rank 1, in more than 10,000 tries` / `every query token keeps only its single best-matching patch` / `easy fixes don't work` / `top-k pooling` / `flagging suspicious patches` / `top 3 for 13 of 30 queries` / `0.59 to 0.14`）

- **★在页面上「写出问题里的话」就能把无关文档顶到第一**：ColPali v1.3 上，一张讲弹性蛋白的幻灯片对「皮肤再生」类问题原本排 630/1016；把它「query 自己的词」写成一行页脚（占页面 1.9% 的浅灰字也算），直接 `rank 630 to rank 1`；89 个合规查询里 `the one-line footer wins rank 1 for 54% of them`。对照组同样面积填别的查询词，`never reached rank 1, in more than 10,000 tries`。→ 判据：多向量/晚交互索引里，文档的可检索性不止来自内容，还来自**页面上任何可见文字**；入库前必须把「与水印/页眉页脚/表格外的自由文本」当可疑区域处理。
- **★MaxSim 的机制性漏洞：一个补丁可以同时当很多 token 的最佳匹配**：打分规则是 `every query token keeps only its single best-matching patch, and the scores are summed`，它既不禁止同一 patch 被多个 token 选中，也只奖励最佳匹配；攻击者用若干 query token 向量的平均造一个「spike」补丁，对每个 token 只是中等相似，却足以成为它们的最佳匹配，于是少量 spike 就能盖过相关页。实测在 50 个无关页植入 spike，把 ColQwen2.5 的 Hit@1 从 `0.59 to 0.14`，六个多向量检查点全部中招。→ 判据：评估检索质量时必须加一组「植入页」负样本；Hit@1 掉一半以上说明索引可被廉价污染。
- **★换打分方式救不了，因为攻击走的是「渲染文本」这条路**：`easy fixes don't work`——`top-k pooling`、等精度的 softmax pooling、限制单 patch 可赢 token 数、`flagging suspicious patches`，都没挡住「把字印在页面上」这版攻击；单向量检索器对「四分一页面的大字块」只有 17–26% 上当，多向量反而 43–100%（讲义）/46–100%（经济报告）。→ 判据：修不了就打分层防御：入库侧做页面文字异常检测（大片与查询词重合的自由文本）、查询侧对高分段做来源抽查，而不是继续调相似度公式。
- **★重排器能挡大半，但挡不住「进候选池」**：7B 重排器能止住多数 rank-1 夺取，可植入页仍 `top 3 for 13 of 30 queries`。→ 判据：重排是必需的第二道闸，不是终点；引用给用户时必须回显**命中片段原文**让人肉眼看一眼，别只报「来自某文档」。
- **与既有条分工**：`wb-context-compressor` KB 已有 ColPali/MaxSim 机制四段（机制/适用/选型），本条只补**对抗面与防御**，重叠约 25%。全库 `adversarial retrieval` / `page 注入` / `rank 630` 均 0。
- **提升层**：工作流（检索索引的入库前检查与引用回显）／可复用 Skill（植入页负样本集 + 页面文字异常检测 + 命中片段回显）。触发词：spike hijacking、MaxSim patch、rank 630、planted page、rendered-text attack、top-k pooling、flag suspicious patches、Hit@1 drop。

## r1468A-3 · 不可重开的视觉项要存截图而非文字转述：caption 更贵仍低约 20 点（来源：arXiv 2612.16433《Screenshot or Text Memory for GUI Agents?》，2026-12-20 实拉 abs 摘要）

- **★"看过的东西"要用截图留证，文字描述会输约 20 分**：审计 **5,152** 个任务 / **14** 个公开 GUI 基准发现，几乎没有一个测"不可重开的视觉项"——大多数题里的视觉元素都能重新打开，所以榜分根本测不出截图与文字谁更强。
- **在真正不可恢复的项上差距很大**：在配对构造的"画出来/拍下来、无法重开"的视觉项上，**截图显著优于 OCR 与前沿 caption**；12 个外观相近商品的屏幕上，专门为区分而写的 caption **更贵仍低约 20 点**，换前沿或开源读图模型都救不回来。
- **判据**：需要事后复用的界面/图片，存**截图 + 可定位坐标（或屏幕区域）**；只写"我看到某按钮是灰色"这类文字记录，在无法重开时等于失效。
- **边界**：能一键重开的页面截图是浪费；只有"不可重开 + 当时没有可检索文字"时截图才值钱。
- **提升层**：工具（视觉取证）/ 工作流（截图优先于转述）。触发词：像素记忆、不可重开、截图 vs OCR、caption 差 20 点、视觉取证。
