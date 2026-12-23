# r1596C · TOON 紧凑编码（KI · 2026-12-23 真实来源实拉）

- 载体：`research/local-semantic-search/SKILL.md` v1.15.0
- 模块：KI｜判重五重锁：SKILL.md / module-memory / KB / co-learn / 文件名 0 专节；四态=增（加厚现有，0 新建）；豆包自留地 0 落地；GH 自用仓 `luotiandong799-coder/AI-Skills` 0 同主题专节。
- 核心判据：面向表格/同构对象数组的紧凑文本格式，用一次表头＋行值减少重复键名的 token 开销

## 三独点
1. TOON（Token-Oriented Object Notation）针对 LLM 上下文把同构对象数组写成「键名列＋数据行」，避免每行重复 JSON 键名；官方与 jsontotoon 报告在特定基准上可显著低于 JSON 的 token 数
2. 适用边界是同构、扁平、字段多、行数多的数据；嵌套深、字段稀疏或异构数组时压缩收益塌缩，甚至不如 JSON 可读与稳健
3. 验收不能只看 token 节省率：必须同题对照模型解析准确率与下游任务结果，并保留 JSON 作回退；格式节省的 token 若换来结构误读即为负收益

## 一手证据与 URL（2026-12-23）
- https://toonformat.dev/
- https://jsontotoon.com/blog/how-toon-reduces-your-llm-token-costs-by-60
- https://jsontotoon.com/blog/json-vs-toon-for-llms

## 模块记忆落点
- TOON 以单次表头＋行值表达同构对象数组，削减重复键名带来的 token 开销
- 收益依赖同构、扁平、字段多且行数多的结构；深嵌套、稀疏或异构数组下压缩优势消失
- 采用前须同题对照解析准确率与下游结果，并保留 JSON 回退，禁止只看 token 节省率
