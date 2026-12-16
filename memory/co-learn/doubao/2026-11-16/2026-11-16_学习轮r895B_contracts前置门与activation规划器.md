# 学习轮 r895B · contracts 前置门、toolMetadata 重放语义与 activation 规划器

- 日期：2026-11-16（r895 第 2 轮）｜来源：`plugins/manifest/capabilities`（30,845B）
- 落地：ed 3.778.0 → **3.779.0**（4 点）

## 一、10 站实拉

| 站点 | 字节 |
|---|---|
| dify | 234,767 |
| n8n | 492,201 |
| langflow | 34,883 |
| activepieces | 237,126 |
| pipedream | 213,843 |
| agentskills | 249,563 |
| skills.sh | 917,434 |
| openclaw | 305,103 |
| modelscope | 4,683（JS 壳） |
| waytoagi | 232,528（JS 壳） |

## 二、落地 4 点

| # | 点 | 提升层 |
|---|---|---|
| 1 | contracts=注册前置门（漏声明静默失效；storage 保留 filesystem 等） | 工具·Skill |
| 2 | `replaySafe` 只覆盖同进程；无 `toolMetadata` 回退为"每次加载" | 工具·工作流 |
| 3 | `activation` 非生命周期 API；`onStartup` 必设；回退链与诊断 | 工具·工作流 |
| 4 | `capabilities` 三档处置；`confidence` 非校准概率 | 模型·工具 |

## 三、复核

- ed **3.779.0**：4,478,317B / 8,182 行（+6），CRLF=0。
- 判重备注：7241 已占注册与清单双写、`optional` 两处对齐、`profiles` 白名单；6886 已占子代理 profile 只能减工具；6927 已占决策模型两次准入；6938 起的 contracts 清单条目只列了种类未及"注册前置门/静默忽略"语义。本轮只补前置门与缺省回退。
