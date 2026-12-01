import io
p='engineering/wb-execute-discipline/SKILL.md'
s=io.open(p,encoding='utf-8').read()
assert s.count('version: 3.991.0')==1
s=s.replace('version: 3.991.0','version: 3.992.0')
sec='''
## r1026C · Webhook 的 Content-Type 能力矩阵 · 必填缺失即丢事件 · 响应码只能自定义 2xx/3xx（来源：docs.dify.ai `nodes/trigger/webhook-trigger.md` 8,851B / `525ffeb60390`、`nodes/trigger/schedule-trigger.md` 4,606B / `bca8e2143a41`，2026-12-02 r1026C 轮实拉；逐串命中 `The content-type determines which data types can be extracted` / `your workflow will not be triggered` / `Supports any status code in the range [200, 399]` / `will be automatically converted to JSON` / `This puts the trigger into a listening state`；与 r1022A 分工——那条管 cron 的日/周或语义，本条管 HTTP 入口的解析与拒绝面）

- **★Content-Type 不是格式说明，是"能抽哪些类型"的能力上限**：官方矩阵——`application/json` 可抽 String/Number/Boolean/Object/Array[String]/Array[Number]/Array[Boolean]/Array[Object]（**File 与 Array[File] 不可**）；`application/x-www-form-urlencoded` **不能抽 Object / Array[Object] / File**；只有 `multipart/form-data` 能抽 **File / Array[File]**；`text/plain` **只能抽 String**（连数组都不行）。→ 判据：**"参数抽出来是空的"先看 Content-Type 而不是映射**——对方发 JSON 你按 form 配，Object 直接消失；要传文件只能走 multipart；把上游改成 `text/plain` 调试会把所有结构化字段降级成一个字符串。另两条同名规则一起记：**Header 参数永远按 String 处理（没有 Data Type 可选）**，且变量名里的连字符会被自动转成下划线（`X-Trace-Id` → `X_Trace_Id`），下游按原名引用必然取不到。
- **★必填参数缺失是"事件被丢弃"，不是"执行报错"**：原文 `If any required parameter is missing from an incoming request, your workflow will not be triggered`——**没有触发、没有执行记录、没有错误日志**，上游看到的是它自己发成功了。响应侧同样是硬边界：自定义状态码**只允许 [200, 399]**，`400 / 404 / 413 / 500` 由系统定义**不可改**；自定义响应体只支持 JSON 或纯文本，**非 JSON 会被自动包成 `{"message": "..."}`**（`OK` → `{"message":"OK"}`）。→ 判据：**"上游说发了、这边没跑"要查必填项与 content-type，别查执行历史**；想让对方按业务码重试，200–399 之外的语义给不了，要在响应体里自己编码；对接方按 `message` 字段解析会被这层包装坑到。另：**测试未发布触发器必须先 `Run this step` 让它进入监听态**，否则外部请求根本不进日志。
- **提升层**：工具（Webhook 参数抽取、响应契约）/ 工作流（入口契约与上游对齐、丢事件排查顺序）。触发词：Content-Type 能力矩阵、json 抽 Object、urlencoded 抽不到 Object、只有 multipart 能传 File、text/plain 只有 String、header 永远 String、连字符转下划线、required 缺失不触发、事件静默丢弃、状态码 200 到 399、400 404 413 500 不可改、非 JSON 包成 message、Run this step 监听态。
'''
s=s.rstrip()+'\n'+sec
io.open(p,'w',encoding='utf-8').write(s)

p2='engineering/ei-reliability/SKILL.md'
t=io.open(p2,encoding='utf-8').read()
assert t.count('version: 2.73.0')==1
t=t.replace('version: 2.73.0','version: 2.74.0')
sec2='''
## r1026C · 执行数据脱敏是两级开关且只遮 I/O：生产与手动分开设、instance 可强制（来源：docs.n8n.io `build/manage-workflows/configure-workflow-settings.md` 6,762B / `cdf72eb4256c`，2026-12-02 r1026C 轮实拉；逐串命中 `Redact production execution data` / `Redact manual execution data` / `hides the input and output data of each node and replaces it with a redacted indicator` / `enforces data redaction instance-wide`；全库 `Redact production` 0 命中）

- **★脱敏按"执行来源"分两个开关，不是一刀切**：`Redact production execution data` 管非手动触发的生产执行，`Redact manual execution data` 管编辑器里手动跑的执行；设为 `Redact` 时**只把每个节点的 input/output 换成脱敏标记，执行记录、节点状态、耗时等元数据仍保留**；实例管理员还能 instance-wide 强制，覆盖单个工作流的设置。→ 判据：**"脱敏了还能不能排障"取决于遮的是哪一层**——遮 I/O 保留结构，能看"哪一步失败、跑了多久"，看不到"传了什么"，这正是合规与可观测的折中点；只开生产不开手动=编辑器里仍能看到真实数据，演示/共享屏幕时是漏点；以为开了脱敏就"数据不落库"是误判，落的是元数据。
- **提升层**：工具（执行数据保留策略）/ 工作流（合规与排障的取舍、演示环境的漏点检查）。触发词：Redact production、Redact manual、只遮 I/O、保留元数据、instance-wide 强制、脱敏不等于不落库、编辑器漏点、排障可见性。
'''
t=t.rstrip()+'\n'+sec2
io.open(p2,'w',encoding='utf-8').write(t)
print('ok')
