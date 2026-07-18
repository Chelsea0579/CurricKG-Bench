# Results artifacts

Cached per-item predictions and computed results. `../reproduce.py` regenerates
the paper's headline numbers from these files offline. Each reported number has a
single authoritative source here (no duplicated or divergent copies).

- **placement_panel.json** — closed-book T1 panel: DeepSeek-Chat, DeepSeek-v4-pro,
  DeepSeek-v4-flash, Llama-3-8B, Claude-Opus-4.5, Grok-4.1-fast (and a
  thinking-enabled variant), Gemini-2.5-pro, GPT-5.1. Per-item predictions,
  accuracy, concept-cluster bootstrap CI, label-permutation p, and McNemar.
- **placement_baselines.json** — the gold band labels and the per-item predictions
  for the majority floor (46.3%), the verb-cue baseline (35.4%), and Qwen3-8B
  (48.3%).
- **cue_baselines_loco.json** — the supervised cue baselines under
  leave-one-concept-out cross-validation (Length-LR 43.5%, TF-IDF-LR 48.3%,
  BGE-M3-LR 50.3%), with cluster CIs, permutation p, and McNemar vs. BGE-M3-LR.
  These are the cue-baseline numbers reported in the paper.
- **grounding_rag.json** / **grounding_decoy.json** — the RAG decomposition and the
  wrong-concept / same-concept-far decoy arms.
- **scale.json** — 4-way (all-290) and primary-vs-junior-high binary granularities.
- **minimal_pairs.json** / **minimal_pairs_results.json** — the spiral minimal-pair task.
- **matched_human_model.json** — the matched 60-item human-vs-model comparison
  (closed-book and band-masked open-book).
- **masked_concept.json** — masked-concept recovery vs. the 3-way band.
- **leakage_audit.json** — the DeepSeek-Chat memorization probe behind the Appendix
  contamination table, with per-item continuation scores so every aggregate recomputes
  offline: held-out continuation recall, the canary gap (the 30 canary strings are
  included and shared with the GPT-5.1 frontier probe), source-document identification,
  and the recall->placement coupling regression. The Qwen3-8B section is retained from
  an earlier run that used its own canary set.
- **contamination_frontier.json** — the contamination probe extended to all five
  frontier models (DeepSeek-v4-pro/flash, GPT-5.1, Gemini-2.5-pro, Claude-Opus-4.5),
  backing the Appendix contamination table: the frontier models memorize the standard
  less than DeepSeek-Chat, all real-minus-canary gaps are below 0.1, and per-item
  recall does not predict placement (coupling CIs bracket 0).
- **kg_diagnostics.json** — the KG diagnostics behind the paper's KG table: T4 standard
  realization (289 of 290 requirements rated) and the three-judge triple-faithfulness
  panel (239 of 240 sampled triples rated by all three judges, Fleiss kappa).
- **grounding_scale_v4pro.json** — the RQ2 grounding decomposition and RQ4 granularity
  replicated on DeepSeek-v4-pro (the strongest frontier model).

Run `python ../reproduce.py` to recompute the T1 accuracies from the stored
predictions and cross-check every headline value against the paper.
