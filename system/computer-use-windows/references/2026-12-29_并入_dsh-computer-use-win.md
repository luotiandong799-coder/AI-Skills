# 插件并入移植记录：dsh-computer-use-win@0.7.3（2026-12-29 方法本地化）

来源：`~/.dsh/profiles/desktop/node_modules/dsh-computer-use-win/README.md` L193-289。
正文新增三节：执行确认四步循环 / 急停、人工接管安全模型 / 高危动作单独执行。

## 四步循环与四态（README L206-208 证据）

每步按 观察 → 定位 → 执行 → 确认 推进；网页与桌面统一返回四态结果 confirmed / unconfirmed / pending / rejected；交互工具支持 observeAfter 附带增量观察，配合 13 类内联 expectEffect 或 wait_for（含 url / network_idle / network_status）确认状态变化后再执行下一步。

## 急停与安全限制全文（README L239-248 证据）

- 急停：键鼠接管期间按 Esc 立即中止；物理角落急停 = 光标停靠屏幕左上角 500ms 阻断前台物理键鼠输入，移出自动恢复；physicalEscOnly（默认关）开启后忽略模拟 Esc——部分远程桌面用模拟输入，先设好其他停止快捷键再开。
- 登录/验证码不超时：登录、扫码、验证码等待不触发 90 秒工具超时，期间暂停截屏与页面读取；手动完成后点「我已完成，继续」或 /wincu resume，经只读核对后恢复写入。
- Full Access 下仍生效的限制：密码/OTP 人工盲接管（网页与桌面密码框、验证码框在派发前直接拦截转人工）；桌面高危 hardGate（拒绝 Ctrl+Alt+Delete 与 NTFS ADS 启动；对下载/临时目录可执行程序、管理宿主、Shift+Delete、未保存窗口 Alt+F4 与破坏性终端命令强制确认）；污点隔离、记忆审批与密钥外流拦截（CaMeL 跨源/多跳污点、同源机密流向公开页、batch.scopeEnvelope、受污染会话写入经验或工作流 WCU_MEMORY_WRITE_APPROVAL、密钥外流与桌面 OCR/终端粘贴劫持）；浏览器侧确认（扩展 0.2.0+ 权限审批、B 类 6 因子确认、调试栏点击取消后的持久锁不受完全权限豁免）。

## 高危动作与批处理（README L269-278 证据）

batch 一次 1–20 步（筛选再选中、切页签对比、等分析完再看结果）；expect 等控件就绪并读取当前值；target.within 区分不同区域同名按钮；中断后先看哪些步骤已完成；提交、发送、删除和支付请单独执行。

## 工作流/配方/经验（README L260-263；绑定插件运行时，不迁可执行项）

- 工作流：任务完成后生成不含输入明文的 v2 工作流草稿（自动关联 $artifact: 与参数槽位），核对后保存；回放仅对只读导航步启用受控自愈，写操作遇页面变化立即停步。
- 站点配方：内置 7 个纯 JSON 免登录只读配方（含 GitHub、arXiv，支持本地检查配置）。
- 操作经验：默认「说了才学」，保存脱敏经验，写入受记忆防火墙校验，多客户端按 WCU_HARNESS_ID 隔离。

## 不迁清单与理由（原生绑定）

- 25 个操作工具 windows_computer_use_* 与 26/12/1/自定义加载方案：插件 MCP 服务原生接口。
- $artifact: 文件桥（SHA-256/TOCTOU 校验、45 类可执行/宏后缀拒绝）、$snippet: 双向数据传递、同窗口批处理、按显示器 HDR DXGI FP16 截屏、Raw BGRA WinRT OCR、Set-of-Mark [1]..[60]、像素坐标标尺网格 grid:"coords"：插件执行层实现能力。
- 浏览器扩展三档权限、跨会话标签借用（≤20）、DSH 专用浏览器、WebDriver BiDi：插件浏览器通道。
- 后台隐藏桌面执行、虚拟机（Hyper-V/WSB/VirtualBox/WinRM）、多格式剪贴板还原与 6 类中文输入法避让：宿主运行时特性。
- 设置页/连接诊断/离线 HTML 回合报告：插件 UI 面。
- 四步纪律与安全模型的执行载体在本技能就是 §一工具选择 + §四等待与验证两条既有节。

