# 学习轮 r751A · 出站 Markdown 的 IR 契约七条

- 日期：2026-11-10（本批 r751 第 1 轮）
- 来源：`concepts/markdown-formatting` 261,230B / `311c20ac4594`（本轮实拉）
- 落地：`engineering/wb-execute-discipline/SKILL.md` 3.348.0 → 3.349.0（1 节 7 点）

## 一、10 站实拉（第 1 轮，逐站）

| 站点 | 字节 | sha256[:12] |
|---|---|---|
| dify | 242,770 | 1568b73c4673 |
| n8n | 491,119 | dffe8aa6270d |
| langflow | 34,883 | 1916762f6efd |
| activepieces | 237,049 | 994b3b4210ae |
| pipedream | 219,378 | bd4644517ada |
| agentskills | 256,176 | e7ff6fc0b756 |
| skills.sh | 924,682 | 0dc1910c5e4b |
| openclaw | 302,256 | 0cae27c4f21f |
| modelscope | 4,683 | c06c7c6e08aa（JS 壳） |
| waytoagi | 231,398 | bc0a0a3c6459 |

## 二、判重（双键）

- 队列（lane-aware / 有界抢先 / 一致前缀）已由 r734B、r748C 两节覆盖；bootstrap 注入已由 cc r74xB 覆盖；`session.mainKey` 已在 r748B。
- `markdownToIR` 0 / `渲染尺寸` 0 / `UTF-16` 0（ed）→ IR 三段管线为增量。

## 三、落地 7 点

1. **共享 IR：纯文本 + 样式/链接 span，一次解析喂所有渠道**。提升层：工具。
2. **分块在 IR 上做，span 随文本切片，不断格式**。提升层：工具。
3. **限长按"渠道转义 + 链接重写后"的渲染尺寸计量**。提升层：工作流。
4. **偏移用 UTF-16 code unit，Signal 样式区间可直接对齐**。提升层：工具。
5. **表格只在渠道 opt-in table mode 时解析**。提升层：可复用 Skill。
6. **内联 HTML 保留原始字节；HTML block 关闭使容器内 Markdown 仍生效**。提升层：模型。
7. **行内代码 CommonMark padding 保边缘空格；文件名转义 CR/LF 防块边界**。提升层：可复用 Skill。

## 四、复核

- 3.349.0；1,620,428B / 5,208 行 / LF（crlf=0），新增 10 行；r750A 及历史各节零改动。
