"""Checks that the research harness itself is correct. These are not the
research tests (U/T/I/E); those are experiments and live in unit/ etc."""
from __future__ import annotations

import math
import random

import pytest

from app.behaviour.evaluation.mouse_features import features
from research.human_behaviour import stats
from research.human_behaviour.baselines.pointing import GENERATORS, generate
from research.human_behaviour.data import sapimouse


def test_auc_reads_as_documented():
    assert stats.auc([0.1, 0.2, 0.3], [0.7, 0.8, 0.9]) == 1.0
    assert stats.auc([0.7, 0.8, 0.9], [0.1, 0.2, 0.3]) == 0.0
    assert stats.auc([0.5, 0.5], [0.5, 0.5]) == 0.5


def test_bootstrap_interval_contains_the_estimate():
    rng = random.Random(1)
    h = [rng.random() for _ in range(80)]
    b = [rng.random() + 0.3 for _ in range(80)]
    lo, hi = stats.bootstrap_ci(h, b, reps=200)
    assert lo <= stats.auc(h, b) <= hi


@pytest.mark.parametrize("name", list(GENERATORS))
def test_every_generator_goes_from_start_to_end_in_time_order(name):
    rng = random.Random(3)
    start, end = (120.0, 340.0), (870.0, 210.0)
    samples = generate(name, start, end, rng)
    assert samples[0][1:] == start
    assert math.dist(samples[-1][1:], end) <= 1.0
    times = [t for t, _, _ in samples]
    assert times == sorted(times)
    assert features(samples) is not None, "the judge must be able to score it"


def test_generators_are_random_not_replayed():
    a = generate("ours_v2_siglog", (0.0, 0.0), (600.0, 400.0), random.Random(1))
    b = generate("ours_v2_siglog", (0.0, 0.0), (600.0, 400.0), random.Random(2))
    assert a != b


@pytest.mark.skipif(not sapimouse.available(), reason="SapiMouse not downloaded")
def test_human_reference_uses_only_held_out_users():
    users = {u for u, _ in sapimouse.held_out_strokes(per_session=2)}
    assert users and users <= set(range(101, 121))
