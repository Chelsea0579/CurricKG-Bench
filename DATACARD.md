# CurricKG-Bench — Data Card

CurricKG-Bench is a curriculum-standard-grounded dataset and benchmark for
Chinese compulsory-education (grades 1-9) science. Its headline resource is
parsed from China's 2022 compulsory-education science curriculum standard; a
textbook-derived knowledge-graph (KG) lane supports auxiliary diagnostics.

## Motivation

The benchmark measures whether models and KG pipelines recover **curriculum
placement**: the official grade band the national standard assigns to a content
requirement. The underlying science is true regardless of grade, so placement is
a normative, standard-defined target rather than a fact or a function of text
complexity.

## Composition

Two lanes.

**Standard lane** (`kg/curriculum_standard.json`, `tasks/t1_placement.jsonl`):
290 page-grounded content requirements parsed from the 2022 standard. Each item
carries requirement text, core concept, sub-concept, official grade band, source
page, and a parse-quality flag. 147 primary requirements (12 concept clusters;
29 / 68 / 50 items in bands 1-2 / 3-4 / 5-6) form the 3-way placement task; 143
junior-high requirements form the grades 7-9 extension.

**Textbook KG lane** (`kg/triples.jsonl`, `kg/triples_jh.jsonl`): 12,882 triples
(5,054 from the Educational Science Publishing House primary series, grades 1-6;
7,828 from the Zhejiang Education Publishing House junior-high series, grades
7-9). Each triple carries head, relation, tail, evidence span, book, publisher,
grade range, and extractor self-confidence.

Auxiliary task files: `tasks/t2_calibration.jsonl` (1,994 triples with
extractor self-confidence and judged correctness), `tasks/t3_counterfactual.jsonl`
(400 true/false triple pairs), `tasks/t4_realization.jsonl` (290
requirement-to-candidate-triple realization items, 289 rated).

## Collection and preprocessing

The standard PDF is parsed with MinerU; rows are recovered, enumerated cells
split, grade bands normalized, and page evidence retained. Triples are extracted
from public textbooks by the extraction pipeline described in the paper. Known
OCR artifacts are flagged (`truncated=true`) rather than silently repaired.

## Uses

Intended for non-commercial research: curriculum-placement evaluation of models
and retrieval systems, curriculum-alignment auditing of educational KGs, and
methodological work on concept-disjoint evaluation, contamination, and decoy
controls. It is not a deployment system and must not be used to certify content
as grade-appropriate without human curriculum review. The KG diagnostic labels
are LLM-judge-based and are corroborating evidence, not human-adjudicated ground
truth.

## Distribution, provenance, and access

Released as `kg/`, `tasks/`, `results/`, this data card, and a human-study
package. The 2022 curriculum standard is a public government document, so its requirement
text is released in structured form; for the copyrighted textbooks, only derived
KG fields with short evidence spans are released. The raw third-party PDFs (the
standard PDF and the textbook PDFs) are **not** redistributed; they remain with
their copyright holders and are available from their official sources (see the
README for the standard's official source link).
The human study releases the pseudonymized per-item responses
(`human_study/expert_responses.csv`: 60 items x 5 experts x two passes, grade-band
labels only, experts identified as E1-E5) alongside the aggregate statistics, so
the expert-vs-model paired tests recompute offline (`reproduce.py`); no names,
demographics, or other identifying metadata are released. Data are under CC BY-NC 4.0; code under
MIT. The resource is the 290-item v2 structuring; future standard revisions will
ship as new versions with changelogs and source-page metadata.

## Tasks and metrics

- **T1 curriculum placement** (headline): predict the official grade band of a
  requirement. Accuracy, per-band recall, concept-cluster bootstrap intervals,
  a label-permutation test against the majority floor, and mid-p McNemar.
- **Human recoverability**: five-expert closed-book and band-masked open-book
  annotation on a 60-item stratified subset; majority vote, Wilson intervals,
  balanced accuracy, and Fleiss kappa, with a pre-registered recoverability gate.
- **T2 calibration**: extractor confidence vs. judged triple correctness (ECE,
  overconfidence, high-confidence-wrong rate).
- **T3 counterfactual rejection**: distinguish true triples from
  curriculum-violating false twins.
- **T4 realization**: judge whether extracted triples fully / partially / do not
  realize curriculum requirements.
