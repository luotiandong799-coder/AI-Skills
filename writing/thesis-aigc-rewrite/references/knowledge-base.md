# 知识库（Knowledge Base）

## r1521C-1 · 检测分数是"一项证据"，不是判决书——水印脆弱、检测器互相打脸、非英语不可靠（来源：deeplearning.ai/the-batch/issue-377 子页 188,672 B，2026-12-22 r1521C 实拉；逐串命中 `a detected watermark shows Claude was likely involved; however, it can't reliably distinguish text Claude wrote from scratch and original text Claude helped edit` / `replacing 25 percent of the words for synonyms reduced detection of passages with 400 tokens from about 92 percent to 17 percent` / `InVID-WeVerify... judged them very probably human-written, as did two others, while a fourth put the odds of AI at 100 percent` / `Turnitin... its AI-writing indicator shouldn't be the sole basis for action against a student` / `no independent study has confirmed Pangram's false-positive rate in French`）

- **★水印经不起正常编辑**：Anthropic 自述水印只能说明"很可能参与过"，**无法可靠区分"全文生成"与"参与编辑"**；OpenAI 自测：把 400 token 段落里 25% 的词换成同义词，检出率从约 92% 掉到 17%。→ 判据：任何"机器可检出"的声明都要问"编辑多少字之后失效"；水印是溯源线索，不是所有权证明。
- **★同一段文字，检测器可以互相打脸**：一篇被两家判 AI 的法语小说，AFP 用 InVID-WeVerify 判"很可能是人写"，另两家同意，第四家判 100% AI。→ 判据：单家分数不构成事实；要看是否有多家独立结论一致，以及检测器在该语种是否有独立验证过的假阳性率（Pangram 的法语假阳性率**无人独立验证**）。
- **★连厂商都说不能单独定案**：Turnitin 明确其 AI 指标"不应作为对学生采取行动的唯一依据"；非母语作者的假阳性率更高。→ 判据：把检测分数当"立案线索"，不是"判决"；处置前必须补过程证据。
- **★被质疑时，能救命的是过程留痕而不是分数辩论**：Commonwealth 基金会靠**工作草稿与带时间戳的文档**澄清了获奖者；另一所大学仅凭 100% 的分数处理学生，被法院判程序不当。→ 判据：写作过程留四样——分版本草稿（含时间戳）、检索与阅读记录、修改批注/导师意见、素材原件；被质疑时出示过程，不去争分数。
- **与 §检测在看什么分工**：那一节讲"检测看哪些特征"，本条讲**检测结果本身的证据力边界**。→ **提升层**：工作流（过程留痕与自证包）／可复用 Skill（被质疑时的证据清单）。触发词：水印 25% 同义替换、92% 到 17%、检测器分歧、Turnitin 非唯一依据、非英语假阳性、草稿时间戳自证。
