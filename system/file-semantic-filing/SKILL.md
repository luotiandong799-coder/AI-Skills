---
name: file-semantic-filing
description: 按内容与用途整理本地目录（桌面/下载/项目夹/资料夹），产出可执行的归档方案。当用户说"整理文件""文件夹太乱""按内容归类""桌面收拾一下""把这些文件归档""理一下下载文件夹"时使用。强制第一遍只读出清单（不删不移），用户确认后分批移动并生成可回滚 manifest；与 local-file-dedup（内容去重）、wb-storage-audit（缓存清理）分工，不做删除。
agent_created: true
version: 1.0.1
module: EI
modules: EI,SI
---

# 本地文件语义归档（只出清单，不动文件）

## 一、定位与分工

| 需求 | 走谁 |
|---|---|
| 按内容/用途归类、改名、归位 | **本技能** |
| 找重复文件并清理 | `system/local-file-dedup` |
| 清缓存、腾空间、磁盘占用审计 | `defaults/wb-storage-audit` |
| 批量删除 | 不在本技能范围；按 §五 走确认流程 |

**铁律**：第一遍**只读**。产出清单后停住，等用户点名要动哪些。用户说"整理"不等于授权删除。

## 二、盘点（只读）

用 python 而非 `du` / `Get-ChildItem -Recurse`（全盘递归会被超时杀掉）。跳过 junction 与 OneDrive 占位文件：

```python
import os, json
root = r"<目标目录>"
rows, stack = [], [root]
while stack:
    d = stack.pop()
    if os.path.islink(d):
        continue
    try:
        for e in os.scandir(d):
            if e.is_dir(follow_symlinks=False):
                if e.name in {".git", "node_modules", "__pycache__", ".venv"}:
                    continue
                stack.append(e.path)
            elif e.is_file(follow_symlinks=False):
                st = e.stat()
                rows.append({"path": e.path, "ext": os.path.splitext(e.name)[1].lower(),
                             "size": st.st_size, "mtime": int(st.st_mtime)})
    except (PermissionError, OSError):
        continue
print(json.dumps(rows, ensure_ascii=False))
```

每条至少留：路径、扩展名、大小、修改时间、**文件首行或文档标题**（判断归类的唯一可靠依据，只靠文件名会错分类）。

## 三、分类维度（选 1 个主维度，不要混用）

1. **用途**：项目 / 论文 / 采购 / 学习 / 个人证照 / 安装包
2. **状态**：在用 / 待处理 / 已完成 / 可归档 / 疑似废弃
3. **类型**：文档 / 表格 / 图片 / 音视频 / 压缩包 / 代码

判据：先按用途主轴分桶，再在桶内按类型排；不要出现"杂项"桶装一半文件——那说明维度选错了。

## 四、输出方案表（确认前的唯一交付物）

| 源路径 | 目标目录 | 理由 | 冲突 |
|---|---|---|---|
| `D:\...\拣选数据分析_v2_final.xlsx` | `论文\数据\` | 内容为 ABC 分类计算表 | 重名→加日期后缀 |

必须标三类风险：① 重名 ② 目标是受同步/备份管理的目录（OneDrive、Git 仓库） ③ 文件被进程占用。

## 五、执行（用户确认后）

1. **分批**：单批 ≤10 个，每批执行后核对数量。
2. **只移动，不删除**：`Move-Item` 到目标目录；确认要删的走回收站，不用 `rm -rf` / `del /S`。
3. **先写 manifest 再动手**：`[{src, dst, size, mtime}]` 存 `归档_manifest_YYYYMMDD.json`，回滚 = 反向移动。
4. **保留时间戳**：移动后核对 mtime 未变，否则影响后续按时间排序。
5. **重名不覆盖**：目标已存在则加 `_YYYYMMDD` 后缀，绝不 `-Force` 覆盖。

## 六、回滚

```python
import json, os, shutil
m = json.load(open(r"<manifest.json>", encoding="utf-8"))
for r in reversed(m):
    if os.path.exists(r["dst"]) and not os.path.exists(r["src"]):
        os.makedirs(os.path.dirname(r["src"]), exist_ok=True)
        shutil.move(r["dst"], r["src"])
```

## 七、已知坑

- **沙箱 safe-delete**：非 %TEMP% 的删除会被护栏拦，`Remove-Item -Force` 也拦；归档用移动，删除走回收站或让用户手动。
- **junction 与符号链接**：`os.path.islink` 对 Windows junction 返回 False，递归前需 `fsutil reparsepoint query` 或跳过不确定目录，否则会把 D 盘数据当 C 盘处理。
- **OneDrive 占位文件**：未下载的文件 `stat` 有大小但读不到内容，取首行会失败——按文件名归类并标"未下载"。
- **超长路径**：>260 字符先加 `\\?\` 前缀，否则 `Move-Item` 报路径不存在。
- **桌面交付混淆**：真实桌面用 `[Environment]::GetFolderPath('Desktop')` 取，别硬编码 `C:\Users\<user>\Desktop`（WorkBuddy 沙箱会把绝对路径虚拟化）。

## r1525A-2 · 合并只在"确认同一实体"时做：吸收页留盘做别名解析，链路上限 8 跳，绝不按名称相似度合并（来源：docs.openclaw.ai `plugins/knowledge/corrections`（合并小节），2026-12-22 r1525A 实拉；逐串命中 `When two pages of the same type are confirmed to be one entity` / `The absorbed page stays on disk` / `Records that name it are not rewritten` / `Its own field values win; conflicts are reported` / `Bodies are never merged automatically` / `Chains resolve up to 8 hops to an active page` / `Cycles, dead ends, and longer chains are invalid` / `never merge on name similarity alone` / `Automatic merging, merging claims or relationships, and merging across types are not supported` / `exact normalized title (weak)`）

- **★合并的准入条件只有一条：已确认是同一实体**（用户说了，或来源里写明）。名称相似、标题归一化相同只是**弱信号**，不能作为合并依据。→ 判据：合并请求里必须能指出"谁确认的/哪句话说的"，指不出就退回逐条修正。
- **★被吸收的页不消失，改成跳转**：吸收页留在盘上，此后所有**指向它的引用不改写**，读取时解析到存活页。→ 判据：批量改写引用是最容易漏的活；"留页做别名＋读时解析"把 N 处改写降成 1 处登记。
- **★字段冲突要报不要并**：存活页拿吸收页缺的标题、别名、标签、证据与字段；**它自己已有的字段值优先**，冲突单独报告。正文**永不自动合并**，要合并得人工给一份新正文。→ 判据：自动"取并集"会把两个不同口径的值混成一个。
- **★别名链最多 8 跳，环/断头/超长一律判无效**：指向它们的记录会被隐藏。→ 判据：合并回滚（undo）只撤销它加的东西，**保留之后的人工编辑，也不回退标题与正文**，所以链越长越难回滚。
- **★不做的三件事要写进契约**：不自动合并、不合并 claim 与关系、不跨类型合并。→ 判据：把"不支持"写清楚，比事后解释"为什么不一致"便宜。
- **判重**：库内 `别名跳转` · `8 跳` · `never merge on name similarity` 均 0；与 §r1524C-1（删除验收）不同轴——那条管删，本条管并。**提升层**：工作流（实体合并流程）／可复用 Skill（合并前四问：谁确认的、谁被吸收、字段冲突列了吗、正文要不要人工合）。触发词：实体合并、同一实体、别名、absorbed、名称相似、合并回滚。
