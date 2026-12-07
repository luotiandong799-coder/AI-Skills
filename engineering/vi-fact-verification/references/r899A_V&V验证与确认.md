# r899A · V&V 验证与确认（全文 · 2026-12-07 实拉）

## 一手来源
1. NASA《IV&V Overview》https://www.nasa.gov/ivv-overview/ —— WebFetch 200 全文逐字。
2. IEEE Technology Navigator《System Verification And Validation》https://technav.ieee.org/topic/system-verification-and-validation/ —— WebSearch 2026-12-07 全文逐字（IEEE 1012 定义、四法、V-model、PHM、应用领域）。
3. Wikiwand 中文《验证及确认》https://www.wikiwand.com/zh-cn/驗證及確認 —— WebSearch 全文逐字（IEEE/PMBOK 定义原文）；本地回退禁用如实登记。
4. PMC 补充表《IEEE Std 1012-2016 / FDA-NIH BEST 定义》https://pmc.ncbi.nlm.nih.gov/articles/instance/7156507/bin/41746_2020_260_MOESM1_ESM.pdf —— WebSearch 全文逐字。

## 原文逐字（NASA）
"Verification answers the question, 'Are we building the product right?' Verification is the process of determining whether or not the software products of a given phase of the SDLC fulfill the established requirements for that phase."
"Validation answers the question, 'Are we building the right product?' Validation evaluates the software products throughout the SDLC to ensure those products meet the mission and customer's needs."
"IEEE defines independence in IV&V as three parameters: technical independence, managerial independence, and financial independence."
"Most projects view V&V as sufficient and do not recognize the added value the independence brings."
"An increased likelihood of uncovering high-risk errors early in the development lifecycle."

## 原文逐字（IEEE Technav）
"The four primary verification methods are inspection, analysis, demonstration, and test."
"a system can pass every formal verification check and still fail to satisfy its users if the requirements did not accurately capture operational needs."
"Validation activities therefore include operational scenario demonstrations, user acceptance tests, and modeling of system behavior in representative environments."

## 原文逐字（IEEE 1012-2016 定义表 / PMC）
Verification: "(B) The process of providing objective evidence that the system, software, or hardware and its associated products conform to requirements (e.g., for correctness, completeness, consistency, and accuracy) ... (i.e., builds the product correctly)."
Validation: "(B) The process of providing evidence that the system, software, or hardware and its associated products satisfy requirements allocated to it at the end of each life cycle activity, that is - solve the right problem ... and satisfy intended use and user needs in the operational environment (i.e., builds the correct product)."
"Identify the minimum V&V tasks corresponding to a four-level integrity schema."
FDA BEST: "for most COAs criterion validity cannot be measured because there is no gold standard."

## 判据
- 验证与确认是两个问题、两条证据链；单栏「已验证」不得兼指两者。
- 四法按需求性质选；结构性 inspection、动态 test/analysis。
- 需求派生不完美 → 形式验证全绿也可能不满足用户 → 须 V-model 右端确认。
- 独立性三维分栏；自验不得写 IV&V。
- 无金标准场景 validation 须声明类型（analytical/clinical/...），不伪称对标。
