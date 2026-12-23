# r1556C · 远端执行边界 / 后台化静默降级 / Windows 三条落地路

- 时间：2026-12-23（UTC+8），第 1556 批 C 轮
- 判重基准：全库双键检索（`worker credentials`、`stores only its hash`、`GitHub publication`、`survive a restart`、`app-owned`、`does not replace an existing Gateway`、`Windows Server` 全 0 命中；`yieldMs`/`awaitResults`/`host=node` 已有多条，逐条判增量）
- 落地：3 个真独点，均已合入 SKILL.md 升版并同步 KB

## 一、16 站全量实拉（本轮独立重抓，全部 200）

| 站 | HTTP | 字节 |
|---|---|---|
| dify | 200 | 178,804 |
| n8n | 200 | 521,659 |
| langflow | 200 | 45,779 |
| activepieces | 200 | 237,032 |
| pipedream | 200 | 183,600 |
| anthropic(gh) | 200 | 237,913 |
| skills.sh | 200 | 943,935 |
| skillhub | 200 | 349,055 |
| deeplearning | 200 | 146,945 |
| trending | 200 | 646,025 |
| topics-ai | 200 | 544,970 |
| openclaw | 200 | 290,896 |
| waytoagi | 200 | 379,298 |
| deepseek-plugin | 200 | 117,714 |
| hf | 200 | 399,433 |
| modelscope | 200 | 4,672 |

## 二、本轮深挖与判重

实拉页：`gateway/cloud-workers/security-model`（329 词）｜`gateway/background-process`（2,005 词）｜`platforms/windows`（2,123 词）｜`cli/gateway/service`（1,557 词）｜`gateway/clients`（1,615 词）｜`security/THREAT-MODEL-ATLAS`（1,313 词）｜`clawhub/security`（294 词）｜`cli/uninstall`（416 词）｜`gateway/authentication`（1,100 词，模型厂商鉴权，方向不投入）｜`gateway/cloudflare-access`（1,409 词）。

**弃用**：`clawhub/security` 的披露口径已由 r1413C-1 整条落过；`cli/uninstall`/`cli/gateway/service` 属常规卸载与服务管理，无独有增量；`cloudflare-access` 是反向代理拓扑，个人使用价值低；`security/THREAT-MODEL-ATLAS` 为贡献者威胁建模分类表。
**取用**：cloud-workers 安全模型、background-process 降级语义、Windows 三选一。

## 三、三个独点

**C-1 · 远端只收命令与文件，不模型、不提示、不转录、不凭证**（→ `system/remote-exec-world` 1.10.14→1.10.15）
回合/模型/提示/转录/工具策略全留 Gateway；模型凭证绝不发 worker，带 instance role 的 AWS 机器直接拒；worker 凭证一次派发一张、只存哈希、过期重连拒；enrollment 单次使用、失败或超时即吊销，setup 命令不得含凭据（走 `setup secrets`）。GitHub 发布在 Gateway：token 不进 argv/remote URL/.git/config/转录，仓库 hooks 不跑。出站网络归云厂商策略。

**C-2 · 后台化有三种静默降级**（→ `engineering/wb-agent-native-cli` 1.17.14→1.17.15）
`background: true` 的"活过重启"只在 Linux/macOS 网关上成立，普通命令 Gateway 一停就没；`host=node` 时 `background`/`yieldMs` 被忽略仅告警；`process` 被策略禁掉时 `exec` 直接忽略后台参数跑到底；移入后台不停表。`timeoutSeconds` 调小默认只提早返回 sessionId，但在 `awaitResults`/节点/has no process 时会直接杀。`OPENCLAW_SHELL=exec` 供 profile 跳过交互式初始化。

**C-3 · Windows 装 Agent 是三选一，不装网关也能用**（→ `system/windows-agent-workstation` 1.2.2→1.2.3）
原生网关（Store+WinGet、隔离会话、免管理员、需系统报告支持）／应用独占 WSL 发行版（不动其它 distro，原生不支持才选）／接已有网关；Windows Server 无原生。本机 MCP 模式**不需要网关**，端点与 bearer token 在开发者设置，可与节点模式并存或单用。节点能力按族给，录屏/拍照类需显式 opt-in。

## 四、功能套件自检

`wb-ponytail` / `wb-max-token-saver` / `wb-context-compressor` 覆盖完整，本轮不改。

## 五、信源健康度

16 站全部 200；skills.sh 本轮首请求即 200（无需换 UA）；modelscope 仍为空壳页（持续计数中）。
