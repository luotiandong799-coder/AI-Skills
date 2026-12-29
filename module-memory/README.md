# module-memory · 十三模块分类（GitHub 镜像）

> 本地真身（实体）：`ph_3hjpwzyyntk3\ph_oe2kxypafr8a\module-memory\`（C 盘 `.workbuddy\...\personal\module-memory` 只是 junction 镜像，不落盘）。
> 本目录是**只读镜像**：本地改完后用 `_tools/module_classify.py --mirror <源目录>` 同步到这里，并随仓库 commit/push 到 GitHub 备份。

## 这是什么

把 142 个 SKILL.md 按**十三模块**逻辑分类（跨 8 类物理归档的能力视图），并存放 13 个模块的经验记忆：

| 文件 | 内容 |
|---|---|
| `00_总索引.md` | 13 模块清单（定位 · 主技能数 · 入口）+ 读取路由 + 口径说明（与本地真身逐字节一致） |
| `00_技能分类总表.md` | **自动生成**：① 13 模块主分类（每个技能：路径 · 版本 · `modules:` 标签）② 次模块索引（跨模块技能）③ 未纳入十三模块的技能清单 |
| `<模块码>/MEMORY.md` | 13 个模块各自的规则与经验（TI DI EI VI RI MI KI CI OI PI SI AI PDI），条目格式 `- ｜日期｜来源技能｜结论｜证据/落点` |
| `KI/daily/*.md` | 知识模块的日级流水（如有） |

## 口径（与 00_总目录 §3.6 一致）

- **主模块** = 各 `SKILL.md` frontmatter `module:` 首字段；**次模块** = `modules:` 全部标签（含主模块）。
- 物理归档不变：技能仍落在 8 类目录（`agent/ defaults/ engineering/ meta/ media/ research/ system/ writing/`）；十三模块只做逻辑分类/触发路由/缺口识别，不搬目录。
- 全库 **142** 个 SKILL.md：带十三模块主标签 **142** 个（**142/142 全覆盖**）；未标 `module:` **0** 个；沿用旧/非标准标签 **0** 个（2026-12-23 全库整理后基线；详见 `00_技能分类总表.md` 第三节）。
- **硬规矩（2026-12-23 用户强制）**：每个 `SKILL.md` frontmatter 必写 `module:`（13 码之一）+ `modules:`（含主模块）；`_tools/skill_gap_audit.py` 已把 13 码标签与共学命名列为硬门禁（pre-commit / pre-push 自动拦）。细则见 `00_做前预读_共学三方纪律.md` §八。
- 各模块计数以 `ph_3hjpwzyyntk3\skills` 盘面 `module:` 实测为准；`00_总索引.md` 的「主技能数」列由脚本校验。

## 常用命令（仓库根目录运行）

```bash
python _tools/module_classify.py --check          # 体检：总表 & 总索引计数 是否与磁盘实测一致（不一致 exit 1）
python _tools/module_classify.py --fix            # 仅重生成 module-memory/00_技能分类总表.md
python _tools/module_classify.py --mirror "ph_3hjpwzyyntk3\ph_oe2kxypafr8a\module-memory"   # 从本地真身镜像 MEMORY.md/总索引 → 本目录，再 --fix
```

新增/改名/删技能、改 `module:`/`modules:` 标签、或在本地 `module-memory` 写新经验后：本地跑 `--mirror` + `--check` → commit → push；云主机 `git fetch && git merge --ff-only origin/main` 同基。