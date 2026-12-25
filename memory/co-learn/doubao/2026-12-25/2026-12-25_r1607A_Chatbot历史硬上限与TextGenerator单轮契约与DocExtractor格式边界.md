# r1607-A 学习留痕（2026-12-25 · Dify Chatbot 历史硬上限 / Text Generator 单轮契约 / Document Extractor 格式与输出边界）

## 一、信源实拉

14 站全量逐站重新实拉（A 轮，独立抓取，未复用前轮）：14/14 成功。文件 `%TEMP%\r1607\A\raw\`，记录 `%TEMP%\r1607\A\meta.json`（waytoagi 因 schannel 证书吊销检查离线重试 8 次，加 `--ssl-no-revoke` 后第 9 次 200；其余首跑成功）：

| 站点 | 字节 | sha256 前12 | 尝试 |
|---|---:|---|---:|
| dify | 180378 | 2f8517c69e0b | 1 |
| n8n | 521571 | b64103455385 | 1 |
| langflow | 45779 | 2bba65999a96 | 1 |
| activepieces | 237032 | 69473bdb61b2 | 1 |
| pipedream | 178008 | 3790384cb441 | 1 |
| anthropic-skills | 237886 | daa25d637e8d | 1 |
| skills-sh | 943937 | 5691b2dd1b20 | 1 |
| skillhub | 339957 | 777dc37498b4 | 1 |
| deeplearning | 144727 | b07df23b94af | 1 |
| trending | 625543 | 4f29785d961f | 1 |
| topics-ai | 544306 | 3d250f832b84 | 1 |
| openclaw | 291054 | bb62e8240469 | 1 |
| waytoagi | 380797 | 1d3860430f31 | 9 |
| deepseek-plugin | 117726 | 50638e901d81 | 1 |

深挖 Dify 官方文档：`https://docs.dify.ai/_llms/en/cloud.txt` 索引解析 113 篇 `.md` 全量下载至 `%TEMP%\r1607\docs_all\`（113/113 成功，786,138B）；本轮采用 `build/chatbot.md`（9,010B `0ceab2329241`）、`build/text-generator.md`（10,437B `81b74ab3e1b3`）、`nodes/doc-extractor.md`（4,720B `4a317f4eaa88`）三页落地；其余 13 站首页已抓取逐站核对，未发现本轮新增独点。

## 二、双键查重

按「来源标识（Dify `build/chatbot`、`build/text-generator`、`nodes/doc-extractor` + r1607A）＋概念词」全库 `rg -F`（排除 `memory/co-learn` 旧留痕）：
- 0 命中且入库：`Chatbots keep up to 500 messages or 2,000 tokens of history per conversation`、`If either limit is exceeded, the oldest messages will be removed`、`update variable values mid-conversation`、`simple single-turn apps`、`no conversation history, the prompt is the model's only source of context`、`a paragraph-type query variable is automatically inserted`、`API-based Variable`、`Each generation is saved as a version`、`Debug as Multiple Models`、`run up to 4 models simultaneously`、`EML and MSG files for email content extraction`、`EPUB books, VTT subtitles, JSON/YAML data, and Properties files`、`VTT subtitle files merge consecutive utterances by the same speaker`、`Single file input produces a`、`Multiple file input produces an`、`The output variable is named text`。
- 边界校正：既有 Dify 文件处理条多讲知识库上传/抽取与 chunk，不含 Document Extractor 节点返回类型、VTT 合并与邮件格式；Chatbot 历史条与 Text Generator 条此前未落，均按新面保留。

## 三、落地点（3 点 / 2 宿主）

| 编号 | 宿主 | 提升层 | 独点 |
|---|---|---|---|
| r1607A-1 | defaults/wb-context-compressor | 工作流 / 可复用 Skill | Dify Chatbot 每会话历史硬上限 500 条消息或 2,000 tokens，任一先到即丢最旧；变量值可在对话中途修改，prompt 随新值调整；关键状态不能只靠聊天历史 |
| r1607A-2 | defaults/wb-flow-automation | 工具 / 工作流 | Text Generator 是单轮无历史应用，prompt 是唯一上下文；新建自动插入 paragraph 型 `query` 变量；支持 API-based Variable 运行时拉外部值；AI 生成 prompt 会存版本；Debug as Multiple Models 可最多同时跑 4 个模型 |
| r1607A-3 | defaults/wb-flow-automation | 工具 / 工作流 | Document Extractor 支持 EML/MSG、EPUB、VTT、JSON/YAML/Properties 等；VTT 同说话人连续语句合并；单文件返回 string、多文件返回 array[string]，输出变量名 `text`；Excel/CSV 转 Markdown 表格 |

## 四、改动文件

- `defaults/wb-context-compressor/SKILL.md` 4.111.0→**4.111.1**（+1 条路由）+ `references/knowledge-base.md`（+r1607A-1）
- `defaults/wb-flow-automation/SKILL.md` 1.32.7→**1.32.9**（+2 条路由）+ `references/knowledge-base.md`（+r1607A-2、+r1607A-3）
- 留痕：本文件。

## 五、功能套件检查

wb-ponytail / wb-max-token-saver / wb-context-compressor 三件覆盖完整，无增删；本轮无套件升级。

## 六、自检

3 个 id 未落地前全库 0 命中；每条引文均在对应 Dify 源文件空白归一化后命中；SKILL.md 行数均 ≤500。
