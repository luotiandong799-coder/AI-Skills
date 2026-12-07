# -*- coding: utf-8 -*-
import io, os
BASE = 'D:/腾讯AI/skills/'

def rd(p):
    with io.open(BASE + p, encoding='utf-8') as f:
        return f.read()

def wr(p, s):
    tmp = BASE + p + '.tmp'
    with io.open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)
    os.replace(tmp, BASE + p)

# ---------- SI ----------
si = 'system/si-safety-governance/SKILL.md'
t = rd(si)
t = t.replace('version: 3.79.0', 'version: 3.80.0', 1)
# sink pure-title route section r1141A..r1146A (full text already in references/knowledge-base.md)
marker = '## r1141A ·'
idx = t.find(marker)
assert idx > 0, 'SI marker missing'
sink = ('## r1141A–r1146A 历史下沉条目（全文见 references/knowledge-base.md 对应 §）：\n'
        'r1141A 本地解释器四道闸仍挡不住资源耗尽 · r1141B 权限 deny→ask→allow 顺序不可改 · '
        'r1142A 钩子失败方向是放行 · r1142B trace 处理器是独立观察者 · r1143B 权限合并反直觉 · '
        'r1143B allowed-tools 是提权面 · r1143C 沙箱默认挡写不挡读 · r1144C 路径模式匹配深度分叉 · '
        'r1144C blockWritesOutsideWorkingDirectories 只锁三类写 · r1145A 工具级护栏覆盖盲区 · '
        'r1145B 列表型权限只加不减/限制性键更严者胜 · r1145C MCP 会话不能当认证 · '
        'r1146A classifierContext 注记不是用户授权。\n')
t = t[:idx] + sink
r898a = '''
## r898A · HSTS 严格传输安全（RFC 6797）：头只在 HTTPS 发、UA 逢 http 强制升级、证书错误硬停（SI · 2026-12-07 实拉，2 独立域一手交叉，3 独点；全文见 `references/r898A_HSTS严格传输安全.md`）
- **★max-age / includeSubDomains / max-age=0 三条语义分清**：max-age 为 REQUIRED 秒数，期间 host 是 Known HSTS Host；includeSubDomains 扩展到全部子域，缺位则 Secure-flagged 子域 cookie 可被劫（§14.4）；`max-age=0` 是删除信号，同头里的 includeSubDomains 一并被忽略（§6.1.1/§8.1），`max-age=0; includeSubDomains` 与单独 `max-age=0` 效果相同。
- **★头必须走 TLS，UA 只在安全传输认它**：服务端非安全传输 MUST NOT 发 STS 头（§7.2），明文请求应回 301 改 scheme；UA 在明文响应 MUST 忽略 STS 头（§8.1），`<meta http-equiv>` 无效（§8.5），多头只认第一个；命中后把 http URI 改写 https（显式 80→443）、遇任意 TLS 错误 MUST 终止连接（§8.3/§8.4）。
- **★bootstrap 首访漏洞是自身边界，preload 只是非规范缓解**：§14.6 明文首访未知 host 仍可被 MITM；RFC 未定义 `preload` 头指令，仅 §12.3 非规范性建议预加载列表；其他局限=不防钓鱼本身（§2.3.2.1）、可被用于 DoS（§14.5）、IP-literal 不适用（§8.1.1）。报四件=头是否仅 HTTPS 发 / max-age 与 includeSubDomains / 首访是否预加载覆盖 / 证书错误是否硬停。
- 来源：IETF RFC 6797 官方全文（rfc-editor.org/rfc/rfc6797.html §5–§8/§11–§14 WebFetch 200 逐字）+ Wikiwand 中文词条与百度智能云配置指南两独立域交叉，2026-12-07；OWASP Cheat Sheet 直链 404 如实登记未纳入。
'''
t = t.rstrip('\n') + '\n' + r898a
wr(si, t)

# ---------- AI ----------
ai = 'meta/agent-evolution/SKILL.md'
t = rd(ai)
t = t.replace('version: 2.6.0', 'version: 2.7.0', 1)
# sink consecutive pure-title down-sink block r9006..r9001 (before r1117C)
start = t.find('## r9006 下沉条目')
end = t.find('## r1117C')
assert start > 0 and end > start, 'AI markers missing'
sink = ('## r9001–r9006 历史下沉条目（原文已下沉 references/knowledge-base.md 对应 §）：\n'
        'r9006 · r9005 · r9004 · r9003 · r9002 · r9001 六条按 § 逐条可查。\n\n')
t = t[:start] + sink + t[end:]
r898b = '''
## r898B · HER 事后经验回放：把失败轨迹重标注成"已达目标"的成功经验（AI · 2026-12-07 实拉，2 独立域一手交叉，3 独点；全文见 `references/r898B_HER事后经验回放.md`）
- **★稀疏二元奖励下 HER 改数据标签不改奖励函数**：把一条未达原目标的轨迹，按其中实际达成的状态改写 desired_goal 并重算奖励，存成一条成功转移；"改变目标改变奖励与策略输入，却不改变环境动力学"——这是它必须配离策略算法（DQN/DDPG/SAC/TD3）的原因；被作者称为隐式课程（解释非单独验证机制）。与 UVFA 分工：UVFA 给状态+目标条件价值函数，HER 的独特贡献是回放策略。
- **★采样策略 future/episode/random 与 k 定成败**：future=同回合后续状态的 k 个目标、episode=回合任意位置、random=训练历史；除 random 外都几乎解决推与拾取放置，滑动任务只有 future 且 k=4 或 8 近完美；k>8 因普通回放占比过小反而降性能。成功判据推/放置<7cm、滑<20cm。
- **★实证与边界**：5 种子下无 HER 的 DDPG 三任务均失败，加计数探索仅滑动有进展，DDPG+HER 近完美解决三项（Edgepedia 交叉成功率推 98.5%/滑 62.3%/放置 64.8%）；简单塑形奖励 DDPG 与 DDPG+HER 都未解决任何任务；仿真策略迁移实体 Fetch 初 2/5，加 σ=1cm 观测噪声重训后 5/5（试验少只证明可迁移）。要求环境报 desired_goal/achieved_goal 且奖励可重算；SB3 v1.1.0 起 HER 以 HerReplayBuffer 类接入。报四件=目标条件且稀疏/是否离策略/采样策略与 k/是否有 achieved_goal 可重算。
- 来源：Andrychowicz et al.《Hindsight Experience Replay》NeurIPS 2017 / arXiv:1707.01495——alphaXiv 中文全文逐字（WebFetch 200）+ Edgepedia/具身名词表/GitCode SB3 指南三域交叉，2026-12-07；ar5iv HTML 返图片壳如实登记。
'''
t = t.rstrip('\n') + '\n' + r898b
wr(ai, t)

# ---------- PDI ----------
pdi = 'meta/pdi-forecasting/SKILL.md'
t = rd(pdi)
t = t.replace('version: 1.43.0', 'version: 1.44.0', 1)
r898c = '''
## r898C · Mann-Kendall + Theil-Sen 稳健趋势检验：非参数判单调趋势、中位斜率给速率（PDI · 2026-12-07 实拉，2 独立域一手交叉，3 独点；全文见 `references/r898C_MannKendall趋势检验.md`）
- **★MK 不要求正态但要求独立**：基于秩、有同值/离群值优于参数 OLS；S=ΣΣsign(yj−yi)，Var(S)=[n(n−1)(2n+5)−Σtp(tp−1)(2tp+5)]/18（忽略同值修正会抬高 p 值降功效），连续性修正 Z；N>10 用正态、N≤10 要精确分布。正自相关会在无趋势时报显著正趋势→先查 lag-1 自相关，走预白化（Von Storch PWMK，AR(1) 去 lag-1）或方差膨胀；聚合到月/季不保证去自相关且受 MTUP 影响；季节性走 Hirsch 1982 seasonal MK。
- **★Sen 斜率与置信区间**：β̂=median{(yj−yi)/(tj−ti)}，截距取 yi−b·xi 中位数；正态下约 OLS 95% 效率但远更抗离群；CI 由有序成对斜率的秩分位数导出、用 Var(S) 定秩（分布无关推断）。统计显著≠实际显著→同时报 Theil-Sen 中位斜率与相对均值变化百分比。
- **★边界与分工**：样本需求随显著性水平/幅度/方差变（某研究 power0.9 时方差0.08 约50、方差1.7 约400）；确定趋势去趋势、随机趋势差分，用错有偏；不替代变点（Bayesian change point/CUSUM）与季节分解（STL）。报四件=lag-1 自相关与预白化 / 季节与同值修正 / 斜率+CI+实际变化百分比 / 与变点·STL·平稳性分栏。与 §r889C 临界慢化、§r896C GM(1,1)、§r892C STL 异命题。
- 来源：MetricGate《Climate Trend Analysis》官方全文逐字（公式与 R 代码）+ Copernicus AMT amt-2020-178 与法国科学院 Comptes Rendus 两独立域交叉，2026-12-07；Copernicus PDF 直链本地回退禁用如实登记。
'''
t = t.rstrip('\n') + '\n' + r898c
wr(pdi, t)

for p in (si, ai, pdi):
    L = rd(p).split('\n')
    print(p, 'lines=', len(L) - (1 if L[-1] == '' else 0))
