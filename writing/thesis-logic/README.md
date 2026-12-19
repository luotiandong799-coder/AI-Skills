# Graduate Skills

[English](README_EN.md) · [项目主页](https://yongxujin.github.io/graduate-skills/) · [GitHub 仓库](https://github.com/YongxuJin/graduate-skills) · 版本 2.0.0

Graduate Skills 是面向本科、硕士和博士学位论文的开源 Codex 技能，用于科研论文综述、机制写作与学术润色。它支持跨章节论述去重与引文记录核查，处理实际的论证缺口和章节衔接问题，将通用性表达改写为对象明确、关系清楚、条件充分、证据相符的具体表述。

## 目录

- [1. 创始人介绍](#founder)
- [2. 项目理念与主要用途](#purpose)
- [3. 快速开始](#quick-start)
- [4. 安装与升级](#installation)
  - [4.1 安装](#install)
  - [4.2 升级与旧名称迁移](#upgrade)
- [5. 工作流索引](#workflows)
- [6. 离线核查工具](#offline-tools)
  - [6.1 环境、前文与引文清单](#reference-tools)
  - [6.2 章节关系、具体表达与反馈记录](#thesis-tools)
- [7. 可选技能协作与设计参考](#coordination)
- [8. 项目经验与证据边界](#project-learning)
- [9. 贡献、发布与引用](#contributing)
- [10. 项目主页与搜索](#discovery)
- [11. 许可](#license)

<a id="founder"></a>
## 1. 创始人介绍

大家好，我是 Graduate Skills 的创立者金永旭。预祝大家毕业顺利。

<a id="purpose"></a>
## 2. 项目理念与主要用途

论文的完整性来自问题、论点、证据与结论之间的关系，也来自每章承担的明确任务。Graduate Skills 先检查这些关系，再调整段落和句子，帮助作者写出能够解释、追溯和复核的正文。

- **检查实际逻辑问题**：找出定义缺失、前提未建立、推理跳步、证据与结论不匹配，以及研究问题没有得到回答的位置。
- **建立章节衔接**：明确前章已经建立的内容、本章要解决的问题及后章需要的前提，写出有实质关系的过渡。
- **检查跨章具体论述复用**：比较论点、案例、条件、结果和解释，保留必要承接，压缩重复展开；换词或换引用不能代替内容去重。
- **将通用性表达更正为具体性表达**：写清研究对象、关系、适用条件、证据和推理边界，删除空泛判断与重复解释。具体化服从实际材料，不靠增加术语或编造细节。
- **按问题与机制整合综述**：围绕证据之间的支持、分歧及适用条件组织内容，避免逐篇罗列作者和实验。
- **保留可追溯的引文记录**：分别记录文献身份、实际阅读范围、论点支持和来源资格；书目信息正确不自动代表论点已经得到证明。
- **保持论文内外一致**：检查正文、摘要、图表、结论及衍生汇报材料中受本次修改影响的名称、数字和论断。

适用领域包括自然科学、工程、社会科学和人文学科。实证研究可以细化观察、比较和不确定性；工程研究可以细化系统、约束与评价；人文研究可以细化概念、文本材料与解释路径。具体表达不要求所有学科都使用实验或数值。

本科、硕士与博士是不同的写作情境，不是固定的篇幅或文献数量。学校规范、学科惯例、作者目标和当前任务决定采用何种要求。中文与英文、引用格式及交付文件类型均服从作者明确选择。

文献政策按项目确定。可根据论证需要使用同行评议研究、学术专著、会议论文、标准、档案、数据集等合适来源。中科院大类一区或 Nature Index 可以是作者指定的筛选条件；它们不作为所有专业的统一门槛，也不与 JCR Q1、其他分区或出版商品牌混用。检索数量随任务和证据需求确定，局部润色不自动扩展为新增文献检索。

<a id="quick-start"></a>
## 3. 快速开始

在 Codex 中使用 `$graduate-skills`。首次安装后，在下一条消息中调用；若技能列表未刷新，请新开会话。其他支持本地指令文件的助手也可读取 [SKILL.md](SKILL.md)，结合实际可用工具执行。

章节整合示例：

~~~text
使用 $graduate-skills，按硕士学位论文要求整合这一节中文综述。
先读取我提供的前后章节，明确本节要回答的问题，再检查具体论述重复。
按证据与机制组织正文，将空泛表述改写为对象和关系明确的句子。
保留实际来源与阅读范围；需要补充证据的位置请具体指出。
~~~

局部修改示例：

~~~text
使用 $graduate-skills，只修改以下两段的逻辑和表达，保留中文。
保持原有事实与引文，说明两段之间缺少的前提或承接关系。
~~~

非实验学科示例：

~~~text
使用 $graduate-skills，检查这一本科论文的文本分析章节。
区分原文材料、既有研究解释和我的判断，指出概念漂移与推理跳步。
根据已提供材料修改正文，保持与前章问题和后章结论的联系。
~~~

请提供本次需要核读的章节、材料及必要约束。检查范围以实际读取的内容为限；文件名“定稿”不自动表示作者已经审定。

<a id="installation"></a>
## 4. 安装与升级

<a id="install"></a>
### 4.1 安装

下载并解压本仓库 ZIP，或进入本地克隆目录。安装器和离线核查工具需要 **Python 3.11 或更新版本**，运行依赖来自 Python 标准库。

~~~sh
python --version
python scripts/install_skill.py --dry-run
python scripts/install_skill.py
~~~

`python` 可按系统替换为 `python3` 或已安装解释器的完整路径。Windows 的 `python` 有时只是 Microsoft Store 占位命令；请先确认能返回版本号。

默认安装到 `CODEX_HOME` 下的 `skills/graduate-skills`；未设置该变量时使用 `~/.codex/skills/graduate-skills`。自定义技能目录：

~~~sh
python scripts/install_skill.py --skills-dir "/path/to/skills"
~~~

<a id="upgrade"></a>
### 4.2 升级与旧名称迁移

项目正式名称为 **Graduate Skills**，调用名为 `$graduate-skills`，原名称为 Graduated Skills。先查看预览，再执行升级或迁移：

~~~sh
python scripts/install_skill.py --upgrade --dry-run
python scripts/install_skill.py --upgrade
~~~

对已有 `graduate-skills` 的常规升级，安装器在覆盖前备份并保留未知用户文件。旧名称迁移先完成新目录安装，再将旧 `graduated-skills` 目录完整移入技能目录之外的备份位置，并建立仅在明确调用时使用的旧名称兼容入口。旧安装中的未知文件保留在该完整备份中；程序会打印目标及备份位置。

<a id="workflows"></a>
## 5. 工作流索引

| 任务 | 主要工作 | 交付重点 |
|---|---|---|
| 论文或章节逻辑诊断 | 对照研究问题、章节职责、前提、证据和结论 | 问题位置、影响及可执行修改 |
| 前后章节连接 | 核对前章输出、本章任务与后章依赖 | 有实质承接关系的结构或过渡 |
| 综述与机制整合 | 按问题、过程、分歧及适用条件综合来源 | 可复制正文与邻近引文 |
| 具体表达与润色 | 诊断缺对象、缺关系、缺条件及空泛解释 | 符合实际材料的具体表述 |
| 跨章复用检查 | 比较具体论点、案例、结果与解释 | 合理承接、压缩或交叉引用建议 |
| 引文与证据核查 | 区分书目身份、读取范围、支持关系及资格 | 明确的核查状态与剩余缺口 |
| 修改与衍生产物同步 | 只检查本次变动涉及的依赖内容 | 正文、摘要、图表及汇报的一致性 |

核心写作流程可独立使用。需要检索、计算、阅读器或 Word/PPT 成品时，按实际任务调用相应专门技能，先确认工具能力和数据条件。

<a id="offline-tools"></a>
## 6. 离线核查工具

这些程序读取本地输入并写出 JSON 报告，不访问学术网络服务，也不替作者改写论文。

<a id="reference-tools"></a>
### 6.1 环境、前文与引文清单

~~~sh
python scripts/graduate_audit.py doctor
python scripts/graduate_audit.py inventory --paths examples/prior-chapter.txt examples/prior-references.json --out .graduate-skills/prior-inventory.json
python scripts/graduate_audit.py check --prior .graduate-skills/prior-inventory.json --references examples/candidate-references.json --draft examples/draft.txt --out .graduate-skills/check.json
~~~

`inventory` 纳入作者实际已用的章节和引用；原始搜索结果及其中全部参考文献不自动算“已用”。目录混有候选池或当前草稿时可用 `--exclude` 排除。PDF、扫描页等未支持格式需先由合适的读取步骤获得文本。

`check` 检查 DOI/题名重复、引文目标、记录字段和较长字面重叠。默认采用通用来源政策；项目要求中科院大类一区或 Nature Index 条件时，使用 `--source-policy cas1-or-ni`；要求两项同时满足时，使用 `--source-policy cas1-and-ni`。只有作者指定数量目标时才需要 `--target`，例如 `--target 20 --tolerance 2`。

报告保留以下边界：

~~~json
{
  "external_verification_performed": false,
  "semantic_review_required": true
}
~~~

字段齐全或没有触发标记，均不能证明外部文献核验、语义原创性或论文论证已经通过。记录与解释见[项目记录和核查指南](references/project-context-and-audit.md)。

<a id="thesis-tools"></a>
### 6.2 章节关系、具体表达与反馈记录

~~~sh
python scripts/thesis_review.py outline --map examples/chapter-map.json --out .graduate-skills/chapter-report.json
python scripts/thesis_review.py precision --draft examples/precision-draft.txt --out .graduate-skills/precision-report.json
python scripts/thesis_review.py learn --feedback examples/feedback.json --out .graduate-skills/lessons/batch-01.json
~~~

- `outline` 核查作者声明的章节关系与依赖，提示需要进一步阅读判断的结构问题。
- `precision` 标记可能空泛或缺少具体关系的表达，提供复核线索；它不自动认定一句话错误。
- `learn` 整理反馈及适用范围，形成项目经验记录；候选经验不自动成为所有论文的规则。

`learn` 每次处理一个反馈批次，不自动合并旧历史，也不覆盖已有输出。后续批次请改用 `batch-02.json` 等新路径，并在继续写作时读取仍适用的既有批次。

每条命令均可通过 `--help` 查看实际参数。[合成示例](examples/README.md)不包含真实论文或个人文献库。章节关系和用词候选仍需结合正文作语义检查，不能用程序报告替代学术判断。

<a id="coordination"></a>
## 7. 可选技能协作与设计参考

Graduate Skills 保留一个面向论文逻辑与表达的主工作流，按需协调已经安装的专门技能：

| 可选体系 | 适合承担的步骤 |
|---|---|
| Academic Research Skills | 研究问题、研究到论文的阶段规划、综述或审稿工作流 |
| Scientific Agent Skills | 专门数据库、实验设计、统计计算、数据处理与科研绘图 |
| Nature Skills | 文献获取与精读、章节写作、语言润色、引文核查、Word/PPT 与审稿回复 |

实际调用前读取对应模块的说明，确认输入、输出和可用工具，并遵守作者的语言、范围与证据要求。安装技能文件不等于运行依赖、数据库权限或外部服务已经配置。

具体分工见[技能协作指南](references/skill-coordination.md)。本次设计阅读、相对论文任务的不足及补充依据见[设计比较与改进记录](references/design-review.md)。这些比较依据实际读取的说明，功能缺口与刻意职责边界分别表述，不代表性能排名。

本项目不打包或重新授权三套第三方技能，也不提供出版商凭据或付费文献访问权。项目与这些技能维护者、Nature、Springer Nature 及 Nature Index 无官方隶属或背书关系。

<a id="project-learning"></a>
## 8. 项目经验与证据边界

“学习”在这里指可追溯的文件记录：从作者明确反馈及已接受的改稿中保存问题、改法、理由、证据与适用范围，供后续同一项目使用。它不表示模型参数被训练，也不表示某次修改可以自动推广到所有学科。

项目记录应区分观察、候选经验与已采纳规则。已明确接受的选择可以延续，不反复要求作者确认；只有会改变论证、证据意义或授权范围的实质问题才需要澄清。个人论文、反馈原文和文献库保留在作者项目中。

文献身份、书目正确、全文可得、实际读过以及支持某项论点，是不同状态。事实、相关关系、模型结果、解释和假说也应分别表述。访问受限时记录实际阅读范围；资料不足时指出缺少的前提或证据，继续完成不依赖该缺口的部分。作者对最终解释、引用、原创性和定稿负责。

<a id="contributing"></a>
## 9. 贡献、发布与引用

运行本地检查：

~~~sh
python scripts/self_test.py
python scripts/test_install.py
~~~

发布校验另需开发依赖，安装器与离线程序本身仍只使用标准库：

~~~sh
python -m pip install -r requirements-dev.txt
python scripts/validate_release.py
python scripts/build_release.py --out dist
~~~

反馈和修改要求见[贡献指南](CONTRIBUTING.md)，版本变化见[CHANGELOG.md](CHANGELOG.md)。提交问题时优先使用去标识化或合成材料，并提供可复现的步骤。

软件引用信息见[CITATION.cff](CITATION.cff)。本项目尚未声明 DOI。本地检查、归档生成与云端 CI 运行分别核验；公开发布以仓库和站点的实际状态为准。

<a id="discovery"></a>
## 10. 项目主页与搜索

- 项目名称：**Graduate Skills**。
- 仓库与安装标识：`graduate-skills`。
- 创始人：金永旭（Jin Yongxu）。
- [项目主页](https://yongxujin.github.io/graduate-skills/)与[GitHub 仓库](https://github.com/YongxuJin/graduate-skills)提供介绍、说明和代码入口。

搜索时可以使用 `"Graduate Skills" "Jin Yongxu"`，或 `Graduate Skills 金永旭`。项目通过真实介绍、统一名称和可抓取页面帮助搜索引擎发现内容；索引提交被接收不等于已收录，收录也不等于首页排名。搜索结果由各搜索引擎决定，本项目不承诺首页展示。

<a id="license"></a>
## 11. 许可

本项目原创代码、文档和技能指令采用[MIT 许可证](LICENSE)。第三方技能和出版物保留各自许可。公共发行内容不包含论文全文、个人论文、文献库、账户凭据或项目专属写作记录。
