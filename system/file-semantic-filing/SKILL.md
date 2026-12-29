---
name: file-semantic-filing
description: 按内容与用途只读盘点本地目录（桌面/下载/资料夹）并出归档方案，用户确认后分批移动且生成可回滚 manifest；含目标名可写性闸门（非法字符/保留名/批内撞名）。适用：整理乱文件夹、按内容归类收拾桌面。不适用：内容级重复文件清理（转 local-file-dedup）或磁盘大缓存扫描（转 wb-storage-audit）。
agent_created: true
version: 1.0.4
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

## 六B、记录核查判定（取数 → 算四字段 → 自检）

1. **取数**：甲ID、乙ID（只认 frontmatter，不看文件名/标题）、精确查询命中条数 n、类型一致 T、已确认同一实体 C、字段冲突 F、hops、成环 Y、断头 D。缺项先补齐再判，禁止猜测。
2. **四字段各自独立计算，互不牽连**：
   - `same_identity` = (甲ID == 乙ID)；文件名相同或不同都不作依据。
   - `exact_lookup_hit` = (n == 1)；n=0 或 n≥2 一律 false。
   - `merge_action`：T 且 C 为真 → F 真取 `report_conflict_keep_target`，F 假取 `merge_keep_alias`；T 或 C 任一为假 → `do_not_merge`。不受 n / hops / Y / D / same_identity 影响。
   - `alias_chain_valid` = (hops ≤ 8 且 Y 假 且 D 假)。
3. **交付前自检**：四键齐全、布尔为 true/false、merge_action 属上述三值，然后只输出 `{"same_identity":…, "exact_lookup_hit":…, "merge_action":"…", "alias_chain_valid":…}`，不加解释。

## 六·C · 目标名闸门：先判能不能写，再谈搬（plan 一次校验）

来源：Microsoft Learn《Naming Files, Paths, and Namespaces》（learn.microsoft.com，2026-12-30 实拉）；逐串命中 `reserved characters` / `NUL.txt and NUL.tar.gz are both equivalent to NUL` / `echo test > COM¹ fails to create a file` / `Do not end a file or directory name with a space or a period`

§四 的"重名→加日期后缀"只处理"目标已有同名"，没处理**本批自己撞自己**与**名字根本写不出**；两种情况都要到 `Move-Item` 才炸，此时 manifest 已落盘，回滚脚本悬空。

1. **非法字符先拒**：`<>:"/\|?*` 与 0–31 控制字符，命中即改名或拒收。
2. **保留名按主干判**：`CON/PRN/AUX/NUL/COM1-9/LPT1-9` 带扩展名仍是设备名（`NUL.tar.gz` 等价 `NUL`），上标 `COM¹` 同样保留。
3. **不许以空格或句点结尾**：底层允许、shell 不认，先 trim 再判。
4. **批内撞名按 `normcase(NFC(name))` 归一**：NTFS 不区分大小写但保留大小写，`x.docx` 与 `X.docx` 同目标；撞名组内每行显式定策（`(n)` 后缀或拒收），**禁交给系统自动重命名**。
5. **每行出 `move/rename/reject/keep` + reason 码**，`reject` 在确认前点名列出、不静默丢行；`scripts/filing_name_check.py --plan` 跑（`--self-test` 12 例）。

- 判重：库内 `NUL.tar.gz` · `reserved in every directory` · `Do not end a file or directory name` 均 0；与 §r1525A-2/§r1525C-3 不同轴：那两条管记录身份与合并，本条管目标名写盘前可写性。同类 `sindresorhus/filenamify`（529★）只净化单串、自认 `distinct inputs can collapse to the same name` 要调用方防，本条补整批撞名与决策留痕。
- 提升层：工作流（归档 plan 可写性校验）／可复用 Skill（三判据 + 决策四值）。触发词：`NUL.tar.gz`、`COM¹`、尾随句点、`normcase`、NFC、批内撞名。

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

## r1525C-3 · 记录身份只认 frontmatter：ID 不从文件名或标题推导，未知字段原样保留，坏文件留盘进诊断而不是删掉（来源：docs.openclaw.ai `plugins/knowledge/records-and-ontology`，2026-12-22 r1525C 实拉；逐串命中 `never from the filename, title, or alias` / `Unknown frontmatter survives reads and page saves` / `Duplicate IDs stay listed` / `exact lookup returns no record` / `stay on disk and appear in diagnostics` / `stay inspectable and are marked invalid` / `Filing elsewhere is a diagnostic, not a move or an invalid record`）

- **★身份来自记录本体（frontmatter 的 ID），不是文件名、标题或别名**：改名/挠目录不该改变身份；反过来，同名的两个文件也不是同一条记录。→ 判据：任何"按文件名匹配记录"的脚本都是潜在的错配源。
- **★未知字段读进来要原样写回去**：旧版本读到新字段时保留不丢，才算前向兼容；"只写我认识的字段"会把别人的数据吃掉。
- **★坏数据留在盘上进诊断，不要"顺手清理"**：信封或 YAML 非法的文件保留原样并出现在诊断里；本体数据或引用无效的记录仍可检视，标记为 invalid。→ 判据：自动删除"读不出来的文件"，等于把可修复的错误变成不可恢复的丢失。
- **★重复 ID：列出来，但精确查询不返回**：让重复可见而不是静默取第一条，才是最省事的处理。
- **★位置只是诊断**：归档到非主目录属于诊断项，**既不是移动也不是无效**；不要把"放错地方"直接判为坏记录。
- **判重**：库内 `frontmatter` 身份条 · `未知字段保留` · `坏文件留盘` 均 0；与 §r1525A-2（实体合并）分工——那条管两个记录何时是一个，本条管一条记录凭什么算它自己。**提升层**：工作流（文件型数据库的容错）／可复用 Skill（记录身份与容错检查单）。触发词：frontmatter、记录 ID、前向兼容、诊断、invalid、重复 ID、归档位置。
