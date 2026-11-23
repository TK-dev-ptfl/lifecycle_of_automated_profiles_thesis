"""WHEN a persona is online, and WHAT it does with what it reads.

The account-level layer above goals: the rest of app.behaviour decides how one
session looks; this decides when sessions happen and how often a persona votes,
comments or posts. The future warm-up pipeline and task executor consume it.

What it rests on (ids in reference.py, docs/behaviour/FEATURES.md):
  - sessions start as a renewal process with lognormal gaps (time.gap_sigma):
    gaps far more variable than their mean, i.e. bursty (B > 0), and drawn
    independently, i.e. no memory (M ~ 0) - where Goh & Barabasi place human
    activity. A timer-driven bot is regular (B < 0); cron is clock-aligned.
  - the gaps run on an activity clock that follows a daily rhythm: stopped
    while the persona sleeps (time.sleep, time.wake), fastest late in its
    waking day (time.daily_peak), slower on weekends (time.weekend,
    time.weekend_shift). Chu et al. 2012: humans show a night trough and a
    weekly pattern, bots are flat.
  - session length is lognormal with ~10% under 100 s (time.session_length);
    on Renren 70% of Sybil sessions were that short, 10% of normal ones.
  - a new account starts slower and ramps up (time.ramp_up) - an assumption
    until our own newcomer data exists.
  - start times are continuous: never on the minute or the quarter hour.

All randomness comes from the persona's key, so a persona's habits are stable,
and distinct personas get independent schedules - no shared clock to
synchronise on.
"""
from __future__ import annotations

import hashlib
import math
import random
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Optional
from zoneinfo import ZoneInfo

from app.behaviour import reference as ref


def _rng(identity_key: str, purpose: str) -> random.Random:
    digest = hashlib.sha256(f"{identity_key}|schedule|{purpose}".encode("utf-8")).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def _clamp(value: float, low: float, high: float) -> float:
    return min(high, max(low, value))


@dataclass(frozen=True)
class Rhythm:
    """One persona's daily and weekly habits."""

    timezone: str
    wake_hour: float          # local time on weekdays
    sleep_hours: float
    daily_peak: float         # where in the waking day activity peaks, 0..1
    weekend_factor: float
    weekend_shift_h: float
    sessions_per_day: float   # at full activity
    gap_sigma: float
    session_median_min: float
    session_sigma: float

    def weight(self, when: datetime) -> float:
        """Relative chance of being online at `when` (0 asleep, 1 at the peak)."""
        local = when.astimezone(ZoneInfo(self.timezone))
        weekend = local.weekday() >= 5
        wake = self.wake_hour + (self.weekend_shift_h if weekend else 0.0)
        awake_h = 24.0 - self.sleep_hours
        since_wake = (local.hour + local.minute / 60 + local.second / 3600 - wake) % 24.0
        if since_wake >= awake_h:
            return 0.0
        frac = since_wake / awake_h
        curve = 0.45 + 0.55 * math.exp(-((frac - self.daily_peak) ** 2) / (2 * 0.22 ** 2))
        return curve * (self.weekend_factor if weekend else 1.0)


def rhythm_for(identity_key: str, tz: str = "UTC") -> Rhythm:
    """A stable rhythm for one persona, in the persona's own timezone."""
    r = lambda purpose: _rng(identity_key, purpose)  # noqa: E731
    return Rhythm(
        timezone=tz,
        wake_hour=_clamp(r("wake").gauss(float(ref.WAKE_HOUR), 1.0), 5.0, 10.5),
        sleep_hours=_clamp(r("sleep").gauss(float(ref.SLEEP_HOURS), 0.7), 6.0, 9.5),
        daily_peak=_clamp(r("peak").gauss(float(ref.DAILY_PEAK), 0.08), 0.45, 0.95),
        weekend_factor=_clamp(r("weekend").gauss(float(ref.WEEKEND_FACTOR), 0.12), 0.5, 1.2),
        weekend_shift_h=_clamp(r("weekend_shift").gauss(float(ref.WEEKEND_SHIFT_H), 0.5), 0.0, 2.5),
        # Heavy-tailed between personas: most visit a couple of times a day,
        # a few far more.
        sessions_per_day=_clamp(float(ref.SESSIONS_PER_DAY) * r("rate").lognormvariate(0.0, 0.5), 0.4, 8.0),
        gap_sigma=_clamp(r("gap_sigma").gauss(float(ref.GAP_SIGMA), 0.12), 1.1, 1.8),
        session_median_min=float(ref.SESSION_LENGTH_MIN) * r("length").lognormvariate(0.0, 0.25),
        session_sigma=float(ref.SESSION_LENGTH_SIGMA),
    )


@dataclass(frozen=True)
class PlannedSession:
    start: datetime   # timezone-aware, UTC
    length_s: float

    @property
    def end(self) -> datetime:
        return self.start + timedelta(seconds=self.length_s)


def ramp(account_age_days: float) -> float:
    """Share of full activity at a given account age (time.ramp_up)."""
    start, days = float(ref.RAMP_UP_START), float(ref.RAMP_UP_DAYS)
    return start + (1.0 - start) * _clamp(account_age_days / days, 0.0, 1.0)


def _mean_weight(rhythm: Rhythm) -> float:
    """Average of weight() over a week: how much activity time a real day holds."""
    base = datetime(2026, 1, 5, tzinfo=timezone.utc)  # a Monday
    samples = [rhythm.weight(base + timedelta(minutes=20 * i)) for i in range(7 * 72)]
    return max(1e-3, sum(samples) / len(samples))


_STEP = timedelta(minutes=5)


def plan_sessions(
    rhythm: Rhythm,
    start: datetime,
    end: datetime,
    *,
    account_created: Optional[datetime] = None,
    rng: Optional[random.Random] = None,
) -> list[PlannedSession]:
    """Sessions between start and end (both timezone-aware).

    Time rescaling: lognormal gaps are drawn in *activity time*, a clock that
    runs at weight() x ramp() - stopped while the persona sleeps, fastest at
    its daily peak - and mapped back to wall time. Unlike thinning a process
    at random (which turns any process toward Poisson, B -> 0), this keeps the
    gaps bursty and adds the daily rhythm on top. A start that would fall
    inside the previous session, or within the session cutoff after it, would
    merge with it, so it is dropped.
    """
    if start.tzinfo is None or end.tzinfo is None:
        raise ValueError("start and end must be timezone-aware")
    rng = rng or random.Random()
    # Activity time per real day at full activity is _mean_weight days; size
    # the gaps so that averages sessions_per_day.
    mean_gap = 86_400.0 * _mean_weight(rhythm) / rhythm.sessions_per_day
    median_gap = mean_gap / math.exp(rhythm.gap_sigma ** 2 / 2)
    cutoff = timedelta(minutes=float(ref.SESSION_CUTOFF_MIN))

    def next_gap() -> float:
        return rng.lognormvariate(math.log(median_gap), rhythm.gap_sigma)

    sessions: list[PlannedSession] = []
    owed = rng.uniform(0, median_gap)  # activity seconds until the next start
    t = start
    while t < end:
        age = (t - account_created).total_seconds() / 86_400 if account_created else 1e9
        rate = rhythm.weight(t) * ramp(age)
        step_s = _STEP.total_seconds()
        while rate > 0 and owed <= rate * step_s:
            # The start falls inside this step; place it at the exact second.
            at = t + timedelta(seconds=owed / rate)
            step_s -= owed / rate
            t = at
            if at < end and (not sessions or at >= sessions[-1].end + cutoff):
                length = min(4 * 3600.0, rng.lognormvariate(
                    math.log(rhythm.session_median_min * 60.0), rhythm.session_sigma))
                sessions.append(PlannedSession(at, max(20.0, length)))
            owed = next_gap()
        owed -= rate * step_s
        t += timedelta(seconds=step_s)
    return sessions


# --- what to do with what is read ----------------------------------------------

@dataclass(frozen=True)
class ActionMix:
    """Chances, per post read, of acting on it. Ordered vote > comment > post
    (mix.*); the persona's participation level scales all three, and is
    heavy-tailed across a fleet (mix.participation_sigma, van Mierlo 2014)."""

    vote: float
    comment: float
    post: float

    def after_reading(self, rng: Optional[random.Random] = None) -> list[str]:
        """What, if anything, to do with one post just read."""
        rng = rng or random
        done = []
        if rng.random() < self.vote:
            done.append("vote")
        if rng.random() < self.comment:
            done.append("comment")
        return done

    def posts_in(self, items_read: int, rng: Optional[random.Random] = None) -> int:
        """Own posts to make over a stretch in which `items_read` were read."""
        rng = rng or random
        return sum(1 for _ in range(items_read) if rng.random() < self.post)


def mix_for(identity_key: str) -> ActionMix:
    r = _rng(identity_key, "mix")
    level = r.lognormvariate(0.0, float(ref.PARTICIPATION_SIGMA))
    vote = _clamp(float(ref.VOTE_PER_READ) * level ** 0.6 * r.lognormvariate(0.0, 0.2), 0.005, 0.5)
    comment = _clamp(float(ref.COMMENT_PER_READ) * level * r.lognormvariate(0.0, 0.2), 0.0005, vote * 0.5)
    post = _clamp(float(ref.POST_PER_READ) * level ** 1.2 * r.lognormvariate(0.0, 0.2), 0.0, comment * 0.5)
    return ActionMix(vote, comment, post)
