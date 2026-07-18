# Human recoverability study — protocol

Five qualified science or curriculum experts annotate a stratified 60-item
subset of the primary placement task (20 items per band). Each expert completes
two passes, in order:

1. **Closed-book pass** (`blank_sheet_closed.csv`): seeing only the content
   requirement, the expert fills the grade band (`1-2` / `3-4` / `5-6`) from
   professional judgement. Consulting the standard is not allowed — the pass
   measures unaided intuition, not lookup skill.
2. **Band-masked open-book pass** (`blank_sheet_open.csv`): the sheet adds
   same-core-concept comparison requirements from other grades, with all grade
   labels removed and the order shuffled. The expert re-decides the band using
   this progression context. Consulting the standard is still not allowed.

The closed-book pass is always completed before the open-book pass so that
progression context cannot contaminate the unaided ceiling. Eligible experts are
grade 1-9 science teachers, curriculum or science-education researchers,
textbook editors, or teaching-research staff familiar with the 2022 standard.

## Scoring

Reported per pass and pooled across experts (majority vote): accuracy, Wilson
95% intervals, balanced accuracy, per-band recall, and Fleiss kappa. The
pre-registered recoverability gate is **open-book majority accuracy >= 90% and
Fleiss kappa >= 0.40**; it must pass for the labels to be considered
expert-recoverable. See `aggregate_results.json` for the reported values.

## What is released

- `blank_sheet_closed.csv`, `blank_sheet_open.csv`: the blank annotation
  templates (item text only; no answers).
- `gold_key.csv`: the official grade band for each of the 60 subset items.
- `aggregate_results.json`: aggregate statistics.
- `expert_responses.csv`: the per-item grade-band responses of the five experts
  (both passes), under pseudonymous IDs E1-E5.

Names, demographics, and any other identifying metadata are **not** released.
Participation was voluntary and under informed consent, and responses were
analysed under pseudonymous IDs.

## Chinese instructions given to annotators (verbatim)

任务：判断《义务教育科学课程标准（2022年版）》中每一条**内容要求**应属于哪个**学段**（1-2 / 3-4 / 5-6）。这条内容在科学上都是正确的；要判断的是课标把它**安排在哪个年级**（课标的规范性规定）。

两轮标注（先做完第一轮再做第二轮）：
1. **闭卷轮**（`blank_sheet_closed.csv`）：只看「内容要求」，凭专业判断填学段。**请勿查阅课标原文**。
2. **参考轮**（`blank_sheet_open.csv`）：额外提供「同一核心概念在其他年级的内容要求」（**年级已隐去、顺序打乱**），结合进阶参考再填学段。同样**请勿查阅课标原文**。

「学段判断」列只填 `1-2`、`3-4`、`5-6` 之一，不要留空。
