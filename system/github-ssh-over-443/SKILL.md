---
name: github-ssh-over-443
description: 用 SSH over 443（ssh.github.com:443）绕过 TLS SNI 阻断并诊断网络被封 vs 认证失败。适用：GitHub 连不上、git push 超时或 raw/HTTPS 阻断。不适用：网络畅通时的正常 gh CLI 操作（转 github）或本地 .git 损坏（转 git-repo-recovery）。
version: 1.2.2
module: OI
modules: OI,SI
---

# github-ssh-over-443（GitHub 访问被打断时的直连解法）

来源：2026-09-10 实测（用户环境：Windows，github.com 的 HTTPS 长期超时，一直在用 VPN 推代码）。

## 诊断：先分清是"被封"还是"没认证"
两条命令，30 秒出结论：
```bash
# 1. HTTPS 路径
timeout 20 curl -sS -o /dev/null -w "HTTPS: %{http_code} %{time_total}s\n" --max-time 15 https://github.com

# 2. SSH 路径（无 key 也会走到认证阶段，那就是通了）
timeout 20 ssh -T -o BatchMode=yes git@github.com 2>&1 | tail -1
```
判读：
- HTTPS 超时/HTTP 000，SSH 返回 `Permission denied (publickey)` → **网络通，只是没配密钥** → 按下面做即可
- SSH 返回 `Connection timed out` → SSH 也被阻断，才需要用 VPN
- 两边都超时 → 真·断网或被全面封锁

**关键**：`Permission denied (publickey)` 是好消息，不是失败。它意味着 TCP 连上、SSH 握手完成、服务器只是不认识你。

## 为什么 SSH 能过、HTTPS 不能
封锁基于 **TLS SNI 检测**：HTTPS 握手时客户端明文发送要访问的域名（SNI），检测器看到 `github.com` 就阻断。SSH 协议不是 TLS、不发送 SNI，检测器认不出它在连谁，因此放行。
实测（09-10）：443 HTTPS 超时 ❌；22 SSH ✅；`ssh.github.com:443` ✅（3/3）。

## 解决（一次性配置，约 1 分钟）
1. **生成密钥**（无 passphrase 才能无人值守推送）：
   ```bash
   ssh-keygen -t ed25519 -C "备注名" -f ~/.ssh/id_ed25519 -N ""
   ```
2. **写 `~/.ssh/config`**，让 github.com 自动走 443（22 端口可能被单独封）：
   ```
   Host github.com
     HostName ssh.github.com
     Port 443
     User git
     IdentityFile ~/.ssh/id_ed25519
     IdentitiesOnly yes
   ```
3. **把公钥加到 GitHub**（唯一需要人工的一步）：`cat ~/.ssh/id_ed25519.pub`，粘贴到 https://github.com/settings/ssh/new
4. **改 remote**：
   ```bash
   git remote set-url origin git@github.com:<用户名>/<仓库>.git
   ```
5. **验证**：`ssh -T git@github.com` 应返回 `Hi <用户名>! You've successfully authenticated`；随后 `git push` 应一次成功。

## 首次连接闸门：键是 `[ssh.github.com]:443`，先核指纹再 push

来源：GitHub 443 页「The hostname for port 443 is ssh.github.com, not github.com.」；官方 Ed25519 指纹 `SHA256:+DiY3wvvV6TuJJhbpZisF/zLDA0zPMSvHdkr4UvCOqU`。

- **机理**：ssh 按「实连主机+端口」查 known_hosts，非 22 端口键写 `[host]:port`；config 换 HostName 后 `github.com` 的旧条目对它失效——新机器空 known_hosts 跑第 5 步必报 `Host key verification failed`（认证前就断，输出里没有 `Permission denied`），别判成被封。
- **★修法**：`ssh-keyscan -p 443 ssh.github.com` 预置，再 `ssh-keygen -lf` 与 `https://api.github.com/meta` 的 `ssh_keys` 同算法比对；任一不符即停 `HOSTKEY_MISMATCH`，不写 known_hosts、不 push。keyscan 只免首连交互，不验真。
- **★通过判据**：`ssh -T git@github.com`（走 config）出 `Hi <用户名>!` 才算通；出 `Permission denied (publickey)` ＝闸门已过、只差公钥。
- **复核**：`scripts/ssh443_gate.py` 吃 plan.json（config/known_hosts/指纹/诊断），一次判键名、端口、指纹、判读。

## 取仓库文件内容：走 API，不要直连 raw
实测（2026-09-14）：**`raw.githubusercontent.com` 与 `github.com` 网页同样被墙（HTTP 000）**，但 **`api.github.com` 可直连（200）**。所以"读仓库里的文件"这件事不该走 raw，也不该被迫开 VPN：

```bash
# 单文件原文（Accept 头决定返回 raw 还是 base64 JSON）
curl -s -H "Accept: application/vnd.github.raw" \
  "https://api.github.com/repos/<owner>/<repo>/contents/<path>"
```

- **列目录 / 全树**：`https://api.github.com/repos/<o>/<r>/git/trees/<ref>?recursive=1`
- **最近提交（增量监控）**：`https://api.github.com/repos/<o>/<r>/commits?per_page=10`（配 `| python -c` 一屏出 date/sha/message）
- **批量核多个仓库**：一次 for 循环打 `/repos/<o>/<r>/commits?per_page=1`，比逐站 WebFetch 省时省 token
- 未认证配额 60 次/小时（按 IP）；本类"每轮几条"的用量够用，撞限再考虑 token。

## 注意
- **HTTPS + token 方案无效**：token 也要走被阻断的 443 TLS 通道，绕不过去。
- **SSH 仍可能被间歇阻断**：不是绝对保险。真断了再上 VPN。
- **passphrase**：设了更安全，但无人值守推送会失败；要自动化就别设，代价是能碰这台机器的人就能推送。
- **私钥绝不入仓**：`.gitignore` 加 `.ssh/`、`id_ed25519*`；只外传 `.pub` 公钥。
- **切换前先确认没有其他 remote 依赖 HTTPS**：`git remote -v` 全看一眼。

## 反模式
- 一直重试 HTTPS → 封的是协议特征，重试一万次也不会通，纯浪费时间
- 为 push 反复启停 VPN → 多数情况 SSH 直连就够；本类 VPN 常只能起进程、无法自动建隧道
- 把私钥或含密钥的 config 提交进仓库
- 把"本地 .git 损坏"误判成"网络被封" → 前者重试/换协议都无效，要先看 `.git/refs` 与 `objects/pack` 是否完好，走 `git-repo-recovery`

## 相邻技能分工
| 场景 | 走哪个 |
|---|---|
| 连不上 GitHub / push 超时 / 被墙 | **本技能**（SSH over 443 + API 取内容） |
| 本地 `.git` 损毁（`not a git repository`、pack/refs 丢失） | `git-repo-recovery` |
| 修复后独立验证是否真的生效 | `wb-artifact-verification` |
