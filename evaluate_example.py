#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Optional template: run the closed-book T1 placement task against a model via an
OpenAI-compatible chat-completions API and score it with curric_bench.

This is NOT required to reproduce the paper. The headline numbers regenerate
offline from the cached per-item predictions with ``python reproduce.py``; this
script is only for evaluating a new model, and it needs your own API key and
network access. Frontier model results in the paper are a snapshot of closed API
systems and may drift, so a live re-run will not necessarily match the cached
values exactly.

Point --base-url / --api-key-env at any OpenAI-compatible endpoint, for example:
  DeepSeek:  --base-url https://api.deepseek.com        --api-key-env DEEPSEEK_API_KEY
  OpenAI:    --base-url https://api.openai.com/v1       --api-key-env OPENAI_API_KEY
  local:     --base-url http://localhost:8000/v1        --api-key-env LOCAL_API_KEY  (vLLM/Ollama, etc.)
"""
from __future__ import annotations

import argparse
import os

import curric_bench as cb


def evaluate(model: str, base_url: str, api_key: str, temperature: float = 0.0) -> None:
    from openai import OpenAI  # imported lazily so reproduce.py needs no dependencies

    client = OpenAI(base_url=base_url, api_key=api_key)
    items = cb.load_placement_items(primary_only=True)
    gold, preds = [], []
    for it in items:
        resp = client.chat.completions.create(
            model=model, temperature=temperature, max_tokens=4,
            messages=[
                {"role": "system", "content": cb.PLACEMENT_PROMPT},
                {"role": "user", "content": it["text"]},
            ],
        )
        ans = (resp.choices[0].message.content or "").strip().upper()
        pred = next((cb.LETTER_TO_BAND[ch] for ch in ans if ch in cb.LETTER_TO_BAND), None)
        gold.append(it["gold_band"])
        preds.append(pred)

    acc = cb.accuracy(gold, preds)
    print(f"{model}: accuracy={acc:.1%} on n={len(gold)} "
          f"(majority floor={cb.majority_floor(gold):.1%})")
    print(f"per-band recall: {cb.per_band_recall(gold, preds)}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--model", required=True, help="model id at the endpoint")
    ap.add_argument("--base-url", default="https://api.deepseek.com",
                    help="OpenAI-compatible base URL")
    ap.add_argument("--api-key-env", default="DEEPSEEK_API_KEY",
                    help="name of the environment variable holding the API key")
    args = ap.parse_args()

    api_key = os.environ.get(args.api_key_env)
    if not api_key:
        raise SystemExit(f"Set the API key in ${args.api_key_env} before running.")
    evaluate(args.model, args.base_url, api_key)


if __name__ == "__main__":
    main()
