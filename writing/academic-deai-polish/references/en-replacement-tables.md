# 英文轨参考与确定性替换表（合并自 aigc-reduce v1.0.3）

> 2026-12-29 整包并入 writing/academic-deai-polish v2.4.0。第一部分 = 确定性替换表（90 组短语映射、15 条句子操作、7 条段落操作）；其后按原 references/en/ 文件名逐字下沉其余五个文档：detection-principles（四检测器原理与证据）、positive-style-academic（正向语体契约）、protected-spans（受保护片段清单）、ai-patterns（19 种深模式与 do-not-flag 清单）、wordlists（aigc_scan_en.py 全部词表与阈值）。文内提及的原相对文件名用“附 X”标题定位到本文件对应章节。

---

# Replacement tables for English

> This is the English counterpart of `../replacement-tables.md`. Read the rules in section 1 before using any row.

## 1. How to use these tables

- **Candidates, not substitutions.** Every target must be checked against the sentence's actual claim and against the protected spans in `protected-spans.md`. A row is a prompt for an edit, never a blind find-and-replace.
- **Never the same target twice in a row.** If the same source string appears three times, three different edits are needed, or the sentence should be restructured instead.
- **Know what the table can do.** Word-level substitution is the best-studied and best-defended edit class. It moves zero-shot detectors and barely touches trained ones, which is the family Turnitin, GPTZero and Pangram belong to. Treat the tables as a style instrument with a small measured effect on scores, not as the lever.
- **Do not pad.** If a sentence has no trace, leave it. Coverage is reported, not targeted.
- **Do not push register in either direction.** The tables remove templates. They do not add informality, and they do not add generic academic hedging.

## 2. Phrase and frame mappings

"delete" means remove the string and close the punctuation.

### 2.1 Meta-discourse and signposting

| Source | Targets |
|---|---|
| It is important to note that | delete / Notably, / fold into the clause |
| It is worth noting that | delete / Notably, / fold into the clause |
| It should be noted that | delete / Note that / fold into the clause |
| It is important to remember that | delete / fold into the clause |
| It is crucial to, It is essential to | delete / must / fold into the clause |
| This paper aims to | This paper examines / I argue that / direct claim |
| This paper will discuss | This paper examines / delete and start with the topic |
| This essay will | delete / direct claim |
| The remainder of this paper is organized as follows | delete / Section 2 covers / keep only if the venue expects a paper map |
| In this paper, we explore | We examine / This paper examines |
| Let us consider, Let us delve into | Consider / delete |
| As previously mentioned | delete / As shown above, |
| It is evident that | delete / Clearly, / fold into the clause |
| Needless to say | delete |

### 2.2 Significance inflation

| Source | Targets |
|---|---|
| plays a crucial role in | shapes / determines / is central to |
| plays a pivotal role in | shapes / is central to |
| plays a key role in | shapes / affects |
| is of paramount importance | matters / is central / delete |
| serves as a testament to | shows / demonstrates / is evidence of |
| stands as a testament to | shows / demonstrates |
| underscores the importance of | shows that X matters / delete |
| highlights the importance of | shows / delete |
| is a stark reminder of | recalls / delete |
| setting the stage for | delete / preceding |
| marks a pivotal moment in | delete / changed |
| has an enduring legacy | delete / name the specific influence |
| reflects broader trends in | delete / name the specific trend |
| contributes to the broader field of | delete / name the specific contribution |
| has garnered significant attention | delete / name who studied it and when |

### 2.3 Additive and concluding frames

| Source | Targets |
|---|---|
| Moreover, | Also, / However, / merge with the previous sentence |
| Furthermore, | Also, / delete and merge |
| Additionally, | Also, / In addition, / delete |
| In conclusion, | delete / Overall, / direct final claim |
| In summary, | delete / Overall, |
| Overall, | delete / keep only if it summarises rather than repeats |
| To sum up, Summing up, | delete |
| All things considered, | delete |
| In today's fast-paced world, | delete |
| In the ever-evolving landscape of | In / delete |
| In the realm of | In / delete |

### 2.4 AI vocabulary, verb and noun frames

| Source | Targets |
|---|---|
| delve into, delves into | examine / look at / address |
| shed light on | clarify / explain / show |
| navigate the complexities of | handle / work through / delete |
| a wide range of | many / the specific list / several |
| a diverse array of | many / the specific list |
| a plethora of, a myriad of | many / several / the specific count |
| foster, fostering | encourage / support / produce |
| leverage, leveraging | use / apply |
| harness, harnessing | use / apply |
| bolster, bolstering | support / strengthen |
| garner, garnering | receive / attract |
| showcase, showcasing | show / display / present |
| underscore, underscoring | show / emphasise / mark |
| elucidate | explain / clarify |
| utilize, utilizing | use |
| facilitate | help / allow / enable |
| spearhead | lead / start |
| streamline | simplify / shorten |
| underpin | support / underlie |
| aligns with | matches / agrees with / follows |

### 2.5 Copula avoidance

| Source | Targets |
|---|---|
| serves as a, serves as the | is a / is the |
| stands as a | is a |
| acts as a | is a / works as a |
| functions as a | is a / works as a |
| boasts, features, offers | has / includes |

### 2.6 Structural tells

| Source | Targets |
|---|---|
| not only X but also Y | split into two sentences / X, and Y |
| It is not just about X, it is Y | Y matters more than X / delete the frame |
| from X to Y, with unrelated endpoints | list the actual scope / delete |
| , highlighting the importance of | separate sentence / delete |
| , underscoring the | separate sentence / delete |
| , ensuring that | separate sentence / delete |
| , contributing to | separate sentence / delete |
| , reflecting | separate sentence / delete |
| , showcasing | separate sentence / delete |
| ensuring that | so that / so |
| a multifaceted approach | name the components / delete |
| valuable insights into | findings on / evidence about / delete |
| has been extensively studied | name two or three studies / delete |
| studies have shown that | name the studies / delete |
| it is widely recognized that | name who recognises it / delete |
| many experts believe | name the experts / delete |
| Observers have cited | name the observers / delete |
| Despite these challenges, | name the specific challenge / delete |
| faces several challenges | name them / delete |
| Despite its X, Y faces challenges | name the specific constraint / delete |
| The future of X looks promising | delete / name the next step |
| paves the way for | allows / makes possible |
| at its core, At its core, | delete |
| In light of these findings, | delete / Given these results, |
| Taken together, these results | These results / delete |

## 3. Sentence-level operations

| # | Operation | Detect | Target | Gate |
|---|---|---|---|---|
| S1 | De-stack abstract nouns | the + noun + of + the + noun + of | the context within which organizations must operate becomes organizations' contexts | none |
| S2 | Delete article + noun + of | the amount of, the case of, the characteristics of, the definition of, the issue of, the level of, the nature of, the occurrence of, the system of, the use of, the utilization of | delete without meaning change | none |
| S3 | Concrete subject replacement | abstract subject with a weak verb | the units were connected becomes a sequential work flow linked the units | semantic, not cosmetic. Confirm with the author |
| S4 | Split at a clause boundary | sentence over the profile ceiling with a clause boundary | two complete sentences | never on humanities prose above 40 words; never produce a fragment |
| S5 | Merge choppy sentences | three or more consecutive sentences under 12 words with a shared subject | one sentence with coordination or subordination | none |
| S6 | Convert a participial tail to a finite clause | , -ing at sentence end where the subject is inanimate | separate sentence, or delete | if the tail carries a citation, keep the citation with the claim it was attached to |
| S7 | Reorder a trailing causal or concessive clause | X, since Y / X, while Y / X, although Y at sentence end | move the subordinate clause first | not when the subordinate clause carries a citation |
| S8 | Vary the sentence opener | repeated openers, especially The, It, This, I and additive connectives | preposed participial phrase, by-phrase, with-phrase, when-clause, or a fronted object | none |
| S9 | Change the grammatical subject | the same subject across adjacent sentences | move a prepositional object or a subordinate-clause subject to subject position | none |
| S10 | Reduce nominalization to a finite verb | nominalization density above the profile baseline | the implementation of the policy resulted in a reduction of becomes the policy reduced | not in Results sections |
| S11 | Remove an agentless passive | be + past participle with no by-phrase | active | not in Methods, not in Results, social-science profile only, opt-in |
| S12 | Restore an agentless passive | a first-person agent in a Methods sentence under stem-med | the agentless form | stem-med only |
| S13 | Break a rule-of-three list | A, B, and C with three items of similar length, repeated in a paragraph | two items, four items, or an asymmetric ordering | none |
| S14 | Collapse a stacked adjective run | two or more promotional adjectives before a noun | keep one, or replace with a specific property | none |
| S15 | Delete an unsupported vague attribution | studies have shown, it is widely recognized, many experts believe, observers have cited, industry reports | delete, or insert a citation that already exists in the source | never invent a citation. If it does not exist in the source, delete |

## 4. Paragraph-level operations

| # | Operation | Detect | Target | Gate |
|---|---|---|---|---|
| P1 | Break symmetric paragraph lengths | three or more consecutive paragraphs within 15 percent of each other | expand one with material already in the source, or compress one | never pad with new facts |
| P2 | Remove list-like enumeration inside prose | First, Second, Third, or a colon-introduced inline list | continuous prose with varied transition types | not in humanities argumentative prose |
| P3 | Vary the transition type | two or more additive transitions in one paragraph | one contrast, one consequence, or no explicit transition | never flag a single connective |
| P4 | Remove a section-closing summary | a final sentence that restates the paragraph's opening claim | delete | none |
| P5 | Remove a formulaic challenges paragraph | Despite its X, Y faces several challenges, followed by Despite these challenges | name the specific constraint and its consequence | none |
| P6 | Remove the balanced two-sided paragraph | On the one hand, On the other hand, or an exhaustive both-sides survey | a committed position with one acknowledged counter-consideration | none |
| P7 | Replace abstract claims with the source's own specifics | a paragraph where every subject is abstract | concrete subjects drawn from the source's data, method or citations | never introduce new specifics |

## 5. What never goes in a replacement table

- Contractions, slang, fillers, rhetorical questions.
- Deliberate typos, casing changes, homoglyphs, zero-width characters, whitespace padding.
- A rule that turns Methods passive into first-person active.
- A rule that swaps a repeated term for a synonym.
- A rule that adds hedging, meta-discourse or signposting.
- Any target that requires a fact, number or citation the source does not have.

---

> 附一 Detection principles：English-language detectors · 合并自 aigc-reduce v1.0.3 · 原文件 references/en/detection-principles.md · 2026-12-29 逐字下沉，未改写

# Detection principles: English-language detectors

> Scope: AI-text detectors used by universities, journals and conferences on English prose. Last verified 2026-12-12.
>
> Vendor numbers are vendor claims unless a source is named. Where a claim is load-bearing for this skill, the evidence status is given.

## 1. What each detector scores

| Detector | Unit scored | Threshold | Document score | Minimum length | Excluded from scoring | Anti-rewrite layer |
|---|---|---|---|---|---|---|
| Turnitin, English | Sentence, scored in context with the surrounding text | Undisclosed per-sentence threshold; document scores of 1 to 19 percent are withheld as an asterisk | Share of evaluated sentences above threshold | 300 words of prose, 30,000 maximum | Lists, headers, references and bibliographies, data tables, formulas, code, bullet points | AI paraphraser and bypasser detection, English only, merged into the single AI figure since 2025-08-27 |
| Pangram 4 | Window of 250 to 350 words | Window probability above 0.75 is flagged | Share of windows flagged | Short text degrades | None documented | Humanizer head: document-level four-way classification into human, AI-generated, humanized-AI, mixed |
| GPTZero | Document, then paragraph, then sentence, accuracy falling in that order | Confidence bands | Human-only, mixed, AI-only, plus class probabilities | More text is more accurate | None documented | Paraphraser Shield against paraphrasing and homoglyph attacks |
| Copyleaks | Phrase level and document | Sensitivity modes | Probability | Recommends 350 words or more | None documented | States that it catches spinners and deliberate typos |

The unit matters. A character-level modification rate has no defined meaning against any of these. Changing 40 percent of the characters inside one sentence can leave every sentence and every window exactly where it was.

## 2. Turnitin

From Turnitin's own documentation:

- The model is a transformer trained on word-probability sequences. It "is not explicitly programmed to evaluate specific signals such as 'burstiness,' 'perplexity,' or other individual metrics."
- The score "should not be used as the sole basis for action or a definitive grading measure."
- The claimed false-positive rate of less than 1 percent applies to documents scoring above 20 percent. Scores from 1 to 19 percent are withheld.
- Since 2023-12-06 the model detects AI text run through word spinners. Since 2025-08-27 it detects AI bypasser tools, and those hits are folded into the AI figure. This layer is English only. Turnitin will not name the tools it detects.
- Grammarly's spelling, grammar and punctuation corrections are not targeted. Grammarly's generative features are.
- The English model was updated on 2025-10-14, 2026-02-12 and 2026-10-14. Updates do not retroactively change earlier reports.

Turnitin's named false-positive modes, verbatim:

1. "content without a lot of structural variation"
2. "text that literally repeats itself"
3. "text that has been paraphrased without developing new ideas"
4. generic first and last sentences: "higher incidence of false positive detection in the first few or last few sentences of a document"
5. short documents, where "the prediction will be mostly 'all or nothing'"

These are the only vendor-documented list of what to fix. All five are structural. None is about vocabulary.

## 3. Pangram

- Windows of 250 to 350 words. A window above 0.75 is flagged.
- The humanizer head targets, verbatim: "deliberate typo injection, casing changes, synonym substitution, homoglyph attacks, and transformations produced by services that advertise humanization or AI-detector evasion."
- Measured: humanized text is classified as AI 97.67 percent of the time. Text rewritten by an agent skill built to remove AI writing signs was missed at a rate of 0.430 percent across 10,223 documents.
- Explicitly not humanization: "PDF-extraction errors, copy-and-paste corruption, OCR errors, and encoding or Unicode-normalization problems."

The practical consequence: a document labelled humanized can score worse than an untouched AI document.

## 4. What the evidence says moves a score

**Provenance is the discriminator.** NeurIPS 2026 calibrated Pangram against 12 AI-use scenarios on known-human text, 10 samples each. Proofreading and light copyediting of human text were not flagged "despite a substantial change in the text." Minor human edits to an AI-authored passage were flagged as clearly impermissible. AI completions of 20 percent or less of a document were never flagged. The discriminator is who wrote the underlying prose, not how much it was edited.

**Unguided paraphrase can raise detection, and the direction depends on the detector.** In RAID, synonym substitution raised the detection rate of two of six detectors, a GPT-2-trained RoBERTa from 56.7 to 79.4 percent and Originality from 85.0 to 96.5 percent, and lowered it on the other four, by 3 to 36 points. In Adversarial Paraphrasing, NeurIPS 2025, simple paraphrasing increased the true-positive rate at 1 percent false positives by 8.57 percent on RADAR and 15.03 percent on Fast-DetectGPT.

**Detector-guided paraphrase works, and an agent skill cannot run it.** The same paper reports an average reduction of 87.88 percent when the detector is in the loop. That method is a decoding-time beam search that needs access to token probabilities. An agent rewriting text has no such access.

**Word-level substitution helps zero-shot detectors and barely touches trained ones.** Under two-sided evaluation, Shill and Nandi 2026 found synonym substitution effective on Binoculars, whose true-positive rate at 1 percent false positives fell from 0.74 to 0.30, while trained classifiers were nearly unaffected. Turnitin, GPTZero and Pangram are trained classifiers.

**Light AI polishing of human text is the most penalised behaviour.** Wang and colleagues 2025 took human research letters classified 97 to 100 percent human, ran one ChatGPT-4o pass for "readability and flow", and 75 to 85 percent were reclassified as AI. Karr and colleagues 2026 reproduce the effect at 73.7 to 92.4 percent on published abstracts.

**A full rewrite is the only arm that moved a trained detector in a small pilot run for this project, and it is expensive.** On 12 abstract pairs scored with a RAID-trained DeBERTa-v3-large:

| Arm | Mean score | Still flagged | Cost |
|---|---|---|---|
| No edit | 0.9985 | 12 of 12 | none |
| Deterministic lexical table | 0.9929 | 12 of 12 | none |
| Deterministic structural rules | 0.9979 | 12 of 12 | none |
| Both | 0.9871 | 12 of 12 | none |
| Conservative model rewrite | 0.4212 | 4 of 12 | fails in the humanities |
| Full model rewrite | 0.0512 | 0 of 12 | 0.62 times the length, 67 percent proper-noun retention, 16.3 words per sentence against 25.8 |

The pilot is small: 12 abstracts of 100 to 200 words, one open detector, one model writing both the AI text and the rewrites, not pre-registered. It is not evidence about Turnitin. It is evidence that the Chinese skill's deterministic mechanism, ported to English, moves a trained detector by about 0.01. Its scripts and corpus are not published with this repository.

**The arithmetic of a Turnitin target.** Turnitin's score is a share of sentences. On that definition, taking a document from 70 percent to below 20 percent means flipping about 51 percent of all sentences, or about 73 percent of the flagged ones, at any document length. This is arithmetic on the definition, not a measurement. It assumes every edited sentence leaves the flagged set and that no unflagged sentence is pushed over the threshold, and the second assumption is optimistic. Either way it is a rewrite, not an edit pass.

**Noise.** A rough estimate, not a measurement: on a 5,000-word document of about 250 sentences, ordinary sampling noise alone is around 6 percentage points at a 70 percent score, and around 13 points on 1,000 words. Treat a change of that size as no change. Sentence scores depend on context, so the true band is wider.

## 5. What does not move a score

- **Burstiness engineering.** Turnitin states that burstiness is not evaluated. The measured human-AI gap in sentence-length variation collapses under shortcut control. Forcing long-short alternation is its own regularity.
- **Em dash removal.** Em dashes are near zero in both human and machine abstracts, and the median in human full papers is 0.00 per 1,000 words.
- **Passive to active.** Human academic English uses more agentless passive than GPT-4o, which Reinhart and colleagues 2025 measured at about half the human rate; Llama base models are closer to human rates. Methods passive is a convention.
- **AI vocabulary lists.** In the pilot described in section 4 the existing list fired 0.58 times per AI abstract and 0.42 times per matched human abstract. On RAID abstracts the high tier fired in 3 percent of human and 4 percent of machine texts.
- **Homoglyphs, zero-width characters, whitespace padding, deliberate typos.** Defeated by current detectors, named as humanization signatures, and treated as evidence of intent in an academic-integrity process.

## 6. Discipline baseline

Karr and colleagues 2026 scored 642 published abstracts. Pangram flagged 2.1 percent of chemistry abstracts, 26.6 percent of theology abstracts and 24.1 percent of political science abstracts. The correlate is lexical abstraction, not authorship:

| Feature | Correlation with Pangram score | Correlation with GPTZero score |
|---|---|---|
| Academic Word List token ratio | 0.346 | 0.320 |
| Long-token ratio, 10 characters or more | 0.336 | 0.304 |
| Numeric token ratio | −0.146 | −0.171 |
| Non-alphabetic token ratio | −0.149 | −0.197 |

All p below 0.001. A humanities paper scoring in the twenties is unremarkable for its field. Never tell a humanities author to reduce their academic vocabulary.

## 7. Safe harbours and unsafe practices

| Practice | Detector | Evidence |
|---|---|---|
| Proofreading human text: spelling, punctuation, grammar, citation format | Pangram | Not flagged, 10 samples |
| Light copyediting of human text: clarity, concision, sentence-level polish | Pangram | Not flagged, 10 samples |
| AI completion of 20 percent or less of a document | Pangram | Never flagged, 10 samples |
| Grammarly grammar, spelling and punctuation correction | Turnitin, Copyleaks | Vendor statements |
| Grammarly generative features: drafting, paraphrasing, summarising | Turnitin, Copyleaks | Likely flagged, vendor statements |
| LLM translation of a human draft | Copyleaks | Vendor statement that it can be flagged |
| Minor human edits to an AI-authored passage | Pangram | Flagged, 10 samples |

## 8. What protects a flagged author

Institutions that have moved away from detector scores accept process evidence:

- Version history with a pre-AI checkpoint, a post-AI checkpoint and the final submission. This is what NeurIPS accepted on appeal.
- Drafts, revision history, document metadata.
- Outlines, research notes, source verification.
- In-class writing samples and an oral conference.
- Contrary detector reports. A New York court annulled a finding in January 2026 because the university did not consider two of them.

Observed outcomes: 18 of 60 NeurIPS appellants were overturned. A state university's AI hearings found 33 percent of cases not responsible for lack of corroborating evidence.

## 9. How to report a detector number

- Name the detector, its model-update date and the submission date.
- Say whether the number is a vendor claim, an independent measurement or your own test.
- Give the operating point: true-positive rate at which false-positive rate, where the threshold was fitted, one-sided or two-sided.
- Never convert a number from one detector into a number for another. The same human manuscript scored between 0 and 81 percent across five detectors on the same day.
- Re-baseline the original under the current model before claiming any change.

## Sources

- Turnitin AI writing detection FAQ, AI writing report and model release notes on guides.turnitin.com, fetched 2026-12-10.
- Pangram 4, arXiv:2607.27183.
- NeurIPS 2026 Position Paper Track, blog posts of 2026-06-02 and 2026-12-04.
- Karr and colleagues 2026, arXiv:2608.11256.
- Wang and colleagues 2025, JAAD International 22:23-25.
- Van Vlasselaer and colleagues 2026, International Journal for Educational Integrity 22:16.
- Kobak and colleagues 2025, Science Advances 11(27) eadt3813.
- Reinhart and colleagues 2025, PNAS 122(8) e2422455122.
- Dutta Chowdhury and colleagues, Findings of EMNLP 2026, aclanthology.org/2026.findings-emnlp.1051.
- Shill and Nandi 2026, arXiv:2610.18151.
- RAID, ACL 2024, aclanthology.org/2024.acl-long.674.
- Adversarial Paraphrasing, NeurIPS 2025, arXiv:2506.07001.
- Humanized but Still True, arXiv:2611.00359.
- Liang and colleagues 2023, Patterns 4(7) 100779.

---

> 附二 Positive style contract：English academic rewriting · 合并自 aigc-reduce v1.0.3 · 原文件 references/en/positive-style-academic.md · 2026-12-29 逐字下沉，未改写

# Positive style contract for English academic rewriting

> The Chinese contract in `../positive-style-academic.md` solves one problem: reduction drifts toward colloquial Chinese. The English problem is the same shape but the drift is different. An over-eager editor adds contractions, rhetorical questions, short punchy sentences and em dashes to make prose "sound human". Those are register errors, and current detectors are trained to recognise them as humanization.
>
> This file defines where a rewrite should go. Judge a rewrite by the three-column table in section 3, not by how many words changed.

## 1. Anti-goals

Never, in any profile:

- Do not add contractions, slang, conversational fillers or exclamation marks.
- Do not add rhetorical questions to perform voice.
- Do not perform the em dash. Published prose uses it sparingly; the scanner flags above 2 per 1,000 words in an abstract and 2.1 in a full paper.
- Do not inject deliberate typos, casing changes, homoglyphs or whitespace tricks. These are named humanization signatures and, in an academic process, evidence of intent.
- Do not force first person where the discipline or venue does not use it.
- Do not manufacture burstiness by chopping sentences into fragments. A fragment is not a short sentence.
- Do not add facts, data, citations or references that are not in the source.
- Do not introduce synonym cycling on a term that the source uses consistently.
- Do not change a statistic's leading zero, decimal count, bracket type or italic status.
- Do not move a citation marker, note marker, figure label or equation number.
- Do not convert prose into bullet points. Turnitin removes lists from its denominator, so this lowers a score without improving the writing. It is a metric exploit.
- Do not push register up either. Generic academic hedging and meta-discourse are themselves machine signals.

## 2. Positive targets

1. **Specificity over abstraction.** Replace a claim that could be about anything with the claim this paper is making, using material already in the source.
2. **Concrete subjects.** Prefer a sentence whose subject is a thing, a person, a study or a number over one whose subject is "the context", "the role of" or "the nature of".
3. **Asymmetric emphasis.** Human arguments have a main claim and subordinate concessions. Machine prose gives every point equal weight.
4. **Varied sentence architecture, every sentence complete.** Subordination, apposition, a parenthetical, a short sentence that lands a point. The scanner's sentence-length spread is a useful check; fragments are not.
5. **Functional signposting.** A sentence that states what the next section argues is fine. "The remainder of this paper is organized as follows" is the highest-risk sentence in the genre.
6. **One term, one name.** Reuse the established term. Repetition is correct; elegance is not.
7. **Commitment where the evidence allows it.** Say what the result supports and what it does not, without hedging every clause.
8. **Quotation integrated grammatically.** Lead-in, quotation, citation, commentary. Never a dropped quotation standing as its own sentence.

## 3. Three-column table

Left is under-reduced, still machine-shaped. Middle is over-colloquial, which fails human review. Right is the target and must survive a journal copy-editor.

| # | Scene | Under-reduced | Over-colloquial | Just right |
|---|---|---|---|---|
| 1 | Background opening | In recent years, with the rapid development of artificial intelligence, this field has attracted widespread attention. | AI is everywhere now and everyone is working on it. | Since 2020, annual publications on this topic have roughly tripled, and most of the growth is in the medical-imaging subfield. |
| 2 | Result statement | The experimental results fully verify the effectiveness of the proposed method. | You can tell right away that this method works. | Across all three datasets the method's F1 exceeded the strongest baseline, by 2.1 points on the smallest set. |
| 3 | Attribution | The above differences can be attributed to the combined effect of multiple factors. | Basically a bunch of things add up. | Two factors account for most of the gap: uneven sample composition and redundant features in the second block. |
| 4 | Difficulty | The complexity of this problem cannot be ignored. | This is harder than it looks. | The problem couples three variables, so no closed-form solution is available and we resort to numerical search. |
| 5 | Method | Through a series of carefully designed steps, the goal was achieved. | We chipped away at it and hit a few walls on the way. | Preprocessing ran in three passes: denoising, normalisation, then feature selection. |
| 6 | Limitation | Although achievements have been made, this study still has certain limitations. | Of course this method is not a silver bullet. | All runs were on a single GPU with a 4 GB memory cap, so behaviour at larger batch sizes is untested. |
| 7 | Inference | This undoubtedly proves the correctness of the hypothesis. | We are pretty sure this is right. | The results are consistent with the hypothesis, though the sample is small and replication would settle it. |
| 8 | Outlook | In the future, this field will surely usher in broad prospects. | This is going to be huge. | The next step is to extend the method to multimodal inputs and check whether it transfers across instruments. |
| 9 | Literature review | Numerous studies have been conducted on this topic and have yielded valuable insights. | A ton of people have looked at this. | Three lines of work bear on the question: measurement validity in the 1990s, the replication wave after 2015, and the recent meta-analyses. |
| 10 | Definition | Resilience plays a crucial role in organisational performance. | Resilience is a big deal for how well a company does. | We take resilience to mean the capacity to absorb a supply shock and return to within 10 percent of baseline output within two quarters. |
| 11 | Signposting | The remainder of this paper is organized as follows. Section 2 reviews the literature. | Here is the roadmap for what comes next. | Section 2 sets out the measurement problem; Section 3 describes the data. |
| 12 | Transition | Moreover, the results are consistent with prior work. Furthermore, they extend it. | On top of that, it also fits with what others found, and then some. | The results agree with two earlier trials, and extend them to the case where the treatment is delayed. |
| 13 | Hedged claim | These findings may potentially suggest that there could be a relationship. | It kind of looks like there might be something there. | The pattern is consistent with a relationship, but the confidence interval is wide and we do not treat it as established. |
| 14 | Authorial position, humanities | It can be argued that the spatial metaphors reveal an anxiety. | I am going to say that the space stuff shows they were worried. | I read the novel's spatial metaphors as registering an anxiety about institutional permanence, and the third chapter is where that anxiety is sharpest. |
| 15 | Methods, STEM | We performed the assay and then we measured the absorbance and we recorded the results. | We ran the test and then had a look at the numbers. | Samples were incubated at 37 C for 24 h, and absorbance was read at 450 nm. |

## 4. Discipline profiles

Pick one before editing. Each is overridable by the user or the venue.

### stem-med

- Structure: IMRaD with section headings.
- Sentence length: centre about 28 words, normal band 20 to 40.
- Voice in Methods: past tense; passive and agentless constructions are correct. Do not rewrite them.
- Voice elsewhere: active preferred, passive acceptable.
- First person: "we" allowed; singular "I" strongly disfavoured.
- Hedging: moderate, mostly in Discussion.
- Splitting: allowed at clause boundaries above about 40 words.
- Lists: acceptable in Methods and Results.
- Direct questions: not used.
- Common false positives: passive in Methods, nominalization in Results, causal "since".

### social-science

- Structure: IMRaD or thematic; APA 7 author-date.
- Sentence length: centre 28 to 30 words, band 18 to 42.
- Voice: active preferred; passive not prohibited.
- First person: "we" and "I" allowed, and preferred over "the researcher".
- Hedging: high.
- Anthropomorphism: avoid "the study found" and "the literature shows"; "the data suggest" is fine.
- Lists: acceptable, but prose is preferred for an argument.
- Common false positives: first person, hedged inference, causal "since".

### humanities

- Structure: thesis-driven, often with no section headings; transitions carry the structure.
- Sentence length: centre about 30 words, upper band to 45 or more; subordination is normal.
- Voice: active, interpretive.
- First person: "I argue", "I read", "I want to suggest" are standard in published work.
- Hedging: committed claims more than hedges; hedges for interpretive caution.
- Citation: Chicago notes-bibliography or MLA; archival and manuscript citation is common.
- Lists: not used inside argumentative prose.
- Direct questions: ones already in the source may stay in this profile. Do not add new ones.
- Common false positives: long subordinated sentences, singular first person, nominalization.

### course-paper

- Sentence length: 15 to 22 words per teaching guides, 25-word soft ceiling.
- Voice: whatever the instructor requires; default impersonal third person.
- Contractions: never.
- Lists: acceptable if the instructor allows.
- This profile is for student work, not journal articles.

## 5. Non-native English: what not to correct

The target is authentic, register-appropriate prose, not native-like prose. Never push an author toward phrasing they could not defend in an oral exam. That is the cue that flags translated and polished work.

Never correct:

- Restricted but correct vocabulary. A smaller, well-attested lexicon is authentic.
- Well-attested, non-idiomatic constructions.
- Methods passive and impersonal voice.
- Sentence-length uniformity that reflects a deliberate plain style.
- Non-canonical but grammatical syntax.
- Terminology consistency.
- Direct, unhedged statements where the discipline expects directness.

Do correct, because these are errors rather than identity:

- Wrong collocations: "do a research", "make an experiment", "get a conclusion".
- Redundancy: "rise up", "repeat again", "due to the fact that".
- Missing subjects in sentences calqued from subject-less constructions.
- Over-nominalization: "make an analysis of" becomes "analyze".
- Over-nested relative clauses that obscure the claim.
- Register errors: contractions, slang, conversational fillers.
- Culture-bound framing such as "at home and abroad" or "our country".

## 6. Final check

Before handing back a paragraph, answer:

1. Did any contraction, slang, filler, exclamation mark or rhetorical question appear that was not in the source?
2. Is every sentence a complete sentence?
3. Is the term for each concept the same one the source uses?
4. Has the discipline's vocabulary been preserved rather than simplified?
5. Did anything get added that is not in the source: a fact, a number, a citation, an operational detail?
6. Does the paragraph still read as the same register as the rest of the paper?
7. If a more natural phrasing would require informality, is the formal version kept?

Any answer that fails means the paragraph goes back to the formal version. Register is a hard floor. It outranks the score.

---

> 附三 Protected spans：English pre-rewrite checklist · 合并自 aigc-reduce v1.0.3 · 原文件 references/en/protected-spans.md · 2026-12-29 逐字下沉，未改写

# Protected spans: English pre-rewrite checklist

> Rewriting changes how a thing is said, never what is said. The spans below are atomic. They must survive every round byte-identical.
>
> This is the English counterpart of `../protected-spans.md`. It is longer because English citation systems, statistical notation and archival references carry more machine-checkable structure than Chinese ones, and because audited humanizer tools changed or dropped a checkable number, name, date or quoted span in 35 to 65 percent of the documents that contained one.

## Core rule

**Never add a fact, a datum, a source or a reference that the original does not contain.**

If a sentence can only be made natural by changing a protected span, keep the original sentence. A fabricated citation or a changed p value is an integrity problem. An awkward sentence is a style problem.

## 1. In-text citations

| System | Forms |
|---|---|
| APA 7 author-date | (Zhang, 2021); (Zhang & Li, 2021); (Zhang et al., 2021) |
| APA narrative | Zhang (2021); Zhang and Li (2021) |
| MLA 9 author-page | (Zhang 42); (Zhang and Li 42-44); (42) |
| Chicago author-date | (Zhang 2021, 42) |
| Chicago notes | superscript or bracketed note number, after punctuation |
| IEEE and Vancouver | [1]; [3-5]; [3, 7, 9] |
| Harvard | (Zhang, 2021: 42) |
| Bluebook legal | Case v. Case, volume reporter page (court year); 42 U.S.C. section 1983 |
| Archival | Box 15, Folder 19, Collection Name, Repository Name, Location |
| Scripture | (Gen. 1.1); (John 3.16); (New Jerusalem Bible, Prov. 15.1); (The Qur'an Joseph 12:69) |
| Classical, by division | (4.2.148-49); (Od. 7.126); (8.21-25); (lines 5-8) |
| Manuscript | (88; ch. 4) |

Rules:

- Never move a citation marker to a different clause.
- Never renumber a note.
- Never add a citation that is not in the source.
- Never turn a direct quotation into a paraphrase and put it back inside quotation marks.
- Archival element order varies by repository and between note and bibliography form. Never reorder what the source already has.

## 2. Identifiers

DOI, URL including query string, ISBN, ISSN, arXiv ID, PMID, accession number, trial registration number, repository call number, finding-aid identifier. Copy, never retype.

## 3. Statistical notation

| Element | Forms |
|---|---|
| p values | p = .032; p < .001; p = .015 |
| F | F(2, 45) = 3.12; F(1, 120) = 4.01, p = .047 |
| t | t(34) = 2.10, p = .043 |
| r and R | r = .42; R = .31; R-squared = .24 |
| chi-square | chi-squared(2, N = 150) = 8.34, p = .015 |
| confidence interval | 95% CI [1.2, 3.4], square brackets, never parentheses |
| effect sizes | d = 0.55; eta-squared = .12; OR = 1.8; Cramer's V = .24 |

Rules:

- Never add or drop a leading zero.
- Never change the number of decimals.
- Never change a bracket type.
- Never change italic status. APA 7 italicises Latin-letter symbols such as p, r, t, F, M and SD, and Greek effect-size symbols such as beta, eta-squared, omega-squared and chi-squared; df, CI, OR, ANOVA, RMSEA and CFI are not italic. If the source is already consistent, keep its convention.
- Never write p = .000. The correct form is p < .001.
- Keep the spacing around operators exactly as the source has it.

## 4. Figures, tables, equations, appendices

Fig. 4; Figure 4; Table 2; Eq. (2); Equation 5; Appendix A; Scheme 3; Box 1.

Never renumber. Never move a label away from the thing it refers to. "As shown in Fig. 3" must still point at Figure 3.

## 5. Mathematics, LaTeX and units

Inline and display math, variable symbols, subscripts and superscripts, `\begin{...}...\end{...}` blocks, aligned environments, macro definitions. Units and significant figures: 12.3 %, +/- 15 min, 4 C, 450 nm, 37 C.

Never round a significant figure. Never convert a unit. Never "tidy" a formula.

## 6. Quotation

Direct quotations, block quotes, interview excerpts, participant pseudonyms, ellipses and bracketed interpolations inside quotations, statutory and treaty text, court holdings, regulation numbers, verse lineation and line breaks.

Quoted spans are the highest-risk category: the humanizer audit found most of the changes to quoted material. Treat every quoted span as a hard gate.

## 7. Terminology and proper nouns

Established terms; theorem and law names; standard numbers such as ISO 9001; proper nouns; institution names; instrument and software names with versions; chemical names; gene and protein symbols; taxonomic binomials.

Never introduce synonym cycling on a term the source repeats.

## 8. Latin and discipline abbreviations

e.g.; i.e.; cf.; et al.; viz.; sic; vs.; ca.; s.d.; ibid.; op. cit.

Preserve them. Never expand or contract. They are not informality violations, and guidance on e.g. and i.e. is contested across venues. Flag only as a style note when the venue has a rule.

## 9. Discipline-specific verbatim material

| Field | Material |
|---|---|
| STEM Methods | reagent concentrations, instrument settings, protocol steps, catalogue and lot numbers, ethics approval numbers and dates |
| Medicine | trial registration numbers, CONSORT and PRISMA item references, structured-abstract moves |
| Law | case names, reporter citations, statute numbers, pinpoint citations |
| Humanities | archival box and folder, manuscript shelfmarks, edition and translation details, verse line numbers |
| Social science | instrument names and item wording, scale anchors, pre-registration links |

## 10. Constructions that are register, not AI traces

- Agentless passive in Methods and Results.
- Nominalization in Results and Discussion.
- Standard section headings and IMRaD labels.
- Structured-abstract labels: Background, Objective, Methods, Results, Conclusions.
- Paper-map sentences in venues that expect one.

## Pre-rewrite checklist

- [ ] Every in-text citation marked, including note markers.
- [ ] Every DOI, URL, accession number and registration number marked.
- [ ] Every statistical expression marked, with leading zero and bracket type noted.
- [ ] Every figure, table, equation and appendix label marked.
- [ ] Every LaTeX and math span marked.
- [ ] Every quotation, block quote and interview excerpt marked.
- [ ] The paper's terminology list captured, so that no term gets cycled.
- [ ] The discipline profile chosen.
- [ ] Confirmed: no fact, datum, citation or reference will be added.

## Machine gate

`scripts/fact_gate_en.py` extracts the checkable units from a text and compares two versions. Run it on the original and on every candidate rewrite. Any lost number, date, citation, Latin abbreviation, label or acronym fails the round, and so does any lost quotation that sits between quote marks.

```bash
python3 scripts/fact_gate_en.py original.txt rewritten.txt --json
```

What the gate sees: statistical expressions, identifiers, labels, citations, lower-case Latin abbreviations, dates, numbers, upper-case acronyms, and quotations of up to 1,500 characters between straight or curly quote marks, across line breaks.

What it does not see, and the reading audit has to cover:

- An indented block quotation that has no quote marks. Pass its opening words with `--entity`, or check it by hand.
- A quotation whose marks were removed while its words stayed. The words then read as ordinary prose, and nothing is reported as lost.
- Position. A citation moved into another clause is not a loss. The gate says so in its own output.
- Italic status, superscript note numbers, figures and tables.

The model layer adds domain entities it recognises: named methods, instruments, datasets, institutions, proper nouns. The script cannot see those, so the model must list them and pass them with `--entity`.

---

> 附四 Deep AI patterns：English academic prose · 合并自 aigc-reduce v1.0.3 · 原文件 references/en/ai-patterns.md · 2026-12-29 逐字下沉，未改写

# Deep AI patterns in English academic prose

> These patterns go beyond what the scanner's thresholds catch. They are the things a trained classifier and a human reviewer both notice. Each entry gives what to look for and what to do.
>
> The patterns are ordered by how much evidence stands behind them. The last two sections are as important as the first: over-correction and artifacts.

## 1. Low structural variation

**What it is.** Section architecture, paragraph lengths and sentence rhythm that are too regular.

**Detect.** Three or more consecutive paragraphs within 15 percent of each other in length. Sentence-length spread p90/p10 below 2.8 in a full paper. The same opener on consecutive sentences.

**Fix.** P1, P5, S5 and S8 in `replacement-tables.md`. Expand the paragraph with the most to say, compress the one with the least, merge a run of short sentences, vary openers.

**Evidence.** Turnitin names "content without a lot of structural variation" as its first false-positive mode. Document structure alone reaches 0.932 AUROC on RAID, above every detector evaluated in the EMNLP 2026 formatting study.

## 2. Literal self-repetition

**What it is.** The same phrase, clause or claim appearing more than once with different words around it.

**Detect.** A sentence that restates the paragraph's opening claim as its closing sentence. The same three-item list twice in one section.

**Fix.** Delete the restatement. Keep one instance of the list.

**Evidence.** Turnitin names "text that literally repeats itself" as its second false-positive mode.

## 3. Paraphrase without new ideas

**What it is.** A sentence that rewords the previous one without adding a fact, a qualification or a step in the argument.

**Detect.** Two adjacent sentences with high lexical overlap and no new content word.

**Fix.** Merge them, or delete the second. If the second sentence carries a real qualification, make that qualification the point of the sentence.

**Evidence.** Turnitin names "text that has been paraphrased without developing new ideas" as its third false-positive mode. This is also exactly what a synonym-swap pass produces.

## 4. Generic opening and closing sentences

**What it is.** An introduction or conclusion sentence that could open or close any paper in the field.

**Detect.** The first two and last two sentences of the document and of each section. "In recent years, with the rapid development of..." "In conclusion, this paper has..." "The future of this field looks promising."

**Fix.** Replace with the specific claim, or delete. See the concluding frames in section 2.3 of the replacement tables, from "In conclusion," to "In the realm of", and the outlook row "The future of X looks promising" in section 2.6.

**Evidence.** Turnitin's 2023-05-24 release note names generic first and last sentences as a false-positive hot spot.

## 5. Meta-discourse frames and stage labelling

**What it is.** The text narrating its own structure instead of making its argument.

**Detect.** "It is important to note that", "It is worth noting that", "This paper aims to", "The remainder of this paper is organized as follows", "In conclusion", "Overall", "Taken together".

**Fix.** Delete the frame and keep the claim. Keep signposting only where it tells the reader what is coming and the venue expects it.

**Evidence.** Fires in 5 percent of human abstracts against 24 percent of machine abstracts on RAID. Human academic writing has more metadiscourse than ChatGPT overall, so this is about frames that add nothing, not about signposting as such.

## 6. Participial -ing tails

**What it is.** A sentence that ends with a comma and an -ing clause that comments on the main clause instead of advancing it.

**Detect.** ", highlighting the importance of...", ", underscoring the...", ", ensuring that...", ", contributing to...", ", reflecting...", ", showcasing...".

**Fix.** Make it a separate sentence, or delete it. If it states a real consequence, say the consequence.

**Evidence.** Instruction-tuned models use present participial clauses at 2 to 5 times the human rate; GPT-4o at 5.3 times, d = 1.38.

## 7. Noun and preposition stacks

**What it is.** Abstract nouns chained by "of" and "the": "the role of the nature of the context within which".

**Detect.** the + noun + of + the + noun + of. ChatGPT prefers noun + preposition bundles such as "the role of" and "the advantage of" over clause-based bundles.

**Fix.** S1 and S2 in the replacement tables. Name the actor and the action.

## 8. Nominalization

**What it is.** Verbs turned into -tion, -ment, -ity, -ance, -ence nouns.

**Detect.** Density outside the human band of 38.6 to 87.0 per 1,000 words in a full paper.

**Fix.** S10, except in Results sections where nominalization is standard.

**Evidence.** Instruction-tuned models use nominalizations at 1.5 to 2 times the human rate, and GPT-4o at 2.1 times.

## 9. "That" clause as subject

**What it is.** A sentence that starts with "That" as a subject: "That the sample was small is unsurprising."

**Detect.** Sentence-initial "That" followed by a lowercase word.

**Fix.** Start with the real subject.

**Evidence.** 2.6 times the human rate, d = 0.77.

## 10. Copula avoidance

**What it is.** Elaborate constructions where "is" would do: "serves as a", "stands as a", "acts as a", "functions as a", "boasts", "features", "offers".

**Fix.** Use "is", "are", "has".

## 11. Negative parallelism

**What it is.** "Not only X but also Y", "It is not just about X, it is Y", "no A, no B, just C".

**Fix.** State the positive claim. Two sentences, or "X and Y".

## 12. False ranges

**What it is.** "From X to Y" where X and Y are not on a meaningful scale.

**Detect.** "from theory to practice", "from macro to micro", "from the individual to the institution".

**Fix.** List the actual scope.

## 13. Rule of three

**What it is.** Arguments forced into groups of three, with items of similar shape.

**Detect.** "A, B, and C" where the three items have the same length and grammatical form, repeated in a paragraph.

**Fix.** Two items, four items, or one item as a clause and the others as phrases.

**Evidence.** Phrasal coordination at 1.9 times the human rate. Triples are also ordinary academic prose, so the scanner flags only above the human 90th percentile.

## 14. Significance inflation

**What it is.** Ordinary facts wrapped in "crucial", "pivotal", "paramount", "a testament to", "has garnered significant attention".

**Detect.** Delete the modifier. If the meaning is unchanged, the modifier was inflation.

**Fix.** Replace with the specific consequence, or delete.

## 15. Synonym cycling

**What it is.** The same object or measure called by three different names across a paper.

**Detect.** "gel", "colloid", "hydrogel" for one material; "hardness", "firmness", "resistance to deformation" for one measure.

**Fix.** One term, used throughout. Do not create cycling in the other direction either.

## 16. Vague attribution

**What it is.** "Studies have shown", "It is widely recognized", "Many experts believe", "Observers have cited", with no citation.

**Fix.** Name the studies, or delete. Never invent a citation. If the source has no citation for the claim, the claim goes.

## 17. Formulaic challenges and conclusions

**What it is.** "Despite its X, Y faces several challenges. Despite these challenges..." and "The future of X looks promising."

**Fix.** P5 and the outlook rows in the replacement tables. Name the specific constraint and the specific consequence.

## 18. Over-correction: the humanizer signature

**What it is.** An edit that makes the text look human by making it worse.

**Detect.** Contractions, slang, fillers, rhetorical questions, exclamation marks, em dashes stacked for rhythm, fragments, deliberate typos, casing changes, homoglyphs, zero-width characters, whitespace padding.

**Fix.** Revert. These are register errors, and Pangram's humanizer head names typo injection, casing changes, synonym substitution and homoglyph attacks as the transformations it is trained to catch.

**Evidence.** In the Karr study, a commercial humanizer moved the text in the opposite direction of the register floor: academic vocabulary down, long words down, word count up. Pangram 4 classifies humanized text as AI 97.67 percent of the time.

## 19. Artifacts

**What it is.** Leftovers from a chatbot or a citation tool.

**Detect.** `oaicite`, `turn0search0`, `contentReference`, `[cite: 3]`, `utm_source=chatgpt.com`, "I hope this helps", "Certainly!", "[insert citation]", "2026-xx-xx", "example.com/source1".

**Fix.** Remove. No human types these, so they are unambiguous evidence of machine processing. The scanner reports them as a flag, not as a score.

## Do not flag

These are features of human academic writing. A scanner or an editor that treats them as AI traces produces the false positives users complain about.

- **Passive voice in Methods and Results.** Convention, and human text uses more agentless passive than machine text.
- **Nominalization in Results and Discussion.** Standard.
- **First person in the humanities and social sciences.** "I argue" is standard in published work.
- **Short sentences.** Human text has more of them than machine text. Never edit them away.
- **A single connective.** "Moreover" once in a paper is ordinary.
- **Latin abbreviations.** e.g., i.e., cf., et al., viz., sic, vs., ca., ibid., op. cit. Preserve them; never expand or contract. Guidance on e.g. and i.e. is contested across venues.
- **Plain or restricted vocabulary.** A smaller, well-attested lexicon is authentic, especially for non-native writers.
- **Perfect grammar.** Wikipedia's guide lists it as an ineffective indicator.
- **Bland prose on its own.** Ineffective as an indicator.
- **A repeated term.** Consistency, not a defect.
- **"It is important to note" on its own.** Corpus work found students using clause-based bundles like this more than ChatGPT. Soft-flag it; the real tell is the noun and preposition stack behind it.
- **Structured-abstract labels** and standard IMRaD headings.
- **A paper map in a venue that expects one.**

## Sources

- Turnitin AI writing report and FAQ, for the named false-positive modes.
- Dutta Chowdhury and colleagues, Findings of EMNLP 2026, for the surface-form evidence.
- Reinhart and colleagues 2025, PNAS 122(8) e2422455122, for participial clauses, nominalization, that-clauses, phrasal coordination and agentless passive.
- Kobak and colleagues 2025, Science Advances 11(27) eadt3813, for excess vocabulary.
- Pangram 4, arXiv:2607.27183, for the humanization signature list.
- Karr and colleagues 2026, arXiv:2608.11256, for the humanizer shift and the discipline baseline.
- Wikipedia, "Signs of AI writing", for the ineffective-indicator list.

---

> 附五 Word lists, phrase lists and thresholds · 合并自 aigc-reduce v1.0.3 · 原文件 references/en/wordlists.md · 2026-12-29 逐字下沉，未改写

# English word lists, phrase lists and thresholds

> This file documents every list and threshold in `scripts/aigc_scan_en.py`. The Chinese track's older `../english-wordlists.md` describes the four English dimensions inside `aigc_scan.py` and is kept for that script only.
>
> Three directions, never mixed:
>
> - **AI trace**: the text still looks machine-made. Keep reducing.
> - **Register violation**: an editor pushed the text too far. Fix it back to formal prose.
> - **Advisory**: worth knowing, no threshold, no flag.

## 1. Style words with a threshold

### 1.1 High tier

delve, delves, delved, delving, tapestry, testament, underscore, underscores, underscored, underscoring, showcase, showcases, showcased, showcasing, intricate, intricacies, intricacy, intricately, meticulous, meticulously, meticulousness, commendable, commendably, multifaceted, nuanced, nuances, seamless, seamlessly, unparalleled, garner, garnered, garnering, bolster, bolstered, bolstering, interplay, elucidate, elucidates, elucidating, elucidation, noteworthy, invaluable, vibrant, pivotal, realm, realms, myriad, plethora, holistic, transformative, groundbreaking, poised, burgeoning.

Flag: any hit, in abstracts and in full papers. Human full papers have a 90th percentile of 0.00.

Evidence status, stated plainly: this list comes from the 2024 preprint of Kobak and colleagues and from Wikipedia's guide. The published version, Science Advances 2025, revised the headline numbers: delves 28.0, underscores 13.8, showcasing 10.7, with 379 excess style words in 2024, 66 percent verbs and 14 percent adjectives. The delve signal has since decayed from 39.5 times the expected rate at its 2024 peak to 8.0 times by mid-2025. Nine words in this list are not in Kobak's list at all: tapestry, testament, vibrant, showcase, intricacy, meticulousness, commendably, garner, elucidation. On RAID abstracts the list fired in 3 percent of human texts and 4 percent of machine texts. In the 12-abstract pilot described in `detection-principles.md` it fired 0.58 times per AI abstract and 0.42 times per matched human abstract.

Read the flag as a style signal, not a detection signal.

### 1.2 Mid tier

foster, fosters, fostering, harness, harnesses, harnessing, leverage, leverages, leveraging, leveraged, crucial, comprehensive, notable, notably, utilize, utilizes, utilized, utilizing, utilization, cutting-edge, enhance, enhances, enhanced, enhancing, facilitate, facilitates, facilitating, streamline, streamlined, streamlining, robust, vital, paramount, synergy, empower, empowers, elevate, elevates, unlock, unlocks, unlocking, landscape, navigate, navigating, journey, endeavor, endeavors, endeavour, endeavours.

Flag: above 6.6 per 1,000 words in an abstract, above 4.5 in a full paper.

These are ordinary academic words that models prefer. The edit is to use the plainer, more precise word, not to avoid the concept. "Landscape", "navigate" and "journey" are figurative uses that a regex cannot tell apart from literal ones.

## 2. Kobak tiers, recomputed, advisory only

These tiers are a recomputation from the authors' raw count matrix, following the formula in the paper. It was done for this documentation, so treat the exact membership of each tier as approximate. The tiers are reported as densities with no threshold.

Method, for each word and year: p is the count plus one over the number of abstracts plus one; q is p for 2022 plus twice the rise from 2021 to 2022, when that rise is positive; r is p for 2024 divided by q; delta is p for 2024 minus q. R1 is r of 5 or more, R2 is r from 3 to under 5, D2 is delta of 0.010 or more.

**Ratio tier R1, r at least 5, rare and decaying.** delves, underscores, delved, showcasing, meticulously, delve, intricacies, underscoring, intricate, surpassing, delving, commendable, underscore, excels, garnered, underscored, intricately, realm.

**Ratio tier R2, r from 3 to 5.** encompassed, renowned, grappling, groundbreaking, emphasizing, encompassing, necessitating, offering, revolutionizing, aligning, revolutionize, formidable, showcases, consolidates, emphasising, showcased, surpasses, bolstering, comprehending, endeavors, advancements, heightened, expediting, overlooking, escalating, notable, unveiled, stands, aiding, holds, pioneers, scrutinizing, emerges, pinpointed, fostering, meticulous, advocating, adept, discernible, leveraging, seamlessly, encompass, pivotal.

**Delta tier D1, the authors' ten-word common set.** across, additionally, comprehensive, crucial, enhancing, exhibited, insights, notably, particularly, within.

**Delta tier D2, delta at least 0.010 and replaceable without loss.** additionally, crucial, exhibited, insights, particularly, across, comprehensive, enhance, challenges, notably, enhancing, employed, valuable, strategies, remains, highlights, diverse, offering, highlighting, despite, offers, promising, address, utilizing, thereby, aims, distinct, pivotal, primarily, substantial, effectively, specifically, potentially, techniques, innovative, elevated, precise, employing, enhances, subsequently, contributes, prevalent, facilitating, poses, enabling, elucidate, incorporating, limitations, encompassing, assessments, integrating, capabilities, ultimately, conversely, predominantly, consequently, advancing, leveraging, emphasizes.

**Do not tier as markers.** these, this, while, through, into, including, their, both, using, like, need, research, impact, approach, demonstrated, revealed, outcomes, conditions, conducted, observed, identified, resulting, role, primary, individuals.

## 3. Other-source style words, advisory only

tapestry, testament, vibrant, showcase, intricacy, meticulousness, commendably, garner, elucidation, foster, fosters, leverage, leverages, leveraged, myriad, plethora, holistic, utilize, utilizes, utilization, cutting-edge, navigate, navigating, journey, bolster, bolstered, bolstering, interplay, multifaceted, nuanced, nuance, noteworthy, invaluable, unparalleled, poised, transformative, harness, harnesses, harnessing, seamless, burgeoning, paramount, synergy, empower, elevate, unlock, streamline, endeavor, endeavours, vital, robust.

From Wikipedia's guide and Liang and colleagues 2024. Not in Kobak's excess-vocabulary list. No measured detection signal.

## 4. Phrase templates

Flag: above 3.9 per 1,000 words in an abstract, above 0.76 in a full paper.

it is important to note, it is worth noting, it is worth mentioning, it should be noted, it is crucial to, it is essential to, it is clear that, it is evident that, it is obvious that, in today's fast-paced world, in today's digital age, in the ever-evolving, in the ever-changing, when it comes to, navigating the landscape, navigate the complexities, a testament to, plays a pivotal role, plays a crucial role, plays a key role, plays an important role, underscore the importance, underscores the importance, the transformative power of, seamless integration, rich tapestry, treasure trove, embark on a journey, setting the stage for, left an indelible mark, stands as a, serves as a, acts as a, functions as a, a wide range of, a broad range of, a variety of, in conclusion, in summary, in essence, to summarize, in the realm of, in the landscape of, the landscape of, at the forefront of, a double-edged sword, paradigm shift, shed light on, sheds light on, pave the way for, paves the way for, paving the way for, open up new avenues, new avenues for, hold great promise, holds great promise, has garnered significant attention, garnered significant attention, has attracted considerable attention, of paramount importance, is of great significance, has profound implications, a comprehensive understanding, a holistic approach, an integral part of, an indispensable part of, in light of these findings, taken together, these, collectively, these findings, these findings suggest that, further research is needed, future research should, more research is needed, warrants further investigation, remains an open question, remains poorly understood, little is known about, has been widely used, has been extensively studied, has attracted much attention, as a result, as a consequence, in addition to, on the other hand, by contrast, in contrast to.

Two entries contain a comma of their own: `taken together, these` and `collectively, these findings`. The list mixes strong templates with ordinary connectives such as "as a result" and "on the other hand". Its measured discrimination is weak, AUC 0.548 on abstracts. The threshold is the human 90th percentile, so expect about one flag in ten on human text.

## 5. Meta-discourse frames

Flag: any hit in an abstract or block, above 1.0 per 1,000 words in a full paper.

it is important to note, it is worth noting, it should be noted, it is worth mentioning, it is interesting to note, it must be emphasized, it is necessary to, it is essential to, it is crucial to, it is critical to, it is useful to, it is helpful to, it is appropriate to, it is reasonable to, in conclusion, in summary, to summarize, to conclude, in essence, overall, ultimately, all in all, in short, taken together, collectively, in light of these findings, these findings suggest, these results suggest, these results indicate, our findings suggest.

## 6. Sentence-initial connectives

**Flagged as LLM habits**, above 5.9 per 1,000 words in an abstract, above 2.0 in a full paper: moreover, furthermore, additionally, notably, importantly, crucially, interestingly, ultimately, consequently, overall, in addition, in conclusion, in summary, in essence, significantly, remarkably, surprisingly, in fact, indeed.

**Ordinary connectives**, soft flag below 1.0 per 1,000 in an abstract, below 0.4 in a full paper: therefore, thus, hence, however, nevertheless, nonetheless, meanwhile, subsequently, specifically, particularly, firstly, secondly, thirdly, finally, lastly, similarly, likewise, correspondingly, conversely, instead, further, also, in contrast, by contrast, as a result, as a consequence, on the other hand, that is, for example, for instance, in other words, in general, in practice, in turn, in particular, in short.

A single connective is never a finding.

## 7. Hedging devices

Flag below 2.0 per 1,000 words. Machine text hedges less than human text, which is the opposite of the usual assumption.

may, might, could, would, possibly, perhaps, likely, unlikely, probably, appear, appears, appeared, seem, seems, seemed, suggest, suggests, suggested, indicate, indicates, indicated, tend, tends, tended, assume, assumes, assumed, estimate, estimates, estimated, generally, typically, usually, relatively, somewhat, slightly, approximately, roughly, almost, nearly, arguably, presumably, plausibly, conceivably, potentially, possible, probable, presumable, in general, in most cases, to some extent, in part, partly, it seems, it appears, to a certain extent, broadly, largely, mostly, often, sometimes, occasionally, rarely, seldom.

Known false positives: "may" as a month or a surname, "likely" as an adjective.

## 8. Unsourced appeals to authority, advisory

studies show, studies have shown, research shows, research suggests, research indicates, experts say, experts agree, experts believe, it is widely believed, it is generally believed, it is commonly believed, it is widely accepted, it is generally accepted, some argue, some researchers argue, many believe, many researchers believe, it has been suggested that, it has been argued that, it is well known that, it is known that, there is evidence that, a growing body of, considerable attention has been.

Pair each hit with the sentence's citation. If there is none, give a source that already exists in the paper or delete the appeal.

## 9. Register lists

These are violations, not AI traces.

**Contractions.** Every form: can't, don't, isn't, won't, they're, we've, I'll, it's, that's, there's, let's, I'm. Possessives such as "the model's" are not matched.

**Slang.** gonna, wanna, kinda, gotta, lemme, dunno, y'all, outta, lotta, lol, lmao, omg, tbh, imo, imho, btw, fyi, sus, lit, no cap, cringe, vibes, low-key, lowkey, level up, bounce ideas, hit the books, all-nighter, went nuts.

**Exclamation.** ugh, yikes, oof, sheesh, duh, ouch, wow, huh.

**Conversational.** to be honest, frankly speaking, at the end of the day, the thing is, when it comes to, long story short, pretty much, you know, i mean, let's wrap this up, that checks out, think outside the box, the bottom line is, hands down, no-brainer, game changer, game-changer, comes down to, a whole nother, mind you, go-to.

**Light informal, soft flag.** a lot of, lots of, kind of, sort of, stuff, things, really, basically, literally, quite, huge, big deal, super, totally, definitely, actually, figure out. Check each in context; "actually" and "quite" may be the author's voice.

The four tiers are identical to `COLLOQUIAL_TERMS_EN` in `aigc_scan.py`, and a test pins them together.

## 10. Artifacts, flag on any hit

**Vendor citation markers.** oaicite, turn0search0 and similar, contentReference, attributableIndex, [cite: 3], [span_4], grok_card, bracketed footnote markers in the 【3†L1】 form, [attached_file:2], [web:5].

**Chatbot tracking parameters.** utm_source=openai, utm_source=chatgpt.com, utm_source=copilot.com, referrer=grok.com.

**Chatbot leakage phrases.** I hope this helps, Certainly!, Let me know if, as of my last update, As an AI, I'm sorry, but, I don't have access to, Sure, here's, Here is a comprehensive, Here's a comprehensive, Great question.

**Placeholders.** [insert citation], [citation needed], [Source], [Year], [reference], [TODO], [PLACEHOLDER], [Name], [Author], [Title], [date], [X], 2026-xx-xx, example.com/source1, lorem ipsum.

## 11. Thresholds

Densities are per 1,000 words. A threshold is a measured human percentile, so each flag carries about a 10 percent false-positive rate on human text of the same genre. In a block, only the structural-density, artifact and register rows are scored; the sentence, paragraph and lexical rows are reported as context.

| Dimension | Direction | Abstract or block | Full paper | Human reference |
|---|---|---|---|---|
| Sentence-length CV | AI lower | below 0.21 | below 0.40 | p10 |
| 10th-percentile sentence length | AI higher | above 18 words | above 13 words | p90 |
| Sentence-length spread p90/p10 | AI narrower | below 1.61 | below 2.80 | p10 |
| Adjacent-sentence length change | AI lower | below 0.233 | below 0.441 | p10 |
| Paragraph-length CV | AI lower | not scored | below 0.47 | p10 |
| Runs of 3+ similar paragraphs | AI more | not scored | at 5 or more | p50 2, p90 4 |
| Meta-discourse frames | AI higher | any hit | above 1.0 | 5% of human abstracts |
| Sentence-initial LLM connectives | AI higher | above 5.9 | above 2.0 | p90 |
| Sentence-initial ordinary connectives | AI lower | below 1.0, soft | below 0.4, soft | p10 |
| Sentence-final participial tails | AI higher | above 0.03 of sentences | above 0.031 | 7% of human abstracts |
| Colons | AI higher | above 6.4 | above 9.8 | p90 |
| A, B, and C triples | AI higher | above 16.1 | above 14.8 | p90 |
| Balanced triples | AI higher | above 5.5 | above 8.3 | p90 |
| Copula avoidance | AI higher | above 0.7 | above 0.68 | p90 |
| Negative parallelism | AI higher | above 0.5 | above 0.26 | p90 |
| False ranges | AI higher | above 1.0 | above 0.85 | p90 |
| It is ADJ to/that frames | AI higher | any hit, soft | any hit, soft | near zero |
| Commas per sentence | genre dependent | below 0.43 | above 2.13 | p10 abstracts, p90 full |
| Parentheses | AI lower | below 1.0, soft | not scored | p10 |
| Passive constructions | AI lower | below 4.2 | below 3.4 | p25 abstracts, p10 full |
| Hedging devices | AI lower | below 2.0 | below 2.0 | p10 |
| Nominalizations | outside band | not scored | below 38.6 or above 87.0 | p10 and p90 |
| Phrase templates | AI higher | above 3.9 | above 0.76 | p90 |
| High-tier style words | AI higher in 2023 to 2024 | any hit | any hit | p90 0.00 |
| Mid-tier words | AI higher | above 6.6 | above 4.5 | p90 |
| Moving-average type-token ratio | length dependent | not scored | below 0.70 | p10 |
| Em dashes | style | above 2.0, soft | above 2.1, soft | p90 |
| Chatbot or citation-tool artifacts | no human types these | any hit | any hit | zero in human text |
| Placeholder markup | no human ships these | any hit | any hit | zero in human text |
| Contractions | register violation | any hit | any hit | p90 0.00 |
| Slang, exclamation words and conversational phrases | register violation | any hit | any hit | zero in human academic text |
| Light informal wording | register drift | any hit, soft | any hit, soft | some are ordinary in humanities prose |
| Exclamation marks | register violation | any hit | any hit | zero in human academic text |
| Headings | surface | not scored | above 11, soft | p50 6.7, p90 10.9 |
| List items | surface | not scored | above 21, soft | p50 11.4, p90 21.2 |

Floors: 150 words for an abstract or a block, 300 for a full paper. Below the floor the scanner reports measurements and no flags. Sentence-distribution dimensions need at least 12 sentences, so a short abstract is scored on structure and vocabulary only. Paragraph dimensions need at least 5 paragraphs. Auto mode picks the full-paper set from 400 words and the abstract set from 150.

## 12. Calibration and its limits

- Abstract thresholds: 1,636 human RAID abstracts, with 15,518 machine abstracts for comparison. Human sentence-length CV median 0.335; machine 0.279. Human passive 7.74 per 1,000 words; machine 4.93.
- Full-paper thresholds: 25 arXiv cs.CL papers from December 2026. Human sentence-length CV median 0.474. Em dashes median 0.00, p90 2.09 per 1,000 words.
- RAID's generators are 2023-era. The full-paper sample is one field and may itself contain LLM-assisted writing. No 2025 or 2026 academic corpus with matched human and machine text was available.
- The passive heuristic is a regex with a large stative-participle exclusion list. It counts "is often the case" and "is even" as passive. The thresholds were calibrated with this exact heuristic, so do not tighten it without recalibrating.
- A composite of 21 dimensions reached AUC 0.751 on a fitting half, 0.745 held out and 0.713 length-matched. That is a locator, not a detector. The scanner prints no composite for that reason.

## 13. Not included

The Academic Word List. Karr and colleagues report a correlation of 0.346 with Pangram scores for Academic Word List density, close to the long-token ratio's 0.336, which the scanner already reports as context. Shipping Coxhead's 570 word families raises a licensing question, so the list is left out. If it is added later, report it as context only.

## 14. Update procedure

1. Download `excess_words.csv` from the Kobak repository. It is the published excess list, whose thresholds are a delta above 0.01 or a log ratio above four times the log probability. It is not a p-value-filtered subset, so do not filter it by p.
2. Keep the rows whose type contains "style".
3. Recompute the ratio and delta tiers as in section 2.
4. Update the lists in `scripts/aigc_scan_en.py` and this file together.
5. Recalibrate any threshold whose list changed, using a human control set of the same genre.
6. Run `python3 tests/test_aigc_scan_en.py`.

