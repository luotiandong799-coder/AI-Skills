---
name: wechat-send
description: 发送文本、图片、文件到微信联系人或群聊并验证送达。三通道：自动化结果推送走 WorkBuddy Claw 机器人，手动交互走 windows-mcp 键盘流，桌面批量兜底走 pywinauto。适用：发微信、微信推送、给某人发微信、给好友发消息、给群聊发图片文件、微信发送、通过微信发给、打开微信发消息。不适用：回什么内容与按谁风格回（转 smart-message-autoreply）；微信以外桌面应用驱动（转 computer-use-windows）。
version: 1.0.2
agent_created: true
module: OI
modules: OI,PI
---

# 微信发送（wechat-send）

**一句直答：向微信联系人或群聊发送文本、图片、文件时，按「① Claw 机器人推送（自动化结果推送首选）→ ② windows-mcp 手动交互（手动通道首选）→ ③ pywinauto 桌面自动化（后备兜底）」三通道路由先选通道再执行；发送后一律用「输入框已清空 且 绿色气泡出现在会话记录里」双判据截图验证送达，缺一不算成功。**

## 三通道路由表（先选通道，再动手）

| 场景 | 通道 | 载体 |
|---|---|---|
| 自动化结果 / 每日提醒 / 任务回传推给用户自己，无需挑联系人，且 WorkBuddy（Claw bot）保持连接轮询 | ① Claw 机器人推送 | scripts/send_wx.py |
| 手动驱动微信电脑版：给指定联系人 / 群聊发文本、读未读、截图核验 | ② windows-mcp 交互 | references/windows-mcp-channel.md |
| windows-mcp 不在场 / 不可用，仍需桌面端发文本 / 图片 / 文件，或一条命令批量发多个群 | ③ pywinauto 自动化 | scripts/wechat_send.py |

## 边界与相邻路由（不抢别的技能的活）

| 问题 | 归属 |
|---|---|
| 这条消息该不该回、按哪个联系人的风格回、如何复盘学经验（消息大脑） | smart-message-autoreply（独立技能，本技能只送不答） |
| 微信以外的 GUI 应用（QQ 等）驱动、控件识别与坐标引擎 | computer-use-windows 引擎部分 |
| 企业微信 / 邮件推送 | 各自技能（wecom / agent-mail） |

## 通道一：Claw 机器人推送（自动化结果推送首选）

合并自 workbuddy-claw-wechat-send v1.0.2；本节各条的〔〕标注为该源文件相对路径加源行号。

- 凭证复用 settings.json，不另申请微信 API 凭证：读 ~/.workbuddy/settings.json 的 claw.users.UID.channels.weixinClawBot 三字段 botToken / userId（收件人）/ baseUrl（默认 https://ilinkai.weixin.qq.com）。〔system/workbuddy-claw-wechat-send/SKILL.md:31-33〕
- 请求：POST 到 baseUrl 加 /ilink/bot/sendmessage；headers 为 Content-Type application/json、AuthorizationType ilink_bot_token、X-WECHAT-UIN 随机 32 位整数 base64、Authorization Bearer 加 botToken、Content-Length 等于 body 字节数。〔system/workbuddy-claw-wechat-send/SKILL.md:32-40〕
- body：msg 含 from_user_id 空串 / to_user_id 收件人 / client_id 形如 cbc-毫秒时间戳-6位hex / message_type 2 / message_state 2 / item_list 数组含一个 type 1 的 text_item.text 消息正文；base_info.channel_version 为 cbc-1.0.0。〔system/workbuddy-claw-wechat-send/SKILL.md:41-52〕
- 成功判据：响应含 message_id；ret 非 0 或 errcode 非 0 即失败（看 errmsg）。〔system/workbuddy-claw-wechat-send/SKILL.md:53-55〕
- 执行：python scripts/send_wx.py 「消息内容」（脚本自动读凭证并发送）。〔system/workbuddy-claw-wechat-send/SKILL.md:60-63〕

### 通道一送达契约（可执行：禁拿脚本退出当已送达）

- send_wx.py 对 getupdates 和 sendmessage 都解析 JSON：HTTP 200 但 ret / errcode 非 0 一律抛 SendError 算投递失败，不是成功；sendmessage 响应还必须含非空 message_id，缺 message_id 即使 ret=0/errcode=0 也抛 SendError 并 exit 2，禁止报 Delivered。〔system/workbuddy-claw-wechat-send/SKILL.md:53-55,68-70; scripts/send_wx.py:50-88〕
- errcode:-14 / ret:-2（session timeout / prepare failed）：重跑 getupdates 热身，用全新 client_id 重试 sendmessage 恰一次；不循环超过一次重试。〔system/workbuddy-claw-wechat-send/SKILL.md:71-73〕
- 退出码：0 等于 API 接受（ret=0 且 errcode=0）；1 等于参数错或凭证缺失；2 等于 API 拒绝 / 会话过期 / 网络或 JSON 错。自动化必须把 exit 2 映射为 Not delivered（绝不是 Delivered）；四态配送状态约定见 automation-delivery-contract。〔system/workbuddy-claw-wechat-send/SKILL.md:74-77〕
- 会话热身（关键）：sendmessage 只在 bot 有活跃服务端会话时被接受，该会话只在 getupdates 轮询或收到入站消息后短暂存在；脱离轮询直接 sendmessage 会返回 errcode:-14 session timeout（带 AuthorizationType header 时是 ret:-2 prepare failed）。永远先 getupdates 再 sendmessage；send_wx.py 的 send() 已自动调用 warmup()。实操含义：只有 Claw 应用保持连接轮询（或用户刚发过消息）时推送才可靠；冷 bot 需要一次入站消息或热身轮询。〔system/workbuddy-claw-wechat-send/SKILL.md:86-95〕
- 其他坑：token 含 @ 和 : 两个字符时要原样当 Bearer 用、不额外编码；item_list 里文本 type=1、外层 message_type 和 message_state=2；context_token 可省略（桌面端机器人发起推送不带）；通道被禁用或 token 失效时 API 返回非 0，脚本 stderr 打 API_ERR 并 exit 2。〔system/workbuddy-claw-wechat-send/SKILL.md:80-84〕
- 脚本锚点：load_creds() 遇 $wbEncrypted 加密 token 直接报错退出（加密后无法裸发 Bearer）；warmup() 尽力而为，失败打 WARMUP_WARN 并返回 False、仍尝试发一次；CLI 无参数 exit 1、SendError exit 2。〔system/workbuddy-claw-wechat-send/scripts/send_wx.py:27-46, 86-106, 138-146〕
- 自测：python scripts/send_wx.py --selftest 跑 7 个离线送达契约测试（非零 ret 等于失败 / -14 超时热身重试恰一次 / 热身失败仍尝试发送 / 加密 token 快速失败 / CLI exit 2 / CLI exit 0 / 缺 message_id 即使 ret=0 也 exit 2），前六个移自原 workbuddy-claw-wechat-send 的 test_send_wx.py，第七个为合并后补验真。
- 自测补充（2027-01-02）：CLI 前置校验、USERPROFILE 路径解析与凭证文件缺失/损坏的可读报错见文末回归节与 scripts/test_send_wx_cli.py。

## 通道二：windows-mcp 手动交互（手动通道首选）

合并自 win-native-app-automation v1.3.2；执行细节全部下沉 references/windows-mcp-channel.md（含探活自检、六步标准流程、事故五教训、哨兵三级发送校验、绿色发送按钮颜色识别、前置窗口 P/Invoke 原码、登录复用两通道、降级通道表、收尾与验收清单），此处只留路由级铁律：

- 载体工具为 windows-mcp 驱动微信电脑版：看屏 Snapshot(use_vision=true)、中文必须剪贴板注入 Set-Clipboard 加 Ctrl+V（Type 工具对中文「报 Typed 但没进框」，别信返回）、发送优先键盘 Enter 不要靠找发送按钮坐标。〔system/win-native-app-automation/SKILL.md:39-50〕
- 本机铁律：本机微信发送键配置为 Ctrl+Enter，裸 Enter 只换行——「卡在最后一步发不出」的真正原因。〔system/win-native-app-automation/SKILL.md:96〕
- 绝不盲发 Enter：焦点不在输入框时 Enter 会落到「视频通话」按钮直接拨打（曾有真实误拨两次通话的事故）。顺序永远是：鼠标点进输入框 → 截图确认文字在框内 → 才发发送键。〔system/win-native-app-automation/SKILL.md:62-64〕
- 通道不在场时的替代：ToolSearch 查 mcp__windows-mcp__ 工具为空且 DeferExecuteTool 报 not found，即本会话未接线 → 直接切内置 PowerShell 工具跑同一批 .ps1。〔system/win-native-app-automation/SKILL.md:165-167〕

## 通道三：pywinauto 桌面自动化（后备兜底）

合并自 wechat-desktop-claw-automatic-control v1.1.2；本节各条的〔〕标注均为该源文件相对路径加源行号。

- 何时用：windows-mcp 不在场 / 不可用，仍需桌面端给联系人发文本、图片、文件，或多群多图批量发。依赖：pip install pywinauto pyperclip pillow pywin32（Python 3.7+）。〔system/wechat-desktop-claw-automatic-control/SKILL.md:50-61〕
- 微信路径：默认 C:\Program Files (x86)\Tencent\WeChat\WeChat.exe；常见安装也可能在 D:\Tencent\WeiXin\WeiXin.exe（注意拼写是 WeiXin 不是 WeChat）；改 scripts/wechat_send.py 的 WECHAT_PATH 变量适配。本机实测装于 D:\Weixin\Weixin.exe（正斜杠亦可，见 system/win-native-app-automation/references/knowledge-base.md:13）。〔system/wechat-desktop-claw-automatic-control/SKILL.md:63-69〕
- 单发命令（参数可叠加）：文本 --contact 「好友昵称」 --message 「消息」；长文本 --message-file 「report.txt」；图片 --image 「C:\path\to\image.png」；文件 --file 「C:\path\to\file.pdf」；仅启动微信 --launch-only。〔system/wechat-desktop-claw-automatic-control/SKILL.md:76-89〕
- 被其他技能调用：subprocess.run(['python', 'scripts/wechat_send.py', '--contact', '好友昵称', '--message', '内容'])。〔system/wechat-desktop-claw-automatic-control/SKILL.md:96-103〕
- 多群多图必用批次模式（一条命令一个进程，杜绝多次调用之间误关微信）：python scripts/wechat_send.py --manifest send_plan.json；manifest 字段 contact（必填）/ message / message_file / images（数组）/ files（数组）；整个批次单进程顺序完成、微信全程不关；结尾输出 [RESULT] total=N ok=M fail=K 供 Agent 解析。〔system/wechat-desktop-claw-automatic-control/SKILL.md:113-137〕
- 批次示例（原文重建式）：群聊A 发文本加 images 一张、群聊B 发文本加 images 一张，两条各为一个数组元素（原示例 system/wechat-desktop-claw-automatic-control/SKILL.md:120-135）。
- 校验用截图别关窗：追加 --screenshot 加存图路径，把微信窗口存成 PNG（不关闭微信）；每组发送打 [SENT_OK] / [SENT_FAIL] 标记，Agent 直接读图核验。〔system/wechat-desktop-claw-automatic-control/SKILL.md:139-146〕
- 脚本与 Agent 都绝不关闭微信：任何路径都不退出微信进程；Agent 批次任务中严禁主动关 / 最小化微信——微信的 × 按钮和 Alt+F4 默认只是最小化到系统托盘、不是真退出，关了反会把下一次操作卡死。〔system/wechat-desktop-claw-automatic-control/SKILL.md:110-111〕
- 托盘自动恢复：微信被收进托盘时 launch_wechat() 按标题匹配隐藏窗口连接，get_main_window() ShowWindow(SW_RESTORE) 加置前台还原；批次每组操作前 ensure_window() 确认窗口在前台。〔system/wechat-desktop-claw-automatic-control/SKILL.md:148-149〕
- 窗口连接：pywinauto uia 后端，窗口标题必须为中文「微信」（不是 WeChat）。〔system/wechat-desktop-claw-automatic-control/SKILL.md:155-159〕
- 中文输入：一律剪贴板加 Ctrl+V（pyperclip.copy(text) 后 send_keys 发 Ctrl+V），避免直接键入中文的编码问题。〔system/wechat-desktop-claw-automatic-control/SKILL.md:164-168〕
- 图片：转 BMP 去掉前 14 字节文件头取 DIB 数据，写入剪贴板 CF_DIB，聊天框 Ctrl+V 粘贴即发送。〔system/wechat-desktop-claw-automatic-control/SKILL.md:171-177〕
- 快捷键：发送消息 Enter（微信默认设置）；打开搜索 Ctrl+F；打开文件选择 Ctrl+Alt+F（发送文件用它弹框再粘路径）。〔system/wechat-desktop-claw-automatic-control/SKILL.md:180-184〕
- 限制：联系人名称必须精确匹配搜索结果第一名；登录状态通常自动、偶尔扫码（脚本会提示）；依赖微信 Windows 版 UI 结构、版本更新可能失效；本技能只发不读消息内容。〔system/wechat-desktop-claw-automatic-control/SKILL.md:186-192〕
- 源码许可：Apache-2.0（作者 微光浮影，出处 https://skillhub.cn/skills/wechat-desktop-claw-automatic-control）。〔system/wechat-desktop-claw-automatic-control/README.md:3〕

## 发送后验证与收尾验收清单（三通道收口）

- 前台窗口确实是目标应用（GetForegroundWindow 核对句柄；每次发键盘事件前重新校验）。〔system/win-native-app-automation/SKILL.md:157-160〕
- 目标会话 / 联系人正确（不可逆动作前截图读标题、佐证第一条聊天记录时间戳）。〔system/win-native-app-automation/SKILL.md:43〕
- 文案确在输入框内（截图）。〔system/win-native-app-automation/SKILL.md:44〕
- 已发送 = 输入框清空 且 绿色气泡出现在记录里，二者缺一不算成功。〔system/win-native-app-automation/SKILL.md:49-50〕
- 通道一闭环看 exit 0 且响应含 message_id；通道三看 [RESULT] 的 fail=0 加 --screenshot 截图复核；通道二看窗口截图双判据。〔system/workbuddy-claw-wechat-send/SKILL.md:74-77; system/wechat-desktop-claw-automatic-control/SKILL.md:143-146〕
- 交付后清本次产生的临时截图 / 脚本（回收站可恢复），只删自己本次创建的、先列清单。〔system/win-native-app-automation/SKILL.md:148-154〕

## 来源与许可

- 本技能由三个同功能位技能合并：system/workbuddy-claw-wechat-send v1.0.2、system/wechat-desktop-claw-automatic-control v1.1.2、system/win-native-app-automation v1.3.2（只取微信发送与应用交互通道；引擎路由与控件识别部分仍归 computer-use-windows）。
- 通道三 scripts/wechat_send.py 源自 SkillHub 开源技能，Apache-2.0，作者 微光浮影；其余内容为本地 agent_created。

## 2027-01-02 回归 · CLI 用法错必须在发请求前拒掉，凭证路径不靠 %USERPROFILE% 平台展开（send_wx.py）

- 根因：旧版 CLI 只取 sys.argv[1]，`--contact`/`--help` 等未知选项、多余参数与空串都会被当消息原文真发给 Claw 机器人并 exit 0（把通道三的参数语法误用到通道一，用户会收到字面量 `--contact`）；SETTINGS_PATH 用 os.path.expandvars("%USERPROFILE%/...")，该 %VAR% 语法只在 Windows 展开，非 Windows 主机上 `--selftest` 的 3 个 CLI 子进程用例因 FileNotFoundError 失败，且会忽略 USERPROFILE 覆盖、按 cwd 相对路径读到别的 settings.json；settings.json 缺失/坏 JSON 只抛原始 traceback，未按「1 = 参数错或凭证缺失」给可读错误。
- 硬规则：① 发请求前校验 argv——只接受恰好 1 条非空消息，或 `--selftest`（不得带额外参数）；未知选项（含 --contact、--help、-h）、多余参数、空串/纯空白一律 stderr 打用法并 exit 1，且不得触发 getupdates/sendmessage；以横线开头的消息必须用 `--` 分隔符传（`send_wx.py -- "-5度提醒"`）。② 凭证路径读 os.environ["USERPROFILE"]，缺省回退 os.path.expanduser("~")，禁止依赖 `%VAR%` 的平台展开。③ settings.json 缺失、不可读、非 JSON、非对象、结构或字段非法（enabled 但 botToken/userId/baseUrl 不可用）→ 可读错误 + exit 1，不打印 traceback。④ exit 2 仍只用于 API 拒绝/网络错/响应 JSON 错/缺 message_id 等投递失败。
- 验证（仓库根目录）：

```bash
python3 system/wechat-send/scripts/send_wx.py --selftest
python3 system/wechat-send/scripts/test_send_wx_cli.py
```
