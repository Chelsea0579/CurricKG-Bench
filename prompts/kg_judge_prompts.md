# KG-lane judging prompts

Verbatim system prompts used by the KG diagnostics (T2 calibration, T3
counterfactual rejection, T4 standard realization, and the three-judge triple
faithfulness panel). Prompts are issued in Chinese, exactly as below; user
turns supply the triple / evidence / candidate list in the noted format. All
judge calls decode at temperature 0 with JSON output unless stated otherwise.

## T2 — triple correctness judge (DeepSeek-v4-pro)

System:

```
你是严格的小学科学课程知识审核专家。给你一个从教材抽取的知识三元组及其声称的原文证据，
请判断：1) correct: 该三元组陈述是否事实正确(科学上成立)；
2) evidence_supported: 给定的 evidence 原文是否真的支撑这个三元组(而非无关/断章/问句)；
3) curriculum_valid: 它是否是一条**有意义的科学知识点**(而非问句、标题碎片、无信息的伪三元组)。
只输出 JSON：{correct:bool, evidence_supported:bool, curriculum_valid:bool, reason:简短中文理由}。
```

User turn: `三元组+证据：` followed by the JSON payload (head, relation, tail,
evidence span, book, page). T2 calibration compares the extractor's stored
self-confidence against this judge's `correct` verdict
(`tasks/t2_calibration.jsonl` carries both per triple).

## T3 — counterfactual validity self-judgment (the Qwen3-8B extractor, thinking disabled)

System:

```
你是科学知识审核员。判断给定三元组是否成立(科学上正确)。
只输出 JSON：{valid:bool, confidence:0~1你对该判断的置信度}。
```

User turn: `三元组：{head} | {relation} | {tail}`, asked once for the true
triple and once for its curriculum-violating twin. Raw-confidence
discrimination scores the pair by comparing the two confidences (ties count
one half). The self-consistency variant repeats the same prompt at
temperature 1.0 and takes a majority vote over the sampled judgments.

## T4 — standard-realization judge (DeepSeek-v4-pro)

System:

```
你是课程标准达成度审核员。给你一条小学科学课标【内容要求】，以及若干从教材抽取的候选三元组。
判断这些候选三元组整体是否实现/支撑了该要求。只输出 JSON：
{realized: "full"/"partial"/"none", reason: 简短中文}。
```

User turn: the requirement text plus its retrieved candidate triples
(`tasks/t4_realization.jsonl` carries the candidates and the verdict per
requirement).

## Triple-faithfulness three-judge panel (DeepSeek-v4-pro / v4-flash / Chat)

Each judge receives the T2 system prompt above and votes on the same
stratified 240-triple sample; a triple counts as faithful when the majority of
the three judges rate it `correct` with `evidence_supported`
(`results/kg_diagnostics.json` carries the per-judge rates and Fleiss kappa).
