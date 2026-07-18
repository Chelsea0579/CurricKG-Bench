#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Retrain the supervised cue baselines of the paper under leave-one-concept-out
(LOCO) cross-validation, from the released task file alone.

Reproduces the three cue rows of the placement table: Length-LR (43.5%),
TF-IDF-LR (48.3%), and BGE-M3-LR (50.3%, the best cue). Length and TF-IDF need
only scikit-learn; the BGE-M3 lane additionally needs ``torch``/``transformers``
and downloads ``BAAI/bge-m3`` on first use (CPU is sufficient), and is skipped
with a notice when they are unavailable. Predictions are checked against the
cached per-item predictions in ``results/cue_baselines_loco.json``.

    python loco_cue_baselines.py
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import LeaveOneGroupOut

ROOT = Path(__file__).resolve().parent
BANDS = ["1-2", "3-4", "5-6"]


def load_primary():
    items = []
    with open(ROOT / "tasks" / "t1_placement.jsonl", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r["is_primary"]:
                items.append(r)
    return items


def feat_length(texts):
    return np.array([[len(t)] for t in texts], dtype=float)


def feat_tfidf(texts):
    from sklearn.feature_extraction.text import TfidfVectorizer
    v = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), min_df=2)
    return v.fit_transform(texts).toarray()


def feat_embed(texts):
    """BGE-M3 dense embedding (CLS pooling + L2 norm), CPU batches of 16."""
    try:
        import torch
        from transformers import AutoModel, AutoTokenizer
    except ImportError as e:
        print(f"[skip embed-LR] {e}; install torch+transformers to run this lane")
        return None
    tok = AutoTokenizer.from_pretrained("BAAI/bge-m3")
    mdl = AutoModel.from_pretrained("BAAI/bge-m3").to("cpu").eval()
    embs = []
    with torch.no_grad():
        for i in range(0, len(texts), 16):
            enc = tok(texts[i:i + 16], padding=True, truncation=True,
                      max_length=256, return_tensors="pt")
            cls = mdl(**enc).last_hidden_state[:, 0]
            cls = torch.nn.functional.normalize(cls, dim=1)
            embs.append(cls.cpu().numpy())
    return np.vstack(embs)


def loco_preds(X, y, groups):
    """12-fold leave-one-concept-out; single-class folds fall back to majority."""
    X = np.asarray(X)
    preds = np.empty(len(y), dtype=object)
    for tr, te in LeaveOneGroupOut().split(X, y, groups):
        if len(set(y[tr])) < 2:
            preds[te] = Counter(y[tr]).most_common(1)[0][0]
        else:
            clf = LogisticRegression(max_iter=2000, C=2.0)
            clf.fit(X[tr], y[tr])
            preds[te] = clf.predict(X[te])
    return list(preds)


def main():
    items = load_primary()
    texts = [r["text"] for r in items]
    labels = [r["gold_band"] for r in items]
    groups = [r["concept"] for r in items]
    y = np.array(labels)
    print(f"n={len(items)} concepts={len(set(groups))} (leave-one-concept-out CV)\n")

    cached = json.loads((ROOT / "results" / "cue_baselines_loco.json").read_text(encoding="utf-8"))
    assert cached["labels"] == labels, "task-file order diverges from the cached labels"
    key_map = {"length-LR": "length-LR", "tfidf-LR": "tfidf-LR", "embed-LR": "embed-LR"}

    for name, fn in [("length-LR", feat_length), ("tfidf-LR", feat_tfidf), ("embed-LR", feat_embed)]:
        X = fn(texts)
        if X is None:
            acc = sum(1 for p, t in zip(cached["cue_baselines"][key_map[name]]["preds"], labels) if p == t) / len(labels)
            print(f"{name:10} (cached preds only) acc={acc:.1%}")
            continue
        preds = loco_preds(X, y, groups)
        acc = sum(1 for p, t in zip(preds, labels) if p == t) / len(labels)
        match = sum(1 for a, b in zip(preds, cached["cue_baselines"][key_map[name]]["preds"]) if a == b)
        print(f"{name:10} acc={acc:.1%}  ({match}/{len(labels)} predictions match the cached run)")

    print("\npaper values: length-LR 43.5%, tfidf-LR 48.3%, embed-LR 50.3% (best cue)")


if __name__ == "__main__":
    main()
