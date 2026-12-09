"""Small, dependency-free statistics used by every test level."""
from __future__ import annotations

import math
import random
import statistics
from typing import Sequence


def auc(humans: Sequence[float], bots: Sequence[float]) -> float:
    """Probability that a random bot scores higher than a random human
    (Mann-Whitney U / (n1 n2), ties counted half). 0.5 = indistinguishable,
    1.0 = every bot scores above every human (Hanley & McNeil 1982)."""
    ranked = sorted([(v, 0) for v in humans] + [(v, 1) for v in bots])
    ranks = [0.0] * len(ranked)
    i = 0
    while i < len(ranked):
        j = i
        while j + 1 < len(ranked) and ranked[j + 1][0] == ranked[i][0]:
            j += 1
        for k in range(i, j + 1):
            ranks[k] = (i + j) / 2 + 1
        i = j + 1
    rank_sum = sum(r for r, (_, label) in zip(ranks, ranked) if label == 1)
    n1, n0 = len(bots), len(humans)
    return (rank_sum - n1 * (n1 + 1) / 2) / (n1 * n0)


def bootstrap_ci(humans: Sequence[float], bots: Sequence[float], reps: int = 300,
                 seed: int = 1) -> tuple[float, float]:
    """95% bootstrap interval of the AUC."""
    rng = random.Random(seed)
    values = []
    for _ in range(reps):
        h = [rng.choice(humans) for _ in humans]
        b = [rng.choice(bots) for _ in bots]
        values.append(auc(h, b))
    values.sort()
    return values[int(0.025 * reps)], values[int(0.975 * reps) - 1]


def median_iqr(values: Sequence[float]) -> tuple[float, float, float]:
    q = statistics.quantiles(values, n=4)
    return statistics.median(values), q[0], q[2]


def fmt(value: float, digits: int = 3) -> str:
    return "-" if value is None or (isinstance(value, float) and math.isnan(value)) else f"{value:.{digits}g}"
