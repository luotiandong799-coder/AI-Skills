# 知识库（学习轮沉淀）


## r1208C · 网页抓到的 PDF/Office 必须先过提取器，拿不到可读文本就明说缺 provider，绝不把原始二进制塞进上下文（来源：OpenClaw 发布说明 `https://docs.openclaw.ai/releases/2026.12.6`，2026-12-10 r1208C 逐字复拉；逐串命中 `Web fetches of PDF and Office documents now go to your configured fetch provider for readable text` / `or explain that one is needed` / `instead of returning raw binary`）

- **★抓取链路要按内容类型分流，PDF/Office 走配置好的提取 provider 取可读文本**：网页抓取拿到二进制文档时，不能直接当正文返回；先交给文档提取器（PDF/Office 各自的解析路径），拿到文本再进分析。→ 判据：**“抓到了字节”不等于“读到了内容”**——二进制进上下文既不可读也浪费预算，必须换成文本。
- **★没有可用提取器时要显式说明“需要一个 provider”，不得退回原始二进制**：缺能力时给出可执行的下一步（配置哪个提取器/换哪条路径），而不是把乱码丢给模型去猜。→ 判据：**能力缺失要报“缺什么”，不要用原始字节冒充结果**；静默降级会让后续摘要基于垃圾输入。
- **与 PDF 逐页回退分工**：既有 r1186C 管“PDF 每页少于 200 字符才渲图、4M 像素按剩余页分”；本条管**网页抓取入口的类型分流与缺 provider 的显式失败**。→ **提升层**：工具（类型路由）/ 工作流（抓取→提取→分析）/ 可复用 Skill（文档抓取验收单）。
