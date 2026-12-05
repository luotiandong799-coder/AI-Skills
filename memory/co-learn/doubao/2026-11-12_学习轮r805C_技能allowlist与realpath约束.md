# 学习轮 r805C · 技能 allowlist 三态、$ 引用三条硬规则、realpath 判逃逸

- 日期：2026-11-12（r805 第 3 轮）
- 来源：docs.openclaw.ai `tools/skills.md`（Loading order / Agent allowlists / Reference a skill / Security）
- 落地：ed 3.508.0 → **3.509.0**（3 点）

## 一、10 站实拉

| 站点 | 字节 |
|---|---|
| dify | 243,127 |
| n8n | 491,271 |
| langflow | 34,883 |
| activepieces | 240,087 |
| pipedream | 212,934 |
| agentskills | 262,270 |
| skills.sh | 914,074 |
| openclaw | 304,998 |
| modelscope | 4,683 |
| waytoagi | 231,315 |

## 二、判重（双键）

- 弃做：七级加载顺序 / 修订不可变快照 / 会话锁 revision（6162 已覆盖）；`disable-model-invocation` 三档绕过（6209）；`installPolicy` allow/warn/block 与确认（5468/6144）。
- 可落：技能 allowlist 三态（未覆盖）；`$` ≤8 与可见报错、大小写语义（新增）；`realpath` 0 命中、`skill-card.md` 256KiB 0 命中。

## 三、落地 3 点

| # | 点 | 提升层 |
|---|---|---|
| 1 | `defaults.skills` 省略=不限 / `entries.*.skills:[]`=全禁 / 非空=**最终集不合并**；见效于 prompt 构建+slash 发现+sandbox 同步+快照四面；**不是 shell 授权边界** | 工具 |
| 2 | `$` 单条 ≤8 个；超出或被隐藏**可见报错**；`$HOME` 保持文本、小写 `$home` 才引用、`\$name` 转义；`disable-model-invocation` 只进选择器不进 prompt | 工作流 |
| 3 | 技能根与 `SKILL.md` 用 **realpath** 判是否留在根内（`allowSymlinkTargets` 才放行）；`skill-card.md` 常规文件 ≤256KiB 且**读取期也成立**；`installPolicy` 拿不到有效决定即阻断 | 可复用 Skill |

## 四、复核

- ed 3.509.0：2,543,436B / 6,355 行（+6），CRLF=0。
