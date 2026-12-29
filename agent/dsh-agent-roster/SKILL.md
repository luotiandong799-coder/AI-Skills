---
name: dsh-agent-roster
description: 把多 Agent 团队写成可评审可校对的档案文件：人设、模型路由、工具边界、验收门写进 YAML 或 Markdown，编译为自包含产物，团队运行后逐字段核对运行时真实值（一致/降级/无法核对）。适用：建多 Agent 团队、固化成员人设与模型工具策略、团队换代。不适用：一次性并行委派（转 wb-subagent-delegation）、跨 agent 共享记忆（转 agent-guild）。身份真身读 agent/agent-guild 的 identity/profile.md（本技能只存定义与验收门）；8 岗人设可复用 meta/personal-ai-employees。
version: 1.0.1
module: OI
modules: OI
sources:
- 来自插件 @stofone/dsh-agent-roster@1.38.2（github.com/dsh-agent-roster/dsh-agent-roster，MIT）docs/guide.md 与 examples/ 的本地化（2026-12-29 插件本地化）
---
# 团队档案层（dsh-agent-roster 本地化）
一句话：团队先写成文件——人设、模型路由、工具边界、验收门全部落盘，建前可评审、建后可逐字段核对运行时实际存下的值，换代时还能带着旧会话与日志走。

## 相邻路由
| 场景 | 转哪里 |
| --- | --- |
| 即兴拆活、一次性并行委派 | engineering/wb-subagent-delegation |
| 跨 agent 共享身份/记忆/交接 | agent/agent-guild |
| 运行时团队协作与公告板编队 | engineering/wb-subagent-delegation（群策公告板编队节，合并自 dsh-swarm-orchestration） |
| 8 岗人设与领域角色分派 | meta/personal-ai-employees |
| 主控分诊/拓扑/任务书/验收 | agent/dsh-lead-dispatch |

## 档案根（先选一个，同一空间别混放）
`roster/` 空间库放共享角色与多档案（本机落点自定，推荐放主技能仓所在盘）；项目专属可放项目内 `.agents/roster/`。

## 两种格式与编译
- v1 平铺库：`<库根>/<id>/roster.yaml`，kind=dsh-agent-roster/v1，members 内联 systemPrompt。已冻结：只修 bug 不添字段。
- v2 空间：`shared-roles/<name>/AGENT.md`（共享角色，目录可嵌套三层、一层一份）+ `rosters/<id>/roster.yaml`（kind=dsh-agent-roster/roster@2）+ 可选 `snippets/`（正文片段库）、`space.yaml`（登记对账：声明几份/实际几份/缺了谁）。
- 编译产物 `dist/<id>-<version>.json`：自包含、成员带 executionPrompt、promptStats（字符数+逐段 sha256）与 provenance。
- 同一目录只认 roster.yaml → roster.yml → roster.json 里的一份；出现第二份算 error，绝不静默挑一份。未知键一律 error。
- 模板：templates/role-AGENT.md（v2 角色）、templates/roster-v2.yaml、templates/roster-v1.yaml。

## 执行提示词拼法（唯一）
executionPrompt = join(成员 prepend, 展开引用后的正文, ...prompt.parts, 成员 append)。
字符预算：正文 8000、单片段 6000、片段 16 个、展开后 12000、成员追加 6000。

## 编配与验收门
- stages：serial/parallel 列表，可选 join/on/maxRounds。
- gates：after/by/requires/verify。每条 verify 必须给 command 与 expectExit（1–8 条）——机器能跑的才算门；纯文字标准只能写进 requires 供人读。
- 失败回边 onFail：to 指向已声明阶段且不能在自己 after 里，maxRounds 1–5；回调环轮数乘积不大于 5。

## 队长与人设档案
- captain：role 引角色 + persona 指文件，或直接写。人设档案（members 为空）必须有 captain.persona 或 captain.role，否则报 persona-without-captain。
- 队长人设每个模型步重读：改文件下一步即生效，是活文件不是 spawn 时冻死的一段字。成员人设在 spawn 时冻结，修人设要换代。

## 事后核对三原则
1. 读运行时真正存下的值，不读自己发出去的参数——所以能抓到"档案说 A、运行时是 B"。
2. 拿不到证据就不冒充通过：读不到的项记"无法核对"，绝不记"一致"。
3. 同一成员在不同代团队可以结论不同——换代前正是要看这个差异。

## 参考
- references/guide-full.md：原插件使用手册全文（格式/工具/面板/路由/诊断，逐字段规则零丢失）。
