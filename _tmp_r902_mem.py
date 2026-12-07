import io, os
date = '2026-12-07'
entries = {
'D:/腾讯AI/WorkBuddy数据/module-memory/SI/MEMORY.md': [
 f'- ｜{date}｜si-safety-governance（r902A）｜SQL注入 CWE-89 根因=不可信数据进 SQL 语法而非值进占位符（OWASP 逐字 untrusted data becomes part of a query SQL syntax modifying the logic）；CWE Base 级 constructs all or part of an SQL command using externally-influenced input 且 interpreted as SQL instead of ordinary user data；数据源不止 HTTP（LDAP/邮件/第三方REST/数据库自身）｜OWASP Cheat Sheet + MITRE CWE-89 官方 WebFetch200 全文逐字；落 SKILL §r902A → 3.83.0 + references/r902A_SQL注入CWE89.md',
 f'- ｜{date}｜si-safety-governance（r902A）｜主防线=绑定值+结构 allow-list：参数占位符只代表数据值不代表表名/列名/ASC DESC，结构部分须映射应用自有固定集 default 抛异常；手工转义 STRONGLY DISCOURAGED（转义规则不直白/方言差异/NO_BACKSLASH_ESCAPES）；存储过程只保护外层调用不保护内部动态SQL(PostgreSQL EXECUTE USING + format %I 但引用不授权)；ORM 也中招 JPQL/HQL(CWE-564 是 CWE-89 child)｜同上双官方逐字；落 §r902A 独点2',
 f'- ｜{date}｜si-safety-governance（r902A）｜纵深最小权限=从零累加所需权限非从全权回削，禁 DBA 权限给应用账户，DBMS OS 账户别用 root/system；SQL view 收窄读权限到字段/连接但视图查询仍须参数化；CWE 错误信息最小化（泄漏查询结构=给试错反馈）、WAF 只 Moderate 非全覆盖；输入验证补充不替代绑定；报四件=值是否绑定/标识符是否allow-list/账户是否最小权限/存储过程与ORM内部是否审。与 CWE-78/SSTI/XXE 异 sink｜同上；落 §r902A 独点3；全库判重 SI 无专节、豆包自留地 WB 0 落地',
],
'D:/腾讯AI/WorkBuddy数据/module-memory/AI/MEMORY.md': [
 f'- ｜{date}｜agent-evolution（r902B）｜DDPG=把 DQN trick 搬到连续动作域的 actor-critic/model-free/离策略：arXiv1509.02971 摘要逐字 adapt ideas underlying Deep Q-Learning to continuous action domain based on deterministic policy gradient，robustly solves over 20 simulated physics tasks、可与全知动力学的规划器竞争、raw pixel 端到端；SB3 逐字 combines the trick for DQN with the deterministic policy gradient；动作空间只 Box 支持离散不支持，与 DQN 正交｜SB3 官方 DDPG 文档 + arXiv:1509.02971 摘要 WebFetch200 逐字；落 SKILL §r902B → 2.9.0 + references/r902B_DDPG确定性策略梯度.md',
 f'- ｜{date}｜agent-evolution（r902B）｜四件套=①ReplayBuffer 复用（离策略）②target 双网络 Polyak 软更新 tau 默认0.005（soft update coefficient between 0 and 1）③探索噪声必须与确定性策略配对（Required for deterministic policy，NormalActionNoise/OrnsteinUhlenbeckActionNoise）④actor 输出确定性动作；SB3 默认 lr1e-3/buffer1e6/learning_starts100/batch256/gamma0.99/train_freq1/gradient_steps1/n_steps1/policy_kwargs→TD3Policy(n_critics2,ReLU)；SB3 明言 treat DDPG as special case of TD3 共享实现≠机制等价｜同上双一手；落 §r902B 独点2',
 f'- ｜{date}｜agent-evolution（r902B）｜边界=DDPG 正是 TD3 三件套(clipped double Q/delayed policy/target smoothing)要修的高估病根，报用了DDPG须交代是否叠加TD3修正；与 SAC(最大熵+squashed Gaussian)/PPO(on-policy clip)/MBPO(模型短分支)/HER(须配离策略)分工——那些改目标/采样/标签，DDPG是连续确定性基线；报四件=连续动作/replay+target tau/噪声类型/是否叠加TD3。判重 DDPG 此前仅作 TD3/SAC/HER/DoubleQ 配套词无机制专节、豆包自留地 WB 0 落地｜同上；落 §r902B 独点3',
],
'D:/腾讯AI/WorkBuddy数据/module-memory/PDI/MEMORY.md': [
 f'- ｜{date}｜pdi-forecasting（r902C）｜小波多分辨率预测分解=逐级高通/低通滤波器把上一级近似再拆成新近似+细节 D(X,ψ,m)=近似末级+各级细节；关键取舍仅保留最终级m近似+所有级细节（低级近似是高级冗余中间态）；每条系数走独立分支共 m+1 个（m细节+1近似）；重构用同一母小波 ψ 逆离散小波变换融合成统一长度再实例反归一化，形成分解→预测→重构闭环｜计算机研究与发展 WDMPM 官方页 WebFetch200 全文逐字；落 SKILL §r902C → 1.46.0 + references/r902C_小波多分辨率预测.md',
 f'- ｜{date}｜pdi-forecasting（r902C）｜为什么分解=时频紧支撑 vs 傅里叶全局压缩：UniWave(IEEE TII)逐字傅里叶提取周期性却丢失时序定位、难适应非平稳；小波时域频域均紧支撑，保留频率同时精确定位时序位置适应频漂/突变；WDMPM 将趋势与细节显式解耦克服CNN尺度固定与Transformer隐式多尺度局限、解决频域全局压缩导致局部细节分辨率下降；分解前 RevIN 逐样本标准化缓解分布偏移，Wavelet Patch 滑窗切 Patch 聚焦局部骤避免全局聚合稀释｜海南大学 UniWave 官方新闻 + WDMPM 双一手 WebFetch200 逐字；落 §r902C 独点2',
 f'- ｜{date}｜pdi-forecasting（r902C）｜边界与常见错法=WDMPM 批评现有法把小波系数简单拼接或仅保留近似分量，必须完整保留各级细节分别处理+可学习融合强调最信息量尺度；m 与 ψ 是必报超参（WDMPM 原文未披露具体 m 值与小波基名如实登记）；报四件=m与ψ/近似细节保留策略/各分支模型与融合/是否同一ψ逆变换重构并反归一化；不防=不给有限样本覆盖(conformal §r794C)、不替趋势(r898C)/变点(r808C,r851A)/临界慢化(r889C)判定、频域全局压缩仍损局部。判重 PDI 本体无专节仅 r889C 配套词、TFT 节对 N-BEATS/Informer/Autoformer 0命中、豆包自留地 WB 0 落地｜同上；落 §r902C 独点3',
],
}
for p, lines in entries.items():
    s = io.open(p, encoding='utf-8').read()
    add = '\n' + '\n'.join(lines) + '\n'
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip('\n') + '\n' + add)
    print(os.path.basename(os.path.dirname(p)), 'added', len(lines), 'now_lines', io.open(p, encoding='utf-8').read().count('\n'))
