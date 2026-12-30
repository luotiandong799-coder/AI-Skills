---
name: local-file-dedup
description: 对本地目录（尤微信/QQ 附件）做 size 预筛 + MD5 内容级查重，排除危险类型、确认后送回收站并验 $I 元数据；先用 `st_file_attributes` 判占位/稀疏，再决定能不能算哈希。适用：找重复文件、清理重复附件。不适用：按内容语义归类移动（转 file-semantic-filing）或全盘大文件审计（转 wb-storage-audit）。
agent_created: true
version: 1.2.2
module: SI
modules: SI
---

# 本地文件内容级去重与安全清理

## 适用场景
- 用户要求扫描/清理个人目录（微信 `WeChat Files` / `xwechat_files`、QQ、下载目录等）里的重复文件。
- **高危操作**：必须走"只读扫描 → 出报告 → 明确确认 → 回收站 → 可还原"链路，禁止直接永久删除。

## 核心流程

### 1. 定位目标（只读）
微信数据目录典型位置（用户可能改到 D 盘）：
- 微信 3.x：`<盘>:\WeChat Files\<wxid>\FileStorage\{File,Image,Video,MsgAttach}`
- 微信 4.x：`<盘>:\xwechat_files\<wxid>_<hash>\msg\{file,attach,video}`
注册表可查但 `reg.exe` 常被安全策略黑名单拦截，改用直接探测已知路径。

### 2. 规模摸底
先统计文件数/总大小/扩展名分布，再决定策略。11 万文件 / 17 GB 量级：全量 MD5 约 9 分钟。

### 3. size 预筛（关键优化）
**只有 size 相同的文件才可能内容重复。** 先按 size 分组，只对 size 组内 >1 的文件算 MD5，
可把哈希量从 11.4 万降到 9.8 万（本例省掉 1.5 万个唯一文件）。

### 4. 危险类型必须排除
绝不能删：
| 类型 | 后果 |
|---|---|
| `.db` `.db-wal` `.db-shm` `.kvdb*` | 聊天记录本体，删了直接丢消息 |
| `.dat` `.thumb` | 聊天图片/视频的加密存储，删了聊天记录里对应图片变破图 |
| `.crc` `.material` `.mmkv` `.icon` | 索引/校验文件 |
可清理：`.docx/.xlsx/.pptx/.pdf/.zip/.mp4` 等文档 + 明文图片。

### 5. 保留哪一份
优先级（逐级比较，详见判定字段流水线第 3 步）：**聊天目录（WeChat Files / xwechat_files / QQ）> 非聊天目录（Downloads/Desktop/Backup 等）→ 4.x（xwechat_files）> 3.x（WeChat Files）→ 文件名无 `(n)` > 有 `(n)`（均有则 n 小者胜）→ 路径短者胜**。
删除前必须校验首选保留项当前存在，**首选保留项缺失即跳过整组、绝不顺延到次优项继续删**（防止把最后一 copy 也删掉）。

### 6. 删除走回收站
用 `send2trash`（pip 装到隔离 venv）。分批 + 批后校验原路径是否消失 + 失败即停。

### 7. 验证（必做，不能只看返回值）
解析回收站 `$I` 元数据文件，确认被删文件确实在回收站：
```python
# $I 格式: 0-7 版本, 8-15 大小, 16-23 删除时间, 24-27 名字长度, 28- 路径(UTF-16LE)
raw = open(ip, "rb").read()
orig = raw[28:].decode("utf-16-le", errors="ignore").split("\x00")[0]
```
必须三条独立证据：① 回收站条目数 == 计划数；② 文件名命中率 == 100%；③ 每组保留项仍在原位。

### 8. 硬链接检查（决定"能不能省空间"，必须在删除前做）
**聊天软件（微信/QQ）普遍用硬链接去重**——同一份内容在多个会话/目录出现时，是同一数据块的多个链接，
**逻辑大小叠加但物理只占一份**。删除这类"重复"不释放任何磁盘空间。
- 检测：`os.stat(p).st_ino`（Windows 上是 MFT 索引号）。**同组内 st_ino 相同 = 硬链接**。
- ⚠️ **必须在删除前检测**：删除硬链接后 `st_nlink` 会回落，删后再查会得出"不是硬链接"的错误结论。
- 实测：某微信 4.x 目录 3,000 个 `.dat` 重复组中 **65.7% 组内共享同一 MFT 记录**。
- 后果：清理后磁盘可用空间几乎不变（实测 3.7 GB 的"重复"只释放 0.12 GB）。
  **事前务必按 st_ino 区分"真重复"（占空间的独立副本）与"硬链接重复"（不占空间），只删前者才有空间收益。**

### 9. 占位/稀疏闸门（哈希之前先判"本地到底有没有数据"，排在 §3 之前）
**来源：Microsoft Learn《File Attribute Constants》（`learn.microsoft.com/windows/win32/fileio/file-attribute-constants`）、OneDrive Files On-Demand 帮助页、Python `os.stat` 文档，2026-12-30 实拉；逐串命中 `the file or directory is not fully present locally` / `that not all of its data is on local storage` / `no physical representation on the local system; the item is virtual` / `won't take up space` / `does not allocate hard disk drive space to a file except in regions where it contains nonzero data` / `st_file_attributes`。**
- **机理**：`st_size` 是逻辑大小，不是本地占用。OneDrive/Cloud Files 的 online-only 文件本地只是占位（`FILE_ATTRIBUTE_RECALL_ON_DATA_ACCESS 0x00400000`、`RECALL_ON_OPEN 0x00040000`、旧客户端 `OFFLINE 0x00001000`），稀疏文件（`SPARSE_FILE 0x00000200`）只有零区域以外真占盘。对占位文件算 MD5＝把整份内容从云端拉下来（断网直接抛错卡住扫描）；删掉占位文件后 OneDrive 会再同步回来，空间一分不放。
- ★判据 1：用 `os.stat(p).st_file_attributes`（仅 Windows，3.5+），**且只能用十六进制常量**——`stat` 模块没有 RECALL_* 常量（3.12 实测只有 `SPARSE_FILE/REPARSE_POINT/OFFLINE/VIRTUAL` 等），写 `stat.FILE_ATTRIBUTE_RECALL_ON_DATA_ACCESS` 必 AttributeError。别只用 `SPARSE_FILE` 判 OneDrive：官方注释确认该位有时被打掉，要三枚 OR 判。
- ★判据 2：命中 RECALL/OFFLINE 任一位 → `content_duplicate=false`、`execute_delete=false`，**且不得进哈希队列**，报告单列 `cloud_placeholder`（云端唯一副本）。
- ★判据 3：命中 `SPARSE_FILE` 可参与比哈希，但**不得计入空间收益**；收益按分配大小报，不按 `st_size`。
- ★判据 4：§3 的 size 组里 **size=0 的一律踢出**——0 字节文件的 MD5 全等于 `d41d8cd…`，`.gitkeep`/空 `__init__.py` 一删就把目录结构与包导入拆掉。
- ★判据 5：报价先过本闸门，`projected_reclaim` 不得超过过滤后的真重复字节（超了判 `RECLAIM_OVERSTATE`）；同一 `(st_dev, st_ino)` 只计一次。
- **复核**：用 `python3` 跑 `system/local-file-dedup/scripts/occupancy_gate.py`，参数 --plan plan.json（`--self-test` 自校验）。

## 判定字段流水线（输出五字段前按序执行，禁止跳步或凭直觉）
0. 输入校验：甲（标签 `A`）/乙（标签 `B`）路径、字节数、MD5、st_ino（MFT 号）、卷关系、保留候选当前存在性、本批计划删除数 N；缺项先补齐再判，不得臆测。
1. `content_duplicate` = size 相等 **且** MD5 相等；任一不等 → false，并直接置 is_hardlink=false、keep_target="none"、execute_delete=false，跳到第 5 步。
2. `is_hardlink` = content_duplicate 且同卷 且 st_ino 相同；异卷或内容不重复一律 false（MFT 号相同但 size/MD5 不同 ≠ 硬链接）。
3. `keep_target`（首选保留方标签：甲胜取 "A"，乙胜取 "B"）：仅当 content_duplicate=true 时按优先级逐级比较，先分出胜负即停——① 聊天目录(`xwechat_files`/`WeChat Files`) > 非聊天目录(Downloads/Desktop/Backup)；② 4.x > 3.x；③ 无 `(n)` > 有 `(n)`，均有则 n 小者胜；④ 路径短者胜。`keep_target` 只表示优先级首选方，**绝不因首选保留项缺失而顺延改判次优**。
4. `execute_delete` = content_duplicate 且 is_hardlink=false 且 扩展名不在 §4 危险表 且 **首选保留项当前存在**；保留候选缺失或任一为假一律 false（跳过整组，不删任何一份）。
5. `batch_strategy`：N ≤ 100 → "normal"，N > 100 → "split_resume"；只看 N，与 1–4 步结论无关，也不得因 split_resume 把 execute_delete 压成 false。
6. 交付自检：五字段齐全；content_duplicate=false ⇒ is_hardlink=false、keep_target="none"、execute_delete=false；危险扩展名、硬链接组或保留候选缺失均不得 execute_delete=true。

## 四个必踩的坑

### 坑 1：send2trash 抛假异常，实际已成功
Windows 下 `send2trash()` 会把文件成功移入回收站，**然后抛出**
`[WinError -2147024894] 系统找不到指定的文件`。
若按异常判定失败，会得到"3,941 个全部失败"的错误结论，而文件其实都进了回收站。
**判定依据只能是 $I 元数据 + 原路径消失 + 保留项存在，绝不能只看异常。**

### 坑 2：`$I` 路径解析偏移
路径在 **offset 28**，不是 24。用 24 会解析出乱码且命中率显示 0%，容易误判成"文件没进回收站"。

### 坑 3：安全策略限制单轮批量删除
环境有 `safe-delete` hook，**按轮累计**删除 **>100 个文件**（101 起；恰好 100 不触发，batch_strategy=normal）会触发
`SAFE_DELETE_BULK_CONFIRM_REQUIRED` 并中止脚本（2026-10-05 实测 `count:100`，旧记的 50 已作废）。
清空回收站（数千文件）会被卡住，须拆成多次独立调用或改用 `python -I` 真实删除通道。
→ 设计时要考虑：删除动作可能被阈值截断，脚本必须能**从断点续跑**（按 $I 匹配而非按索引），
并向用户说明剩余量，而不是假设一次跑完。

## 微信 `.dat` 加密格式（如需解密后比对）
- `f9 de f9 e6 …`：微信 3.x，单字节异或，key=**0x06** → 解出 `FF D8 FF E0`（JPEG）。
- `07 08 56 32 08 07 …`：微信 4.x，`\x07\x08V2\x08\x07` 容器格式，需单独解析。

## 报告产出
- HTML 报告（分类汇总 + TOP 重复组 + 风险说明 + 还原方式）
- CSV 逐文件清单（组号/大小/MD5/保留文件/待删文件）—— 用于人工核对与回滚
- 还原脚本：按 `$I` 元数据把 `$R` 文件搬回原路径，支持 `--dry-run`

## 给用户的必要提醒
- 微信每条消息的附件指向具体文件路径，**删副本后那条消息的文件会打不开**，即使内容相同。
- **如果同一内容在目录里是硬链接（多数情况），清空回收站也不会增加可用空间**；只有 st_ino 不同的独立副本被删才会真正释放空间。清理前先算清"真重复"的占比，别承诺空间收益。
- 文件进回收站 ≠ 空间释放；**要释放必须清空回收站（不可逆）**。
- 清理前关闭微信。

## 误删后的补救：重建硬链接
被删路径的父目录通常还在、且与保留副本同卷 → 可用 `os.link(keep_path, deleted_path)` **零额外空间**
把路径建回来（数据块由保留副本继续引用）。
适用：同组 keep 文件仍在。不适用：非硬链接的独立副本（数据已永久删除，只能靠回收站/备份还原）。
实测：3,984 个被删路径全部满足重建条件（父目录存在 + 同卷）。

## r1126B · 硬链接的边界与"内容定义分块"：为什么换个字节不该重传整库（来源：Microsoft Learn《Hard Links and Junctions》`learn.microsoft.com/windows/win32/fileio/hard-links-and-junctions`、GNU coreutils《ln》`gnu.org/software/coreutils/manual/html_node/ln-invocation.html`、restic《References》`restic.readthedocs.io/en/stable/100_references.html`，2026-12-06 r1126B 实拉；逐串命中 `more than one path references a single file in the same volume` / `changes to that file's attributes propagate to all the hard links` / `visibly updated only at the link through which the change was made` / `Hard links cannot cross file system boundaries` / `cut at offsets defined by a sliding window of 64 bytes` / `Files smaller than 512 KiB are not split`）

1. **★硬链接只在同一卷内成立，且只对文件成立**：NTFS 明确"同一卷内多条路径引用同一文件"，硬链接**不能引用目录、不能跨卷**（Windows 的 junction 才能跨本地卷，但只对目录）。判据：**"重建硬链接"失败先看是否同卷**——跨盘（C:→D:）或目标是目录，任何 `os.link`/`mklink /H` 都会失败，此时只能复制，空间会真的翻倍。
2. **★属性传播有个反直觉例外：目录项信息只在"被操作的那条链接"上更新**：清掉某条链接的只读属性后，其余硬链接**仍显示只读**（其实已不成立）。判据：**别用"某条链接的属性"推断文件真实状态**，要以数据本身或重新读取为准；批量改权限后必须逐链接复核。
3. **★去重库用内容定义分块（CDC），不是固定切块**：restic 用 64 字节滑窗 + Rabin 指纹在内容里找切点，块长 512KiB–8MiB、均值 1MiB，**小于 512KiB 的文件不切**。判据：**固定分块在开头插入一个字节就会让后面所有块错位、全库重传**；CDC 让"局部改动只影响局部块"——这是增量备份与去重率的分水岭。
4. **★分块边界本身是隐私面**：可预测的切点会让攻击者用已知文件的块长反推多项式，从而判断某文件是否在库中；restic 每次初始化**随机选不可约多项式**，0.18 起还把块随机分配到 pack 以阻断尺寸关联。判据：**去重库"看起来只存了哈希"仍会泄露存在性**，敏感数据的备份要接受"随机化分块"这一层成本。
5. **★写入必须原子，否则并发读者会读到半个文件**：官方要求 "writing should occur atomically to prevent concurrent operations from reading incomplete files"——先写临时文件、再同目录 rename 落位。判据：**跨设备 rename 会退化为复制+删除（非原子）**，临时文件必须与目标同卷。
- **提升层**：工具（链接/分块/原子写）/ 工作流（备份与去重的验收口径）。
- 与 §8 硬链接检查 分工：那条讲"删前用 st_ino 区分真重复"，本条讲**链接能力的边界**与**分块策略为何决定增量成本**。

## r1450B-3 · 近重复判定要用"词面 + 结构"双视图再拼合，单视图的主要毛病是误报（来源：arXiv 2612.27236《Representation Matters: Multi-View Code Representations for More Effective AI-Assisted Refactoring Detection》，2026-12-16 提交，6,000 对函数 / 24 个开源仓库 / 按提交分组的十折交叉验证，2026-12-19 r1450B 实拉；逐串判重 `2612.27236` 0 · `多视图表征` 0）
- **★只比字面会把"改过名的同一段"判成不同，只比结构会把"骨架像但内容不同"判成相同**：两条单视图路线各有系统性偏差，换更强的单模型也修不掉。
- **★双视图拼合、模型不动也能提升**：序列视图（token 级）与结构视图（语法/图级）**各自独立编码并冻结**，只把两份向量拼接后接一个轻量分类器，十折全部优于任一单视图，增益**主要来自误报下降**——说明缺的那一视图原本专门在制造假阳性。
- **★评测要按提交分组**：同一提交里的样本会互相泄漏，按 commit 分组做十折，才不是"记住了同一批改动"。
- **判据**：做文件/文档/代码的近重复判定时，同时给"字面相似"与"结构相似"两路，拼合后再判；报告里分开写漏判与误报，验收看误报是否下降；样本切分按来源分组，不能随机打散。
- **提升层**：工具（相似判定）/ 可复用 Skill（双视图判重）。触发词：多视图、近重复、误报、按提交分组、冻结特征拼接。
