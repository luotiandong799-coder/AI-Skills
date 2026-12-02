# 学习：Agent Reach —— 视频宣传 vs 仓库真实内容（2026-12-02）

## 信源与核验

- 视频：B站 `BV1xx1WzkE5q`（36 秒，UP「乐乐宝藏库」，播放 2,642，简介给的是夸克网盘链接）。实拉音频转写后确认：全片只有功能罗列（搜 B站、读 V2EX、查 Twitter、看字幕、访问小红书/X、视频播客转文字），**没有安装步骤、没有架构说明**，属导购型短视频。
- 仓库：`Panniantong/Agent-Reach`，GitHub API 实查 **116,475 stars**（MIT，Python 3.10+），视频所称 114.8k 为拍摄时快照，属实但已过期。
- 一手材料：README（14,606 B）+ `docs/install.md`，全部结论逐串命中原文。
- 风险提示：视频简介的夸克网盘包不是官方渠道；官方明确「PyPI 上叫 agent-reach 的包不是本项目」。只应从 `raw.githubusercontent.com/Panniantong/Agent-Reach/main/docs/install.md` 安装。

## 落地点（5 点，1 个技能文件）

文件：`research/agent-reach/SKILL.md`（research 类无 version 字段，按日期节落地，未伪造版本号）

1. **平台×动作 = 首选→备选的有序工具列表**：bili-cli 失败换公开接口，网页先 Jina 再 Exa；换工具只改列表，调用方语义不变 → 能力与实现解耦。
2. **渠道三级稳定性承诺**：默认（即装即用）/ 可选（登录或 Key，按需装）/ 实验（反爬严、可能随时失效）——实验渠道不承诺结果，先给替代路径。
3. **凭据边界 = 专用浏览器 + 单站复制 + 只读**：只复制该站登录、不读密码库、不发帖评论点赞私信、建议小号、Key 走本地终端不入聊天。
4. **安装/排障契约**：只认官方 release + install.md；1.6+ 单 JSON（ok / result / error.hint），失败照 hint 执行；version 三态判据；installation_report 原样转述不改写。
5. **状态收口 `~/.agent-reach/` + 可逆卸载**：升级/迁移/删除只动一处，卸载先列清单确认。

## 提升层

| 点 | 层级 |
|---|---|
| 1 | 工具（后端阶梯）/ 可复用 Skill（语义稳定、实现可换） |
| 2 | 可复用 Skill（能力分级声明） |
| 3 | 工作流（凭据代持边界） |
| 4 | 工具（错误契约）/ 工作流（供应链信任） |
| 5 | 工作流（可逆安装卸载） |

## 复核

- `python3 _tools/verify_skill_index.py --fix`：全部通过（三表同步 / 版本准确 / 8类归档 / description 非空 / 无旧路径）。
