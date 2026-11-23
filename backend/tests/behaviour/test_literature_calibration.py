"""The behaviour layer against the literature it claims to follow.

Three kinds of check:
  - calibration: generated behaviour, measured the way each source measured
    it, lands within tolerance of the reported value (evaluation/calibration.py);
  - traceability: every literature value in reference.py is documented in
    docs/behaviour/FEATURES.md and used by the code, so the code-to-literature
    mapping cannot silently rot;
  - the timing audit tells human-like timing from automated timing, so it can
    be trusted on our fleet's logs and on Social Lab data.
"""
from __future__ import annotations

import random
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from app.behaviour import reference as ref
from app.behaviour.evaluation import calibration, timing_stats
from app.behaviour.schedule import mix_for, plan_sessions, ramp, rhythm_for

ROOT = Path(__file__).resolve().parents[3]
FEATURES = ROOT / "docs" / "behaviour" / "FEATURES.md"
BEHAVIOUR = ROOT / "backend" / "app" / "behaviour"
START = datetime(2026, 1, 5, tzinfo=timezone.utc)


# --- calibration -----------------------------------------------------------------

@pytest.fixture(scope="module")
def rows():
    return calibration.report()


def test_generated_behaviour_matches_the_literature(rows):
    off = [f"{r.ref_id}: {r.what} = {r.generated:.3g}, want {r.target}" for r in rows if not r.ok]
    assert not off, "\n".join(off)


def test_calibration_rows_point_at_real_references(rows):
    ids = {r.id for r in ref.all_refs()}
    assert {row.ref_id for row in rows} <= ids


# --- traceability ------------------------------------------------------------------

def test_every_reference_is_documented():
    text = FEATURES.read_text(encoding="utf-8")
    missing = [r.id for r in ref.all_refs() if f"`{r.id}`" not in text]
    assert not missing, f"add these to docs/behaviour/FEATURES.md: {missing}"


def test_documentation_names_no_reference_that_does_not_exist():
    text = FEATURES.read_text(encoding="utf-8")
    ids = {r.id for r in ref.all_refs()}
    named = set(re.findall(r"`((?:mouse|keys|scroll|read|time|mix)\.[a-z_]+)`", text))
    assert named <= ids, f"FEATURES.md names unknown references: {sorted(named - ids)}"


def test_every_reference_is_used_by_the_code():
    """A literature value nobody reads is documentation pretending to be a
    model. Each constant must appear outside reference.py."""
    code = "\n".join(
        p.read_text(encoding="utf-8") for p in BEHAVIOUR.rglob("*.py") if p.name != "reference.py"
    )
    names = [name for name, value in vars(ref).items() if isinstance(value, ref.Ref)]
    unused = [n for n in names if f"ref.{n}" not in code]
    assert not unused, f"defined but never used: {unused}"


def test_assumptions_say_how_they_will_be_measured():
    vague = [r.id for r in ref.all_refs() if r.basis is not ref.Basis.LITERATURE and not r.measure]
    assert not vague, f"assumption without a measurement plan: {vague}"


# --- schedule ------------------------------------------------------------------------

def test_a_persona_keeps_its_rhythm_and_personas_differ():
    assert rhythm_for("persona-a", "Europe/Bratislava") == rhythm_for("persona-a", "Europe/Bratislava")
    assert rhythm_for("persona-a") != rhythm_for("persona-b")


def test_nobody_is_online_while_asleep():
    rhythm = rhythm_for("persona-a", "America/New_York")
    plan = plan_sessions(rhythm, START, START + timedelta(days=30), rng=random.Random(1))
    for session in plan:
        assert rhythm.weight(session.start) > 0, f"session at {session.start} while asleep"


def test_a_new_account_ramps_up():
    assert ramp(0) == pytest.approx(float(ref.RAMP_UP_START))
    assert ramp(float(ref.RAMP_UP_DAYS) * 2) == 1.0
    rhythm = rhythm_for("persona-c")
    young = plan_sessions(rhythm, START, START + timedelta(days=7), account_created=START, rng=random.Random(2))
    grown = plan_sessions(rhythm, START + timedelta(days=60), START + timedelta(days=67),
                          account_created=START, rng=random.Random(2))
    assert len(young) < len(grown)


def test_sessions_do_not_overlap_and_starts_are_not_on_the_clock():
    plan = plan_sessions(rhythm_for("persona-d"), START, START + timedelta(days=40), rng=random.Random(3))
    cutoff = timedelta(minutes=float(ref.SESSION_CUTOFF_MIN))
    for a, b in zip(plan, plan[1:]):
        assert b.start >= a.end + cutoff
    assert sum(s.start.second == 0 for s in plan) < len(plan) / 10


def test_action_mix_is_ordered_and_heavy_tailed_across_a_fleet():
    mixes = [mix_for(f"persona-{i}") for i in range(300)]
    assert all(m.vote > m.comment > m.post for m in mixes)
    comments = sorted(m.comment for m in mixes)
    top_decile = sum(comments[-30:]) / sum(comments)
    assert top_decile > 0.25, "participation should be unequal: the top 10% comment far more"


# --- the timing audit separates human-like from automated timing ---------------------------

def _cron(days: int, every_min: int) -> list[datetime]:
    return [START + timedelta(minutes=every_min * i) for i in range(days * 24 * 60 // every_min)]


def _jittered_timer(days: int, every_min: int, rng: random.Random) -> list[datetime]:
    return [START + timedelta(minutes=every_min * i, seconds=rng.uniform(-60, 60))
            for i in range(days * 24 * 60 // every_min)]


def _human_like(days: int) -> list[datetime]:
    plan = plan_sessions(rhythm_for("audit-human", "UTC"), START, START + timedelta(days=days),
                         rng=random.Random(4))
    return [s.start for s in plan]


def test_burstiness_separates_timers_from_bursty_activity():
    rng = random.Random(5)
    assert timing_stats.burstiness(timing_stats.gaps(_jittered_timer(14, 90, rng))) < -0.8
    assert timing_stats.burstiness(timing_stats.gaps(_human_like(120))) > 0.1


def test_entropy_is_low_for_a_regular_pattern():
    rng = random.Random(6)
    regular = [600.0 if i % 2 else 60.0 for i in range(300)]
    random_gaps = [rng.lognormvariate(6, 1.2) for _ in range(300)]
    assert timing_stats.corrected_conditional_entropy(regular) < 0.3
    assert timing_stats.corrected_conditional_entropy(random_gaps) > 1.0


def test_clock_alignment_flags_cron():
    assert timing_stats.clock_alignment(_cron(10, 15))["second_of_minute_p"] < 1e-6
    rng = random.Random(7)
    spread = [START + timedelta(seconds=rng.uniform(0, 30 * 86400)) for _ in range(2000)]
    assert timing_stats.clock_alignment(spread)["second_of_minute_p"] > 0.01


def test_a_flat_bot_has_no_night():
    hours = timing_stats.hourly_profile(_cron(14, 30))
    assert min(hours) > 0.03
    human = timing_stats.hourly_profile(_human_like(120))
    assert min(human) == 0.0


def test_memory_is_near_zero_for_independent_gaps():
    rng = random.Random(8)
    gaps = [rng.lognormvariate(5, 1) for _ in range(2000)]
    assert abs(timing_stats.memory(gaps)) < 0.08
    trending = [float(i) for i in range(1, 500)]
    assert timing_stats.memory(trending) > 0.9


def test_synchrony_finds_accounts_that_act_together():
    rng = random.Random(9)
    a = sorted(START + timedelta(seconds=rng.uniform(0, 30 * 86400)) for _ in range(300))
    copy = [t + timedelta(seconds=rng.uniform(5, 90)) for t in a]
    independent = sorted(START + timedelta(seconds=rng.uniform(0, 30 * 86400)) for _ in range(300))
    assert timing_stats.synchrony(a, copy, window_s=300) > 10
    assert timing_stats.synchrony(a, independent, window_s=300) < 2


def test_sessions_split_on_the_cutoff():
    times = [START, START + timedelta(minutes=10), START + timedelta(minutes=80), START + timedelta(minutes=85)]
    assert [len(s) for s in timing_stats.sessions(times)] == [2, 2]


def test_finite_size_burstiness_is_defined_for_short_histories():
    assert timing_stats.burstiness_finite([10.0, 20.0, 400.0]) is not None
    assert timing_stats.burstiness_finite([5.0]) is None
