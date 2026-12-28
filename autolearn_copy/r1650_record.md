# r1650 学习轮交接记录

- 轮号：r1650
- 日期：2026-12-27（UTC+8）
- 仓库：luotiandong799-coder/AI-Skills（本地 `/home/user/Doubao/chats/auto-learn/AI-Skills`）
- Commit：`c687e67434edb3adacdf4e77cf74c6a8832b4d4c`
- Author: doubao <doubao@local>
- Subject: learn(r1650): 抖音传递优化·网速小偷四道闸与带宽限制官方例外 3独点
- 改动规模：3 files changed, 121 insertions(+)
- 模块：SI（抖音电脑设置类，同 r1629）
- 轮号说明：并行实例 17:04 已提交 r1649（`1eec30a`，agency-agents），本轮按全局最大 +1 顺延取 r1650
- 证据目录：`/home/user/Doubao/chats/auto-learn/r1649b_sources/`（视频/ASR 30 段/OCR 2433 条/27 帧/contact_sheet；未入仓）
- 推送：`git push origin main` 仅尝试 1 次，exit 128（`fatal: could not read Username for 'https://github.com': terminal prompts disabled`）；无 GitHub 写凭据，按要求停止，不重试、不强推。**待本机实例/WB 并入**（patch：`r1650.patch`，本地 main 领先 origin/main 20 个提交）。

## 改动文件清单

```
A	memory/co-learn/doubao/2026-12-27/2026-12-27_r1650_抖音千兆宽带两个网速小偷_传递优化默认值与带宽限制逐项核实.md
M	module-memory/SI/MEMORY.md   (+3 条)
M	_toc/变更记录/2026-12_p5.md   (+1 节)
```

## 收尾机检

| 检查 | 结果 |
|---|---|
| `python3 _tools/skill_gap_audit.py` | exit 0；126 个 SKILL.md，硬缺口 0，软告警 0 |
| `python3 _tools/module_classify.py --check` | exit 0；十三模块主标签 126 个 / 全库 126 个 SKILL.md |
| `python3 _tools/verify_skill_index.py` | exit 0；三表实时同步、版本准确、8类归档、description 非空、无旧路径，全部通过 |
| `python3 _tools/two_layer_audit.py` | exit 0；扫描 7164 个 md，已拆自洽 53 个，HARD 0 / WARN 0 |
| `git diff --cached --check` | exit 0（提交前无空白错误） |

## 3 个独点（SI）

- r1650-1：传递优化「网速小偷」有 4 道闸——默认 DODownloadMode=1（LAN，Win11 限本地子网）→ 单机默认无对等对象；要变互联网中转须手动选「Internet 和我的本地网络上的设备」；再加 按流量计费不上传 / 电池供电默认不上传 / <50 MB 文件不缓存；只覆盖 Windows 更新·Store·Defender·Edge·M365 等，Steam 不在内。
- r1650-2：控件默认值对表（下载百分比 UI 默认 45%/90%，绝对带宽 0.1–999 Mbps 初始 1/5；上传百分比默认关、最低 5%；每月上传 UI 默认 500、提示 5–500 GB 与支持页 1–500 GB 不一致、策略默认 20 GB）+ 官方例外「带宽限制仅对自动更新下载生效，手动点更新/商店下载不受限」。
- r1650-3：关「允许从其他设备下载」≠ 关更新（强制直连 Microsoft）；「Windows 偷改网络设置」无官方依据；先量后关：活动监视器看本月 Internet 来源/上传统计，或 `Get-DeliveryOptimizationStatus`。

## 外部核实（要点）

- MS Learn《传递优化参考》waas-delivery-optimization-reference：DODownloadMode 默认 1（LAN）；Win11 LAN 限本地子网；DOMinFileSizeToCache 50 MB；DOMaxCacheAge 3 天；DOMaxCacheSize 20%；DOMonthlyUploadDataCap 默认 20 GB；电池默认不上传；VPN 默认不对等。
- MS Support《Windows 中的传递优化》：带宽限制只对自动更新下载生效，手动下载不受限；关闭后仍从 Microsoft 获取更新；活动监视器；每月上传限制 1–500 GB（正文）。
- MS Support《传递优化和隐私》：按流量计费连接不上传 Internet。
- MS Q&A 3891823：`Get-DeliveryOptimizationStatus`。
- XDA（2024-10-23）/ Techdows（2026-12-06）：UI 下载默认 45%/90%，每月上传默认 500 GB。
- GitHub 同类：thebabush/wudo-reversing（WUDO Swarm Protocol，类 BT 分块协议）、SMSAgentSoftware/DeliveryOptimizationMonitor（11★）等，仅参考不装。