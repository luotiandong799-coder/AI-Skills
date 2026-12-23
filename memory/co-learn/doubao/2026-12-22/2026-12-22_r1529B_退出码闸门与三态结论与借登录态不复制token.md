# r1529B · 结论达标退出码 / 三态结论与快照绑定续跑 / 借登录态不复制 token

- 日期：2026-12-22 第 B 轮（batch r1529，2/3 轮）
- 判重基线：批前盘点 workbuddy 留痕最新仍为 2026-12-21（无新增）；基线 HEAD `021c30d`（r1529A）
- 查重键：来源标识（GitHub `openhackai/OpenHack` README，SHA `f28a45807bf8508aabd9eca37a87c2c4ef5243e6`）+ 概念词（fail-on、exit code 2、partial、source snapshot、triage carries forward、reuse login without copying tokens、env vs saved profile precedence）

## 一、22 站逐站实拉（本轮重拉）

| 站点 | 状态 | 产出 |
|---|---|---|
| Dify | 200 | 无新内容 |
| n8n | 200 | 无新内容 |
| LangFlow | 200 | 无新内容 |
| Activepieces | 200 | 无新内容 |
| Make | 403 | 进不去 |
| Pipedream | 503 | 不可用 |
| Anthropic Skills | 200 | 无新内容 |
| skills.sh | 200 | 首页 224 条链接，抽出 `mattpocock/skills/*` 等 14 个 registry 条目；详情页 JS 半渲染，改由 GitHub 取全文 |
| SkillsMP | 403 | 进不去 |
| Full Stack Skills | 503 | 不可用 |
| 腾讯 SkillHub | 200 | 商店介绍（实名核身 + 三线安全审核：内容合规 / 科恩漏洞扫描 / 云鼎模型安全；网页/CLI/Agent 三种发布；按次计费结算），无个人可复用方法 |
| 阿里虾小宝 | ERR | 连接失败 |
| 智谱 AgentMore | 503 | 不可用 |
| deeplearning.ai | 200 | 无新内容 |
| GitHub Trending | 200 | 22 条；新面孔 `openhackai/OpenHack`、`Leonxlnx/cinetic`、`google/GNM`、`anomalyco/rune`、`debpalash/VoiceStudio`；**本轮三点来源 = OpenHack README** |
| GitHub AI 标签 | 200 | 无新内容 |
| docs.openclaw.ai | 200 | 无新内容 |
| agentskills.io | 200 | 无新内容 |
| WaytoAGI | 200 | 无新内容 |
| deepseek-plugin.org | 200 | 无新内容 |
| Hugging Face | 200 | 无新内容 |
| ModelScope | 200 | 仅 4.6KB SPA 空壳，无正文 |

19/22 可用。VPN 未启用。

## 二、判重与弃用

| 候选 | 结论 |
|---|---|
| `mattpocock/skills`·`writing-for-agents`（SHA `a37608da`） | 与 §r1294A-1（两种载荷/信息层级/完成判据/先导词/否定陷阱/no-op）重叠 >90%，且 §r1017A 已覆盖上下文指针与两级负载 → **纯重复，弃**（不重复落地） |
| `mattpocock/skills`·`resolving-merge-conflicts` | 冲突解决流程（读历史→保双方意图→不发明行为→跑类型检查/测试/格式化→提交）已被 wb-review-gate / wb-execute-discipline 同类覆盖，且详情页正文残缺不全，弃 |
| skills.sh registry 14 条 | 均为能力清单，无方法层新内容 |
| 腾讯 SkillHub 首页 | 平台介绍，无方法 |
| OpenHack 子扫描流水线（map→focused review→challenge→judge） | 与 §r1528B-1 探针三段分离重叠 >70%，弃 |
| OpenHack 授权测试治理（`X-OpenHack-Engagement` 头 / 范围变更再确认） | 与本轮 B-3 凭据边界同文件同源，篇幅所限未单列，留待后续轮 |
| OpenHack 四段增量 | **取用三处**：退出码四态与通道分离、三态结论与快照绑定续跑、借登录态不复制 token |

## 三、落地（3 点 / 3 文件）

| 点 | 文件 | 版本 | 提升层 | 独有点 |
|---|---|---|---|---|
| B-1 结论达标编成第三个退出码 | `engineering/wb-agent-native-cli` | 1.17.1→1.17.2（196→203 行） | 工具 / 工作流 | 0 完整 / 1 失败或部分 / **2 达到 `--fail-on` 阈值的有效发现** / 130 取消；报告走 stdout、进度走 stderr（混流则 JSON 永不可解析）；时间与花费双上限取先到，价格未知时明写 unknown 而非猜数 |
| B-2 复用的有效期由输入快照决定 | `system/harness-decision-reuse` | 1.7.2→1.7.3（178→185 行） | 工作流 / 可复用 Skill | `Partial` 是独立结论态（有结果≠干净）；resume 必须同一源快照，源变即重开；分诊结论按**条目**跨次继承而非按整份报告继承；续跑钉住原模型与配置 |
| B-3 借登录态不复制 token | `system/credential-scoping` | 1.23.10→1.23.11（409→416 行） | 工具 / 工作流 | 调第三方官方 CLI（隔离临时目录 + 禁其原生执行工具）复用登录态、不复制 token；**密钥来源优先级无通用默认**（OpenHack 环境变量优先 vs OpenClaw 已存 profile 优先，方向相反，须实测后写死）；密钥不进仪表盘 API 返回、不进报告，落盘仅属主 |

来源：`https://github.com/openhackai/OpenHack` README，2026-12-22 r1529B 经 GitHub MCP `get_file_contents` 实拉（SHA `f28a45807bf8508aabd9eca37a87c2c4ef5243e6`）。

## 四、功能套件检查（本轮）

`wb-ponytail` / `wb-max-token-saver` / `wb-context-compressor`：B-1 属 CLI 契约层（`wb-agent-native-cli`），B-2 属决策复用层（`harness-decision-reuse`），均不与三件套的裁剪/压缩职责重叠；三件套覆盖完整，无增删。
