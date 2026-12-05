---
name: wb-questionnaire
description: >-
  把"用户一个人答不了的决定"变成一份可异步填写或面谈共填的问卷。当用户要"问一下别人/找学长学姐打听/向供应商要参数/发个问卷收集信息/列访谈提纲"，或需要从某个掌握信息的人（同事、前辈、客户、供应商、面试官）那里取回自己做不了判断的事实与决定时使用。方法：只访谈"发送"（发给谁、要拿回什么）不访谈主题、按重要性排序、一题一想、允许"不知道"、写清答案用途。不适用：用户研究中的定量问卷统计（走 experiment-design）、纯内部澄清（走 wb-spec-driven 的澄清段）。
version: 1.0.0
display_name: 问卷设计
display_name_en: Questionnaire Design
agent_created: true
module: EI
modules: EI
---

# 问卷设计（Questionnaire）

用于"我缺的信息在别人脑子里"的场景：异步发一份 Markdown 给对方填，或面谈时一起填。核心是把**缺口**问出来，而不是把用户已知的东西重述一遍。

## r1068B · 只访谈"发送"，不访谈主题；问的是对方知道而用户缺的那段缺口（来源：raw.githubusercontent.com/mattpocock/skills/main/skills/productivity/to-questionnaire/SKILL.md 2,904B `b5eb929842ee`，2026-12-04 r1068B 一手 raw 实拉；逐串命中 `Grill the send, not the subject.` / `Interview the user only about the _send_, which they can always answer: who it goes to, and what they need back.` / `The questions in the document then target the gap between what the recipient knows and what the user needs.`）

- **★访谈只问用户一定能答的两件事：发给谁（角色、专长、与用户的关系）、要拿回什么（具体决定或事实清单）**：主题侧的细节用户本来就不懂，追问只会得到猜测；问题应瞄准"收件人知道而用户缺"的缺口。→ 判据：**向用户追问他自己答不出的领域事实，等于让他编一份需求**；先把"发送"钉死，问题才有落点。**提升层**：工作流（取信息前的准入）。
- **★收件人的角色决定语气与背景量**：同一组问题发给同行可以省略背景，发给外行必须先给一段定位上下文。→ 判据：**背景写得不够，对方答得保守；背景写成一页，对方直接不填**。**提升层**：可复用 Skill（问卷模板）。

## r1068B · 异步只有一次机会：最重要的排最前，一题一想，允许"不知道"（来源：同上 `to-questionnaire/SKILL.md`；逐串命中 `Order questions most-important-first, since async means you may only get one pass` / `Every question is one idea, never compound, with an answer stub directly beneath` / `a one-line _why this matters_ only where the question could be misread or invite a throwaway answer` / `Partial answers and "I don't know" are useful: flag anything you're unsure of rather than skipping it` / `**How your answers will be used:**`）

- **★问题按重要性降序，超过几条再按主题分组**：异步问卷通常只收回一次，排在后面的问题会被疲劳截断。→ 判据：**把"顺便也问问"放末尾=默认放弃那一题**。**提升层**：工作流（问卷结构）。
- **★一题只含一个想法，绝不复合；答案占位紧跟题下；只在可能被误读或诱发敷衍时才加一行"为什么问这个"**：复合题会让对方只答一半，且无法判断答的是哪一半。→ 判据：**题目里出现"并且/以及/是否"就要拆**；"为什么问"是例外条款，不是每题的标配。**提升层**：可复用 Skill（题项写法）。
- **★明确允许部分作答与"不知道"，并要求把不确定标出来而不是跳过**：跳过会让空白看起来像"没有这个问题"，标注不确定才能让用户知道哪条要复核。→ 判据：**问卷不设"必须全填"**——强制完整只会换来编造。**提升层**：模型（收数时的诚实度）。
- **★文首写清"答案将如何被使用"，结尾留一个 catch-all**：用途决定对方愿意说多深；catch-all 接住"我们没想到但应该知道"的部分。→ 判据：**没写用途的问卷，回收的是礼貌性回答**。**提升层**：工作流。

## 判重与边界

- 与 `wb-spec-driven` 的分工：那边管"用户自己说不清的需求"（澄清），本技能管"信息在第三方手里"（取数）。
- 与定量问卷统计的分工：本技能只产出题面与结构，不做样本量、信效度与统计检验。
