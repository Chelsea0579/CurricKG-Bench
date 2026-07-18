# CurricKG-Bench

A curriculum-standard-grounded dataset and benchmark for grade 1-9 (Chinese
compulsory-education) science knowledge discovery.

CurricKG-Bench measures whether models and knowledge-graph pipelines recover
**curriculum placement**: the official grade band that China's 2022
compulsory-education science curriculum standard assigns to a content
requirement. The science is true regardless of grade, so the target is a
normative, standard-defined decision rather than a fact or a function of text
complexity. On the headline 3-way primary task, supervised surface-cue baselines
and small open-weight models sit near the majority floor (46.3%), five frontier
models from four vendors reach 66.7-70.7%, and human experts recover the
band-masked band at 96.7%, significantly above every model.

## Repository layout

```
kg/
  curriculum_standard.json     structured 2022 standard (290 page-grounded requirements)
  triples.jsonl                5,054 grade 1-6 KG triples (ESPH)
  triples_jh.jsonl             7,828 grade 7-9 KG triples (ZEPH)
tasks/
  t1_placement.jsonl           placement task (290 items; 147 primary, 143 junior-high)
  t2_calibration.jsonl         1,994 triples: self-confidence + judged correctness
  t3_counterfactual.jsonl      400 true/false triple pairs
  t4_realization.jsonl         290 requirement-to-candidate realization items (289 rated)
results/                       cached per-item predictions and result artifacts
human_study/                   protocol, templates, gold key, per-expert responses, aggregates
prompts/                       the placement prompt and the KG judging prompts
curric_bench.py                task loading, the prompt, and the metrics used in the paper
loco_cue_baselines.py          retrain the supervised cue baselines under LOCO CV
reproduce.py                   regenerate the headline numbers offline from results/
evaluate_example.py            optional: evaluate a new model via an OpenAI-compatible API
DATACARD.md                    dataset documentation (datasheet)
LICENSE                        CC BY-NC 4.0 (data)
LICENSE-CODE                   MIT (code)
```

## Installation

`reproduce.py` needs only Python 3.9+ (standard library, no dependencies). For
the optional model-evaluation template:

```bash
pip install -r requirements.txt
```

## Reproducing the main results

The headline numbers regenerate **offline** from the cached per-item predictions
in `results/` — no API keys, network, or GPUs required:

```bash
python reproduce.py
```

This recomputes the T1 placement accuracies from the stored predictions and
checks them against the paper, and reconstructs the matched human-model
comparison, the grounding decomposition, the scale results, and the
masked-concept analysis, the frontier-model contamination probe, and the RQ2/RQ4
replication on DeepSeek-v4-pro. The T1 panel should print (accuracy %):

```
Majority floor 46.3 | Qwen3-8B 48.3 | BGE-M3-LR 50.3 | Llama-3-8B 51.7
DeepSeek-Chat 55.8 | Grok-4.1-fast 59.2 | Gemini-2.5-pro 66.7 | Claude-Opus-4.5 66.7
GPT-5.1 68.7 | DeepSeek-v4-flash 68.7 | DeepSeek-v4-pro 70.7
```

Frontier-model results are a snapshot of closed API systems and may drift; the
cached predictions are the reproducible record. `results/` also holds the cue
baselines, the cluster-bootstrap intervals, the RAG/decoy decomposition, the
scale and minimal-pair results, the KG diagnostics, the frontier contamination
probe, and the DeepSeek-v4-pro replication.

## Evaluating a new model

`evaluate_example.py` runs the closed-book placement task against any
OpenAI-compatible chat-completions endpoint and scores it with `curric_bench`.
It needs your own API key and is not required for reproduction:

```bash
# DeepSeek
DEEPSEEK_API_KEY=... python evaluate_example.py --model deepseek-chat \
    --base-url https://api.deepseek.com --api-key-env DEEPSEEK_API_KEY

# OpenAI
OPENAI_API_KEY=... python evaluate_example.py --model gpt-5.1 \
    --base-url https://api.openai.com/v1 --api-key-env OPENAI_API_KEY

# a local server (vLLM / Ollama / etc.)
python evaluate_example.py --model my-model --base-url http://localhost:8000/v1 \
    --api-key-env LOCAL_API_KEY
```

## What is not released, and why

- **Raw source PDFs are not redistributed.** The 2022 curriculum standard is a
  public government document and third-party copyrighted; we release its requirement
  text in structured, page-grounded form, not the PDF. The standard was promulgated by China's Ministry of Education and
  is available from its official source: *义务教育课程方案和课程标准（2022年版）*,
  <http://www.moe.gov.cn/srcsite/A26/s8001/202204/t20220420_619921.html> (the
  科学 / science standard is one of the 16 subject standards; the full text is
  published in print by Beijing Normal University Press). The textbooks are
  likewise copyrighted; we release the derived KG triples with short evidence
  spans, not the textbook PDFs.
- **Human study: pseudonymized responses.** `human_study/` ships the protocol,
  blank annotation templates, the 60-item gold key, aggregate statistics, and the
  per-item responses (`expert_responses.csv`: grade-band labels only, experts
  pseudonymized as E1-E5), so the expert-vs-model paired tests recompute offline.
  Names, demographics, and any identifying metadata are withheld. Participation
  was voluntary and under informed consent.

## Licensing

Data are licensed under CC BY-NC 4.0 (`LICENSE`); code under the MIT License
(`LICENSE-CODE`). The benchmark is for non-commercial research. It is not a
deployment system and must not certify content as grade-appropriate without human
review; the KG diagnostic labels are LLM-judge-based corroborating evidence, not
human-adjudicated ground truth.

## Citation

```bibtex
@inproceedings{currickgbench,
  title     = {CurricKG-Bench: A Curriculum-Standard-Grounded Dataset and Benchmark
               for Grade 1--9 Science Knowledge Discovery},
  author    = {<authors>},
  booktitle = {<venue>},
  year      = {2027}
}
```
