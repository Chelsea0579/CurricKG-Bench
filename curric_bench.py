#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Core utilities for CurricKG-Bench: task loading, the placement prompt, and the
metrics used in the paper (accuracy, concept-cluster bootstrap intervals, a
label-permutation test against the majority floor, mid-p McNemar, and Wilson
intervals). All paths are relative to this file, so the package is self-contained.
"""
from __future__ import annotations

import json
import math
import random
from collections import Counter
from pathlib import Path
from typing import Iterable, Sequence

ROOT = Path(__file__).resolve().parent

# Primary 3-way placement label space (grade bands).
BANDS = ["1-2", "3-4", "5-6"]
# Model output letter -> band, for the closed-book placement prompt.
LETTER_TO_BAND = {"A": "1-2", "B": "3-4", "C": "5-6", "D": "7-9"}

# Placement prompt (original Chinese, as used in the experiments). The model is
# asked closed-book for a single band letter with no exemplars.
PLACEMENT_PROMPT = (
    "下面是义务教育小学科学课程标准中的一条内容要求。判断它属于哪个学段："
    "A=1~2年级  B=3~4年级  C=5~6年级。只输出一个字母 A、B 或 C，不要解释。"
)
# English rendering (for readers; the model is prompted in Chinese).
PLACEMENT_PROMPT_EN = (
    "The following is one content requirement from the compulsory-education "
    "primary-school science curriculum standard. Decide which grade band it "
    "belongs to: A = grades 1-2, B = grades 3-4, C = grades 5-6. Output only a "
    "single letter A, B, or C; do not explain."
)


def load_placement_items(primary_only: bool = True) -> list[dict]:
    """Load the placement task items from ``tasks/t1_placement.jsonl``."""
    path = ROOT / "tasks" / "t1_placement.jsonl"
    items = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            if primary_only and not row.get("is_primary"):
                continue
            items.append(row)
    return items


# ---------------------------------------------------------------- metrics ----
def accuracy(gold: Sequence[str], pred: Sequence[str], valid_only: bool = False) -> float:
    """Exact-band accuracy. With ``valid_only`` the denominator is the number of
    predictions that fall inside the label space (invalid/None count as wrong
    otherwise)."""
    pairs = [(g, p) for g, p in zip(gold, pred) if (p in BANDS or not valid_only)]
    if not pairs:
        return 0.0
    return sum(1 for g, p in pairs if g == p) / len(pairs)


def per_band_recall(gold: Sequence[str], pred: Sequence[str]) -> dict[str, float | None]:
    out: dict[str, float | None] = {}
    for band in BANDS:
        total = sum(1 for g in gold if g == band)
        hit = sum(1 for g, p in zip(gold, pred) if g == band and p == band)
        out[band] = round(hit / total, 3) if total else None
    return out


# Ordinal band positions, for adjacency-tolerant scoring.
BAND_ORDER = {"1-2": 1, "3-4": 2, "5-6": 3, "7-9": 4}


def adj_accuracy(gold: Sequence[str], pred: Sequence[str]) -> float:
    """Adjacency-tolerant accuracy: a prediction counts as correct if it is within
    one grade band of the gold band."""
    pairs = [(g, p) for g, p in zip(gold, pred) if p in BAND_ORDER and g in BAND_ORDER]
    if not pairs:
        return 0.0
    return sum(1 for g, p in pairs if abs(BAND_ORDER[g] - BAND_ORDER[p]) <= 1) / len(pairs)


def mae_band(gold: Sequence[str], pred: Sequence[str]) -> float:
    """Mean absolute band error: the mean ordinal distance between the predicted
    and gold grade bands."""
    pairs = [(g, p) for g, p in zip(gold, pred) if p in BAND_ORDER and g in BAND_ORDER]
    if not pairs:
        return 0.0
    return sum(abs(BAND_ORDER[g] - BAND_ORDER[p]) for g, p in pairs) / len(pairs)


def cluster_bootstrap_ci(gold: Sequence[str], pred: Sequence[str], clusters: Sequence[str],
                         B: int = 10000, seed: int = 0) -> tuple[float, float]:
    """Concept-cluster bootstrap 95% interval: resample whole concept clusters
    (not individual items) with replacement, so the interval reflects dependence
    among requirements that share a core concept."""
    rng = random.Random(seed)
    by_cluster: dict[str, list[float]] = {}
    for c, g, p in zip(clusters, gold, pred):
        by_cluster.setdefault(c, []).append(1.0 if g == p else 0.0)
    keys = list(by_cluster)
    k = len(keys)
    accs = []
    for _ in range(B):
        vals: list[float] = []
        for _ in range(k):
            vals.extend(by_cluster[keys[rng.randrange(k)]])
        accs.append(sum(vals) / len(vals))
    accs.sort()
    return round(accs[int(0.025 * B)], 4), round(accs[int(0.975 * B)], 4)


def permutation_p_vs_floor(gold: Sequence[str], pred: Sequence[str],
                           B: int = 10000, seed: int = 0) -> float:
    """One-sided p-value that observed accuracy exceeds the majority floor,
    by permuting the gold labels (the floor is itself estimated from the data)."""
    rng = random.Random(seed)
    obs = accuracy(gold, pred)
    labels = list(gold)
    ge = 0
    for _ in range(B):
        rng.shuffle(labels)
        if accuracy(labels, pred) >= obs - 1e-12:
            ge += 1
    return round((ge + 1) / (B + 1), 5)


def mcnemar_midp(gold: Sequence[str], pred_a: Sequence[str], pred_b: Sequence[str]) -> dict:
    """Mid-p McNemar on paired correctness over items where both systems emit a
    valid band."""
    b = c = 0
    for g, a, d in zip(gold, pred_a, pred_b):
        if a not in BANDS or d not in BANDS:
            continue
        ca, cd = (a == g), (d == g)
        if ca and not cd:
            b += 1
        elif cd and not ca:
            c += 1
    n = b + c
    if n == 0:
        return {"b": b, "c": c, "p": None}
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    point = math.comb(n, k) / (2 ** n)
    p_exact = min(1.0, 2 * tail)
    p_midp = min(1.0, 2 * (tail - 0.5 * point))
    return {"b": b, "c": c, "p_exact": round(p_exact, 4), "p": round(p_midp, 4)}


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a binomial proportion."""
    if n == 0:
        return (0.0, 0.0)
    phat = k / n
    denom = 1 + z * z / n
    center = (phat + z * z / (2 * n)) / denom
    half = z * math.sqrt(phat * (1 - phat) / n + z * z / (4 * n * n)) / denom
    return (round(center - half, 4), round(center + half, 4))


def majority_floor(gold: Sequence[str]) -> float:
    counts = Counter(gold)
    return max(counts.values()) / len(gold) if gold else 0.0
