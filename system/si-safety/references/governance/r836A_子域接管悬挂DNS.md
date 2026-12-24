# r836A · 子域接管（Subdomain takeover / dangling DNS）

> SI · 2026-11-30 实拉 · 2 独立域官方一手全文交叉 · 全库 0 机制专节，按「增＝加厚现有」0 新建。
> 一手：OWASP WSTG v4.2 WSTG-CONF-10《Test for Subdomain Takeover》（WebFetch 200 全文逐字）· AWS Security Blog《Threat tactic spotlight: Subdomain takeover》2026-06-16（WebFetch 200 全文逐字）。

## 独点1：根因是两个条件同时成立，不是「有人黑进 DNS」

OWASP 原文两条件：①「The victim's external DNS server subdomain record is configured to point to a non-existing or non-active resource/external service/endpoint」（XaaS 与公有云放大目标面）；②「The service provider hosting the resource/external service/endpoint does not handle subdomain ownership verification properly」。可命中 `A`、`CNAME`、`MX`、`NS`、`TXT` 等记录；`NS` 接管虽少见但影响最大——「a successful attack could result in full control over the whole DNS zone and the victim's domain」。

两类典型成因：GitHub 场景——迁移仓库后忘了删 `coderepo.victim.com` 的 DNS 记录，攻击者用自己 GitHub 账号经 GitHub Pages 认领；过期域名场景——`www.victim.com` CNAME 指向 `victimotherdomain.com`，后者过期被他人注册，CNAME 不删则对方在记录存续期完全控制 `www.victim.com`。后果含恶意内容、钓鱼、窃取会话 cookie 与凭据。AWS 明示这不是 AWS 服务漏洞：「The subdomain takeover tactic does not leverage vulnerabilities of AWS services. It exploits a dangling DNS record to redirect traffic to attacker-controlled resource」，MITRE ATT&CK 归 T1584.001（Compromise Infrastructure – Domains）。

## 独点2：检出不能靠「DNS 能不能解析」——成功解析也可能是别人的资源

AWS 原文：「a common approach is to check whether a CNAME resolves to a valid endpoint. However, this method has a critical flaw: if an attacker has already claimed the resource, DNS resolution will succeed – to their resource, not yours. You would have no indication that you don't own what's responding.」正确姿势是查自有账号的资源清单（AWS Config recorded configuration items），验证目标资源是否**存在于自己账户**，因此即便已被接管也能识别 dangling CNAME。

适用范围与盲区：需先开启 Config recorder；识别模式为 S3 `*.s3.amazonaws.com` / `*.s3-website-<region>.amazonaws.com`、CloudFront `*.cloudfront.net`、Elastic Beanstalk `*.elasticbeanstalk.com`；跨账号共享资源要用 organization-level Config Aggregator 且给 Lambda `config:SelectAggregateResourceConfig`，否则 A 账号 CNAME 指向 B 账号合法资源会误报 NON_COMPLIANT；「CNAME records pointing to external third-party services are outside the scope of this detection mechanism」。AWS 补充：S3 全局桶名可被任意账号认领（2026-03 起 account regional namespace 的桶不受影响）；CloudFront 域名由 AWS 分配不可自选但删后可能分配给他人；VPC / EC2 / private hosted zone 不可被认领故不适用。

OWASP 黑盒路径：枚举 DNS 服务器与资源记录（字典爆破 / OSINT / `dnsrecon`），`dig` 见 `NXDOMAIN`、`SERVFAIL`、`REFUSED`、`no servers could be reached.` 即需深查；`dig CNAME` 判 NXDOMAIN，`whois <A 记录 IP> | grep OrgName` 判服务商，HTTP GET 返回「404 - File not found」是 GitHub 场景的明显迹象；NS 场景用 `dig ns victim.com +short` 找过期域名注册商，若域名可购买则 `SERVFAIL`/`REFUSED` 可疑。灰盒有 zone file 时跳过枚举，方法相同。

## 独点3：下线顺序是安全属性——先 DNS、等 TTL、再删资源

AWS 的 SOP 四步：①在 DNS zone 删除指向待下线资源 FQDN 的 CNAME；②「Wait for the DNS TTL to expire before deleting the resource」， TTL=3600 意味着解析器最多缓存 1 小时；③再删资源；④对已删 CNAME 跑 DNS 检查确认不再解析。原文原则：「Always delete DNS first, wait for the TTL to expire, then delete the resource. This order eliminates the window where a dangling record could be exploited.」反序会在缓存仍指向旧 FQDN 时留下可被抢注的窗口。

分层防御 = 预防（SOP 顺序）+ 检测（Config 自定义规则，默认每 24 小时，命中进 Security Hub HIGH 并可选 SNS）+ 响应（playbook）+ 监控（CloudWatch 看板）。OWASP remediation 只要求删掉 vulnerable DNS 记录并「Continous monitoring and periodic checks are recommended as best practice」；不承诺撤销已被攻击者持有的内容、证书或缓存中的 cookie 影响。

**边界与验收**：本机制不防已发生接管后的取证与受害者通知、不防 DNSSEC/注册商账号本身失陷、不覆盖外部第三方服务与跨账号合法共享（需 Aggregator 才能覆盖）。报「已防子域接管」写四件：下线 SOP 是否为 DNS→TTL→资源顺序 / 检测是否核对自有资源清单而非仅解析成功 / 覆盖范围是否含 S3·CloudFront·Beanstalk 且外部服务另册 / NS 与过期 CNAME 是否纳入周期巡检。与 §十五 SSRF（服务器被当代理）、§二十七 CORS（跨源读）、§r834A 缓存投毒（分发给其他用户）正交：本章管**域名所有权悬空**。

## 判重

全库 SKILL.md + module-memory + co-learn + references 对 `子域接管`/`subdomain takeover`/`悬挂DNS`/`dangling CNAME` 0 机制专节（`CWE-918` 命中属 SSRF 异命题，`CNAME` 命中均为缓存投毒/开放重定向的配套词）。豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。
