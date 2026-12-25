# r1608-C 学习留痕（2026-12-25 · Chat Web App 交互契约 / Workflow Web App 结果库 / App Features 前置与上限）

## 一、信源实拉

14 站全量逐站重新实拉（C 轮独立抓取，未复用 A/B 轮内容）：14/14 成功。文件 `%TEMP%\r1608\C\raw\`，记录 `%TEMP%\r1608\C\meta.json`（12 站本地 curl HTTP 200；GitHub 两站本次 web_fetch 返回 compliance restriction，改用已接入的 github-remote `search_repositories` 取回实时结果并写入 raw/text，未绕过限制）：

| 站点 | 字节 | sha256 前12 | 尝试 |
|---|---:|---|---:|
| dify | 180378 | 8d2043f53371 | 1 |
| n8n | 521571 | b64103455385 | 1 |
| langflow | 45779 | 2bba65999a96 | 1 |
| activepieces | 237032 | 2ebe47fbd941 | 1 |
| pipedream | 178008 | 3790384cb441 | 1 |
| anthropic-skills | 823097 | bdf8a6353acb | 1 |
| skills-sh | 943937 | 8cd5c61bcfa4 | 1 |
| skillhub | 338745 | 49b9f31d5d18 | 1 |
| deeplearning | 71005 | 202e54fb8d2d | 1 |
| trending | 1877 | ee1cbc7be0e6 | 1（GitHub connector：created:>=2026-12-19 stars:>=30 搜索降级） |
| topics-ai | 1984 | bae6afa81910 | 1（GitHub connector：topic:ai sort=stars） |
| openclaw | 291054 | bb62e8240469 | 1 |
| waytoagi | 381178 | b1b3f795ce04 | 1 |
| deepseek-plugin | 117726 | 50638e901d81 | 1 |

深挖 Dify 官方文档（A 轮 130 篇离线 bundle 中本轮重新选页、重新核引文）：本轮采用 `publish/webapp/chatflow-webapp.md`（6,798B `2130758d654a`）、`publish/webapp/workflow-webapp.md`（6,450B `704b415cfe01`）、`build/additional-features.md`（7,885B `52c5bdda1c3c`）三页落地；其余 13 站首页已抓取逐站核对，未发现本轮新增独点。

GitHub 实时扫描（connector，2026-12-25）：`topic:ai` 总量 209,132，前 20 含 morluto/rea 510,314★、openclaw 396,776★、obra/superpowers 343,486★、hermes-agent 276,081★、firecrawl 223,853★、n8n 215,486★、AutoGPT 188,722★、prompts.chat 181,436★、dify 163,695★、langchain 151,174★、caveman 128,670★ 等；近 7 天新建高星搜索总量 1,755，见 yetone/alma 3,249★（跨平台 agent harness + GUI）、PycKamil/skyfall 2,807★（本地 macOS computer-use）、Sudhendra/pretrain-index 1,802★（Markdown 知识库+图谱+MCP）、adaptyteam/paywall-expert 1,154★（Claude Code 技能，定价决策）、qybaihe/skyphone 1,126★（WebRTC 手机 computer-use）；成人生成器/越狱/非 AI 仓库按四象限淘汰不学。

## 二、双键查重

按「来源标识（Dify `publish/webapp/chatflow-webapp`、`publish/webapp/workflow-webapp`、`build/additional-features` + r1608C）＋概念词」全库 `rg -F`（排除 `memory/co-learn` 旧留痕）：
- 0 命中且入库：`Each conversation thread maintains its own memory and context`、`Pre-conversation Forms`、`Every form field adds friction`、`System generates 3 contextual next questions after each response`、`Start new`、`Voice Input`、`More like this`、`Saved results persist across user sessions`、`Each saved result includes the original inputs and full outputs`、`discrete tasks that produce specific outputs`、`The feature only appears in the **Features** panel`、`default TTS model`、`default STT model`、`up to 1,000 characters`、`Images: 10 MB`、`Video: 100 MB`、`Without it, each message fails with an error instead of a reply`。
- 边界校正：r1601B-2 只覆盖 WebApp 公开访问边界，不含 Chat/Workflow Web App 交互语义；r1601B-3 覆盖批量 CSV UTF-8，不重述；r1608B-2 同 `additional-features.md` 只取 Show Thinking 段，C-3 取 Features 配置前置与限额，不重复；r1383C-2 是上传批次 `UPLOAD_FILE_BATCH_LIMIT` 口径，与按类型单文件上限不同。

## 三、落地点（3 点 / 2 宿主）

| 编号 | 宿主 | 提升层 | 独点 |
|---|---|---|---|
| r1608C-1 | engineering/agent-capability-assembly | 工具 / 工作流 | Chatflow 发布即生成响应式 Chat Web App，跨会话保上下文、继承编排设置；前置表单必填齐才激活 Start Conversation，每多一字段多一分摩擦；每条会话线程独立 memory/context，支持 Start new/Pin/Delete；每条回复自动生成 3 个语境相关追问；STT 麦克风实时转写、发送前可编辑、浏览器需授权；知识库引用显示在回复下方 |
| r1608C-2 | defaults/wb-flow-automation | 工作流 / 工具 | Workflow Web App 面向离散任务、不维护对话上下文；单次结果提供 Copy/Save/Feedback/More like this；Saved 含原始 inputs+full outputs 且跨会话持久保留；More like this 开启后以小变侧重跑整条 workflow；Run Batch 每行一次执行、并行、失败标 error details（CSV UTF-8 见 r1601B-3） |
| r1608C-3 | defaults/wb-flow-automation | 工具 / 工作流 | App Features 前置与硬上限：TTS/STT 仅在工作区 Default Models 配好默认 TTS/STT 模型后才在 Features 面板出现，Auto Play 随回复流式播放；Follow-up 自定义 prompt≤1,000 字符可调数量/措辞/长度；File Upload 单文件 Images 10MB / Documents 15MB / Audio 50MB / Video 100MB；Citations 只在知识库引用时显示；OpenAI Moderation 用 AI credits 免费、用自己的 OpenAI Key 未配则每条消息报错，Keywords 命中任一即回 preset response |

## 四、改动文件

- `engineering/agent-capability-assembly/SKILL.md` 1.48.23→**1.48.24**（+1 条路由）+ `references/knowledge-base.md`（+r1608C-1）
- `defaults/wb-flow-automation/SKILL.md` 1.32.12→**1.32.14**（+2 条路由）+ `references/knowledge-base.md`（+r1608C-2、+r1608C-3）
- 留痕：本文件。

## 五、功能套件检查

wb-ponytail / wb-max-token-saver / wb-context-compressor 三件覆盖完整，无增删；本轮不改功能套件文件。

## 六、自检

3 个 id 未落地前全库 0 命中；每条引文均在对应 Dify 源文件空白归一化后命中；SKILL.md 行数均 ≤500（agent-capability-assembly 497、wb-flow-automation 435）。临时目录 `%TEMP%\r1608\C` 批末统一清理。