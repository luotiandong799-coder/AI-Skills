# r1571A · BPE 字节对编码（CI · 2026-12-23 真实来源实拉）

- 载体：`defaults/ci-context/SKILL.md` v2.32.0
- 模块：CI｜判重五重锁：SKILL.md / module-memory / KB / co-learn / 文件名 0 专节；四态=增（加厚现有，0 新建）；豆包自留地 0 落地；GH 自用仓 `luotiandong799-coder/AI-Skills` 0 同主题专节。
- 核心判据：从字符表出发反复合并最高频相邻对，把罕见词拆成可复用子词

## 三独点
1. BPE 训练：预分词统计词频→建基础字符表→迭代合并出现频次最高的相邻符号对，直到达到目标词表大小；推理按学到的合并规则顺序应用
2. 字节级 BPE（GPT-2）：以 256 个字节为基础表，保证任何 Unicode 文本都能编码、消除 <unk>，词表 = 256 + 合并次数 + 特殊 token
3. 与 WordPiece 的差别：BPE 合并「频次最高」对，WordPiece 合并「共现相对随机期望信息量最高」对；中文与低资源语言子词切分粒度会显著改变 token 成本

## 一手证据与 URL（2026-12-23）
- https://huggingface.co/docs/transformers/v5.24.0/zh/tokenizer_summary
- https://huggingface.co/docs/course/zh-CN/chapter6/5
- https://huggingface.co/docs/transformers/v5.5.2/zh/tokenizer_summary

## 模块记忆落点
- BPE 从字符表迭代合并最高频相邻对至目标词表，常见词保留整词、罕见词拆为可复用子词，缓解 OOV
- 字节级 BPE 用 256 字节作基础表使任意文本可编码、无需 <unk>；GPT-2 词表 = 256 + 50,000 合并 + 特殊 token
- BPE 按频次合并，WordPiece 按信息量/似然增益合并；token 预算评估须落到具体分词器而非字符数
