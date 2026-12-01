# r849A SI · SSRF云元数据

> 学习轮 r849A（遍1）· 2026-12-01 · 一手实拉存档

## r849A · SSRF 打云元数据：IMDSv2 只挡简单 GET，真正防线是出站过滤

**独点1** SSRF=服务器按用户输入发起未授权请求，头号目标是云元数据 169.254.169.254(AWS/Azure)、metadata.google.internal(GCP)；经典杀链=找取 URL 的功能(webhook/PDF-from-URL/link preview/import-from-URL)→指向元数据端点→拿 IAM 临时凭证→横向。Capital One 事件=SSRF+过宽 IAM 变灾难。

**独点2** 绕过谱系=IP 编码(十进制 2130706433=127.0.0.1、八进制 0177.0.0.1、IPv6 [::1]、IPv6-mapped)、协议切换(file:///gopher:///dict://，gopher 可构造 raw TCP 打 Redis/SMTP/Memcached)、DNS rebinding(校验时公网 IP、实际请求时内网 IP)、开放重定向(允许列表只验首 URL、跟随重定向到元数据)。盲 SSRF 用 OOB(Burp Collaborator/interactsh/webhook.site)、DNS 查询、时序差确认。

**独点3** IMDSv2(PUT 取 token + GET 带 X-aws-ec2-metadata-token，TTL 600s、PUT 带 X-Forwarded-For 被拒、响应 hop limit=1)只阻断简单 GET-based SSRF——若 SSRF 上下文支持任意方法(可 PUT 的 webhook 测试)，攻击者可自行走完 token 流程；真正防线是网络层出站过滤(应用服务器不得访问 169.254.169.254，无论方法/头)+最小权限 IAM+重定向后重解析校验。2026 新入口=AI Agent/MCP 工具调用(LLMGateway CVE-2026-108719 盲 SSRF)。边界：三家云默认都不开保护、需显式配置。

**来源与判非**：AWS re:Invent SEC310 PDF（IMDSv2 机制原文）+ gecko.security SSRF 完整指南（绕过/OOB/三层防御）+ ringsafe.in SSRF 2026 + cn-sec.com 2026 真相（WebSearch 2026-12-01 全文逐字）。与 §r832A 会话固定/§r789C BOLA/§r804C 请求走私分工（本条管"服务端代发请求打到内网/元数据"）。豆包自留地 WB 0 落地。
