# remote-desktop-access · 知识库镜像

> 本文件为 SKILL.md 中 `## rXXXX` 小节的镜像，供 `skill_gap_audit --kb-diff` 校验；SKILL.md 为准。

## r1346C-5 · 后台服务与桌面应用的生命周期要故意分离：别用"挂回父进程"或"扩大树杀"来修（来源：GitHub `NousResearch/hermes-agent`·`gateway/AGENTS.md`，SHA `e131239b9e9a8f43242c2375aa095f4b4b9f37b5`，2026-12-15 r1346C 经 GitHub MCP 实拉全文；逐串命中 `hermes serve (control plane, desktop-spawned child) dies with the app — by design` / `The messaging gateway (gateway run) SURVIVES the app: the serve backend's endpoints spawn it detached (start_new_session / DETACHED_PROCESS), so before-quit's SIGTERM never reaches it` / `The known breach is the Windows shim-unlock teardown (taskkill /T /F on venv-shim holders), which exists to let updates proceed` / `Do NOT "fix" gateway-dies-with-app by re-parenting the gateway under the backend, and do NOT "fix" update locks by widening the tree-kill`；全库 `start_new_session` 5（零散用法，无"生命周期故意分离"判据））

- **★"随 app 死"与"故意活着"要分开设计**：控制平面（由桌面应用拉起）随应用退出而退出；**消息网关这类长驻服务要 detached 启动**（新会话/独立进程组），应用退出时的 SIGTERM 就打不到它，机器人继续在线。
- **★不要用"挂回父进程"修"服务不该死"**：把长驻服务重新挂到会被杀的后端下面，等于把可用性交给窗口生命周期；也不要为了"让更新能过"就扩大树杀范围——那会连正在干活的子进程一起清掉。
- **★已知破口写成"有意的例外 + 替代修法"**：Windows 更新时解锁被占用的 venv（`taskkill /T /F`）是有意为之（让更新能进行），正确修法是"暂停更新/延后重启"，不是把树杀范围再放大。
- **★判据**：远程/后台场景"关掉窗口机器人就掉线" ⇒ 查启动方式（是否 detached），不查网络；"更新总失败" ⇒ 查锁持有者，不用更狠的杀。**提升层**：工具（进程生命周期）+ 工作流（长驻服务部署）。与 r1346B-3 分工：那条管一次终止的顺序，本条管**谁该被终止**。
