---
round: r1456-maint
date: 2026-12-19
agent: doubao
exec_env: 云主机 vm（/home/user/skills-work/AI-Skills）
---

# r1456 维护｜按 OpenAI《Rethinking skills and prompts for GPT-6 Astra》精简 41 个超长 description

- 依据：OpenAI Developers 官方博客（2026-09-11）——skill description 宜短、说清「做什么 + 何时用」；skill 多/描述长时 Codex 会截短描述导致选错 skill。
- 范围：全库 `description` > 500 字符的 41 个 SKILL.md（140 个中），只改 frontmatter 的 description 一行 + version patch+1；正文、KB、引用结构未动。
- 结果：全库 description 总字符 **60,272 → 33,900（−43.8%）**；中位 312→226.5；最大 1,022→493；>500 字符 skills **41→0**；>800 0 个。
- 门禁：`audit_skill_budget.py` 0 违规；`skill_gap_audit.py --kb-diff HEAD` 硬缺口 0；`verify_skill_index.py --fix` 通过（三表 41 个版本 patch 同步）。
- 旧描述全文存档：`memory/co-learn/doubao/2026-12-19/2026-12-19_description精简_旧描述存档.md`。

| 技能 | 旧长 | 新长 | 版本 |
|---|---:|---:|---|
| `defaults/ci-context` | 1022 | 122 | 2.29.0→2.29.1 |
| `agent/agent-guild` | 1021 | 143 | 1.213.0→1.213.1 |
| `defaults/wb-context-compressor` | 1019 | 160 | 4.100.0→4.100.1 |
| `engineering/wb-release-maintain` | 1019 | 165 | 1.225.0→1.225.1 |
| `meta/pdi-forecasting` | 1018 | 153 | 1.66.0→1.66.1 |
| `system/si-safety-governance` | 1017 | 221 | 4.73.0→4.73.1 |
| `meta/di-decision-tradeoff` | 1016 | 151 | 1.37.0→1.37.1 |
| `meta/agent-evolution` | 1015 | 140 | 2.30.0→2.30.1 |
| `meta/personal-ai-os` | 1015 | 293 | 3.5.0→3.5.1 |
| `system/skills-security-check` | 1013 | 165 | 1.338.0→1.338.1 |
| `meta/mi-memory` | 1011 | 150 | 2.99.0→2.99.1 |
| `engineering/wb-debug-loop` | 1010 | 198 | 1.466.0→1.466.1 |
| `engineering/vi-fact-verification` | 1008 | 139 | 1.69.0→1.69.1 |
| `meta/ti-critical-reasoning` | 1008 | 159 | 2.19.0→2.19.1 |
| `engineering/wb-skill-authoring` | 1004 | 157 | 1.532.0→1.532.1 |
| `meta/ri-retrospective` | 1004 | 152 | 2.55.1→2.55.2 |
| `engineering/wb-artifact-verification` | 999 | 143 | 2.596.0→2.596.1 |
| `engineering/wb-execute-discipline` | 987 | 149 | 1.551.1→1.551.2 |
| `engineering/multimodal-intelligence` | 984 | 144 | 2.6.0→2.6.1 |
| `engineering/wb-agent-evaluation` | 980 | 151 | 1.271.1→1.271.2 |
| `media/pi-audio` | 980 | 158 | 1.10.0→1.10.1 |
| `system/git-repo-recovery` | 956 | 333 | 1.2.0→1.2.1 |
| `engineering/wb-spec-driven` | 945 | 173 | 1.177.0→1.177.1 |
| `writing/caigou-procurement` | 883 | 219 | 2.15.0→2.15.1 |
| `engineering/wb-subagent-delegation` | 855 | 183 | 2.75.1→2.75.2 |
| `meta/personal-ai-employees` | 853 | 186 | 1.21.0→1.21.1 |
| `writing/wb-doc-writing` | 812 | 266 | 1.62.0→1.62.1 |
| `writing/academic-humanizer-zh` | 791 | 375 | 1.0.0→1.0.1 |
| `defaults/wb-ponytail` | 683 | 132 | 1.118.0→1.118.1 |
| `writing/academic-deai-polish` | 681 | 321 | 2.2.0→2.2.1 |
| `writing/aigc-reduce` | 642 | 225 | 1.0.0→1.0.1 |
| `system/bsk-drive-logged-in-browser` | 608 | 243 | 1.3.0→1.3.1 |
| `research/bailian-mcp` | 603 | 280 | 1.1.0→1.1.1 |
| `system/browser-automation` | 591 | 213 | 2.8.7→2.8.8 |
| `defaults/wb-max-token-saver` | 565 | 168 | 1.228.0→1.228.1 |
| `system/github-ssh-over-443` | 564 | 243 | 1.2.0→1.2.1 |
| `media/visio-image-rebuilder` | 562 | 337 | 1.1.1→1.1.2 |
| `system/si-safety` | 557 | 218 | 1.63.0→1.63.1 |
| `research/agent-reach` | 524 | 333 | 1.6.1→1.6.2 |
| `system/mcp-builder` | 514 | 292 | 1.90.0→1.90.1 |
| `writing/cangjie-skill` | 501 | 315 | 2.5.3→2.5.4 |

判重/性质：非学习轮（维护批次），未新增知识条目，不占 13 模块 MEMORY；改动只在 description 与 version。
