# -*- coding: utf-8 -*-
import io, os
BASE = 'D:/腾讯AI/WorkBuddy数据/module-memory/'

def rd(p):
    with io.open(BASE + p, encoding='utf-8') as f:
        return f.read()

def wr(p, s):
    tmp = BASE + p + '.tmp'
    with io.open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)
    os.replace(tmp, BASE + p)

ENTRIES = {
'SI/MEMORY.md': [
'- ｜2026-12-07｜si-safety-governance（r898A）｜HSTS(RFC 6797)在 HTTPS 响应发 `Strict-Transport-Security` 头强制 UA 只用 HTTPS：max-age REQUIRED（秒数=Known HSTS Host 时长）、includeSubDomains 扩到全部子域（缺位则 Secure-flagged 子域 cookie 可被劫 §14.4）、`max-age=0` 删除且同头 includeSubDomains 一并失效（§6.1.1/§8.1）｜IETF RFC6797 官方全文 WebFetch200 逐字 + Wikiwand 中文词条/百度智能云配置指南两域交叉；落 SKILL §r898A → 3.80.0 + references/r898A_HSTS严格传输安全.md',
'- ｜2026-12-07｜si-safety-governance（r898A）｜头只在安全传输发：服务端非安全传输 MUST NOT 发 STS 头(§7.2)、UA 在明文响应 MUST 忽略(§8.1)、`<meta http-equiv>` 无效(§8.5)、多头只认第一个；命中后把 http URI 改写 https(显式80→443)、遇任意 TLS 错误 MUST 终止连接(§8.3/§8.4)——消除 HTTP→HTTPS 重定向链的首次明文窗口｜同上 RFC6797 §5–§8 逐字；落 §r898A 独点2',
'- ｜2026-12-07｜si-safety-governance（r898A）｜bootstrap 首访未知 host 走明文仍可被 MITM(§14.6)是自身边界；RFC 未定义 `preload` 头指令，仅 §12.3 非规范性建议预加载列表；局限=不防钓鱼本身(§2.3.2.1)/可被用于 DoS(§14.5)/IP-literal 不适用(§8.1.1)。报四件=头仅 HTTPS 发/max-age 与 includeSubDomains/首访预加载覆盖/证书错误硬停。与 §r880A DNS 重绑定/§r892A CSWSH/§r896A CWE-78 异命题｜同上 RFC6797 §11–§14 + OWASP 直链 404 如实登记；落 §r898A 独点3',
],
'AI/MEMORY.md': [
'- ｜2026-12-07｜agent-evolution（r898B）｜HER 事后经验回放：稀疏二元奖励目标条件任务下，把失败轨迹按其中实际达成状态改写 desired_goal 并重算奖励，存成成功转移——改数据标签不改奖励函数；"改变目标改变奖励与策略输入却不改变环境动力学"是必须配离策略算法(DQN/DDPG/SAC/TD3)的原因；作者称隐式课程(解释非独立验证机制)；与 UVFA 分工=UVFA 给状态+目标条件价值函数、HER 独贡是回放策略｜alphaXiv arXiv:1707.01495 中文全文 WebFetch200 逐字 + Edgepedia/具身名词表/GitCode SB3 三域交叉；落 SKILL §r898B → 2.7.0 + references/r898B_HER事后经验回放.md',
'- ｜2026-12-07｜agent-evolution（r898B）｜回放目标采样 future(同回合后续状态 k 个)/episode(回合任意位置)/random(训练历史)：除 random 外都几乎解决推与拾取放置，滑动任务只有 future 且 k=4或8 近完美，k>8 因普通回放占比过小反降性能；成功判据推/放置<7cm、滑<20cm。5 种子下无 HER 的 DDPG 三任务均失败、计数探索仅滑动有进展、DDPG+HER 近完美(Edgepedia 交叉推98.5%/滑62.3%/放置64.8%)｜同上原论文 p7–p10 逐字；落 §r898B 独点2',
'- ｜2026-12-07｜agent-evolution（r898B）｜边界=简单塑形奖励 DDPG 与 DDPG+HER 都未解决任何任务；仿真策略迁移实体 Fetch 初 2/5、加 σ=1cm 观测噪声重训后 5/5(试验少只证明可迁移)；要求环境报 desired_goal/achieved_goal 且奖励可重算；SB3 v1.1.0 起 HER 以 HerReplayBuffer 类接入。报四件=目标条件且稀疏/是否离策略/采样策略与 k/是否有 achieved_goal 可重算；ar5iv 图片壳如实登记｜同上 + Edgepedia/SB3 指南；落 §r898B 独点3',
],
'PDI/MEMORY.md': [
'- ｜2026-12-07｜pdi-forecasting（r898C）｜Mann-Kendall+Theil-Sen 非参数稳健趋势检验：MK 基于秩不要求正态、有同值/离群优于参数 OLS，但要求序列独立同分布；S=Σ_{i<n}Σ_{j>i}sign(yj−yi)、Var(S)=[n(n−1)(2n+5)−Σtp(tp−1)(2tp+5)]/18（忽略同值修正抬高 p 值降功效）、连续性修正 Z；N>10 用正态、N≤10 要精确分布｜MetricGate《Climate Trend Analysis》官方全文 WebFetch200 逐字（公式+R代码）+ Copernicus AMT/法国科学院两域交叉；落 SKILL §r898C → 1.44.0 + references/r898C_MannKendall趋势检验.md',
'- ｜2026-12-07｜pdi-forecasting（r898C）｜正自相关会在无趋势时报显著正趋势→先查 lag-1 自相关，走预白化(Von Storch PWMK 用 AR(1) 去 lag-1)或方差膨胀；聚合到月/季不保证去自相关且受 MTUP(时间单元长度/季节一致性/起始相位/平均方法)影响；季节性走 Hirsch 1982 seasonal MK。Sen 斜率 β̂=median{(yj−yi)/(tj−ti)}、截距取 yi−b·xi 中位数、CI 由有序成对斜率秩分位数导出(分布无关)，正态下约 OLS 95% 效率但远更抗离群｜同上 Copernicus amt-2020-178 逐字 + MetricGate；落 §r898C 独点2',
'- ｜2026-12-07｜pdi-forecasting（r898C）｜诚信边界=统计显著≠实际显著→同报 Theil-Sen 中位斜率+相对均值变化百分比；样本需求随显著性水平/幅度/方差变(某研究 power0.9 时方差0.08约50、方差1.7约400)；确定趋势去趋势、随机趋势差分用错有偏；不替代变点(Bayesian change point/CUSUM)与季节分解(STL)。报四件=lag-1 自相关与预白化/季节与同值修正/斜率+CI+实际变化百分比/与变点·STL·平稳性分栏；与 §r889C 临界慢化/§r896C GM(1,1)/§r892C STL 异命题｜同上 + Edgepedia/TrueSight；Copernicus PDF 本地回退禁用如实登记；落 §r898C 独点3',
],
}

for p, lines in ENTRIES.items():
    t = rd(p).rstrip('\n')
    t = t + '\n\n' + '\n'.join(lines) + '\n'
    wr(p, t)
    v = rd(p)
    cnt = v.count('｜2026-12-07｜')
    print(p, 'bytes', len(v.encode('utf-8')), 'r898-entries', cnt, 'format-ok', all(x.startswith('- ｜2026-12-07｜') for x in lines))
