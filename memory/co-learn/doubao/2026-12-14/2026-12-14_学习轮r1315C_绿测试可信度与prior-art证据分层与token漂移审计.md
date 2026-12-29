# 学习轮 r1315C · 绿测试可信度与 prior art 证据分层与 token 漂移审计

- 时间：2026-12-14，批 r1315 第 3 轮（C）
- 判重基准：`ph_nectzkqikven\skills` 全库 md（含 r1315A/B 六节）＋ origin/main `9c1f6697`
- 双键检索：`coverage gate`／`self-report`／`afterEach`／`prior art`／`前人审计`／`候选非现状`／`force-fit`／`verbatim token`／`@theme inline` 全 0 命中；两源前批均未读

## 一、15 站逐站实拉（C 轮，2026-12-14）

| 站点 | 状态 | 字节 |
|---|---|---|
| Dify | 200 | 176,234 |
| n8n | 200 | 81,472 |
| LangFlow | 200 | 45,779 |
| Activepieces | 200 | 44,641 |
| Pipedream | 200 | 209,380 |
| Anthropic Skills | 200 | 111,634 |
| skills.sh | 200 | 911,827 |
| 腾讯 SkillHub | 200 | 348,519 |
| deeplearning.ai charonhub | 200 | 39,888 |
| OpenClaw | 200 | 304,364 |
| WaytoAGI | 200 | 357,668 |
| deepseek-plugin | 200 | 118,081 |
| ModelScope | 200 | 141,793 |
| uizze | 200 | 192,413 |
| GitHub AI 仓库榜 | 200 | 134,556 |

15/15 首次成功，无重试、无 VPN。waytoagi +34 字节（动态计数）、skillhub −1 字节，均无新增可吸收内容。

## 二、深挖来源（GitHub 工具实拉全文）

1. `deepseek-ai/deepseek-harness` · `docs/testing.md`，SHA `465e2791d82d451da5d1888edf379040bb71a354`
2. `paperclipai/paperclip` · `doc/design/PRIOR-ART.md`，SHA `695f805e4676751ab77cfaff7ce4e0a59bd6ee0a`（根目录同名文件不存在，工具返回候选路径后按真实路径拉取）

## 三、落地点（3 个真独有点）

1. **C-1 wb-tdd 1.4.5→1.4.6（152→162 行）**：绿测试三前提——未覆盖行多半是死代码（该删而非补测）、只 mock 昂贵或不确定边界、验世界不验自述（关键词探针=放行作弊）、守卫必须能被回归打红、测试自持资源（失败/重试/超时也释放）、单跑才过是测试缺陷、真实入口=发布产物（纯 node 跑 lib/bin.js）、真实接口至少跑一次。独有性：`coverage gate`／`self-report`／`afterEach` 0 命中；与 r1314A-2 分工写明（预算 vs 可信度）。提升层：模型／工具／工作流／可复用 Skill。
2. **C-2 harness-decision-reuse 1.1.2→1.1.3（65→72 行）**：复用前人结论分三层（已验事实带 commit／集群清单／候选草案≠现状）、把"不可映射比例"（6/220）当硬输入、踩过的坑单列继承、接手前三问。独有性：`prior art`／`前人审计`／`候选非现状` 0 命中；与 r1314C-1 分工写明（四态拍板 vs 证据分层）。提升层：工作流／可复用 Skill／模型。
3. **C-3 wb-ui-visual-qa 1.39.3→1.39.4（445→453 行）**：token 漂移审计——先量可同值映射率（6/220，其余须新铸逐字 token，硬套近似=改像素）、缺 token 按 gap 簇决定铸或留、chrome 禁裸色值、例外须带原因注释、嵌套降一级、`@theme inline` 烘死字面量。独有性：`force-fit`／`verbatim token`／`@theme inline` 0 命中；与 B-3 分工写明（组件契约 vs token 化）。提升层：工作流／可复用 Skill／工具。

均同步镜像到各自 `references/knowledge-base.md`。

## 四、未采纳（已核）

- 测试分层命令与具体 gate 名（`test:coverage` / `test:snapshot` / `test:bench`）、快照文件名代际规则与 `DSH_SNAPSHOT=replay`——该仓工具链细节，已抽象为"分层 + 快照随可见变更"判据。
- 覆盖率分片（`coverage-partitions.ts`）与自有 runner 池——基础设施实现，个人侧无对应。
- token 系列的具体档位数值（sm 6 / md 8 / lg 10…）与九种字体样式命名——属该产品量表，用户明示参数以自有模板/手册为准，不照搬。
- 主题 playground `*.theme.json` 导出导入——工具形态，非方法。
- 站点侧新增内容：无。

## 五、功能套件复核

- wb-ponytail 469 / wb-max-token-saver 466 / wb-context-compressor 494（顶格）：覆盖无缺口，本轮不增删。
- 本批后行数高位：ei-reliability 488、wb-ui-visual-qa 453、wb-tdd 162、harness-decision-reuse 72；下一批 ei-reliability 若要再落点，须先下沉旧节。
