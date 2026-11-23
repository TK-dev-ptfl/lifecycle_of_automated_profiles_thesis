"""Account-level timing, measured the way the detection literature measures it.

Input is a list of event times (an account's actions, or its session starts);
output is the numbers that separate human from automated timing in the
papers, so the same functions run on our personas' plans and logs and on
consented human data (Social Lab), and the two can be compared:

    burstiness           Goh & Barabasi 2008: B = (sigma - m)/(sigma + m) of the gaps.
                         -1 periodic, 0 Poisson, toward 1 bursty. Humans: high.
    burstiness_finite    Kim & Jo 2016 correction for few events (formula
                         unverified, see the literature review).
    memory               Goh & Barabasi 2008: correlation of consecutive gaps.
                         Humans: ~0.
    corrected_conditional_entropy
                         Chu et al. 2012 (after Porta et al.): regular,
                         timer-driven gaps give low entropy. Needs >100 events.
    hourly_profile / weekday_profile
                         share of events per local hour / weekday.
    nightly_gap          longest inactive window per local day: a person has
                         one, roughly the same each night; a bot has none.
    clock_alignment      chi-square tests that seconds-of-minute and
                         minutes-of-hour are uniform (cron and timers are not;
                         Zhang & Paxson 2011, method unverified).
    synchrony            how much more often two accounts act within a window of
                         each other than independent accounts would (SynchroTrap,
                         DeBot). A self-audit for a fleet, not a target.

Pure Python, no numpy, so it runs inside the backend.
"""
from __future__ import annotations

import bisect
import math
from collections import Counter
from datetime import datetime, timedelta
from typing import Iterable, Optional, Sequence
from zoneinfo import ZoneInfo

from app.behaviour import reference as ref


def gaps(times: Sequence[datetime]) -> list[float]:
    """Seconds between consecutive events, in time order."""
    ordered = sorted(times)
    return [(b - a).total_seconds() for a, b in zip(ordered, ordered[1:])]


def _mean_sd(values: Sequence[float]) -> tuple[float, float]:
    m = sum(values) / len(values)
    return m, math.sqrt(sum((v - m) ** 2 for v in values) / len(values))


def burstiness(intervals: Sequence[float]) -> Optional[float]:
    if len(intervals) < 2:
        return None
    m, sd = _mean_sd(intervals)
    return None if m + sd == 0 else (sd - m) / (sd + m)


def burstiness_finite(intervals: Sequence[float]) -> Optional[float]:
    """Kim & Jo 2016: B corrected for n events, so a young account with few
    events is not judged by a biased estimate."""
    n = len(intervals)
    if n < 2:
        return None
    m, sd = _mean_sd(intervals)
    if m == 0:
        return None
    r = sd / m
    a, b = math.sqrt(n + 1), math.sqrt(n - 1)
    denom = (a - 2) * r + b
    return None if denom == 0 else (a * r - b) / denom


def memory(intervals: Sequence[float]) -> Optional[float]:
    if len(intervals) < 3:
        return None
    x, y = intervals[:-1], intervals[1:]
    mx, sx = _mean_sd(x)
    my, sy = _mean_sd(y)
    if sx == 0 or sy == 0:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (len(x) * sx * sy)


def corrected_conditional_entropy(intervals: Sequence[float], bins: int = 5, max_length: int = 6) -> Optional[float]:
    """Porta et al.'s corrected conditional entropy, minimum over pattern
    lengths, as Chu et al. 2012 use it. Gaps are binned by quantile, so the
    value is about the *order* of gaps, not their size. Lower = more regular."""
    if len(intervals) < 20:
        return None
    ordered = sorted(intervals)
    edges = [ordered[int(len(ordered) * k / bins)] for k in range(1, bins)]
    symbols = [sum(v > e for e in edges) for v in intervals]

    def entropy(length: int) -> tuple[float, float]:
        patterns = Counter(tuple(symbols[i:i + length]) for i in range(len(symbols) - length + 1))
        total = sum(patterns.values())
        h = -sum(c / total * math.log(c / total) for c in patterns.values())
        unique = sum(1 for c in patterns.values() if c == 1) / total
        return h, unique

    h1, _ = entropy(1)
    best = h1
    previous = h1
    for length in range(2, max_length + 1):
        h, unique = entropy(length)
        ce = h - previous
        best = min(best, ce + unique * h1)
        previous = h
    return best


def hourly_profile(times: Iterable[datetime], tz: str = "UTC") -> list[float]:
    zone = ZoneInfo(tz)
    counts = Counter(t.astimezone(zone).hour for t in times)
    total = sum(counts.values()) or 1
    return [counts.get(h, 0) / total for h in range(24)]


def weekday_profile(times: Iterable[datetime], tz: str = "UTC") -> list[float]:
    zone = ZoneInfo(tz)
    counts = Counter(t.astimezone(zone).weekday() for t in times)
    total = sum(counts.values()) or 1
    return [counts.get(d, 0) / total for d in range(7)]


def nightly_gap(times: Sequence[datetime], tz: str = "UTC") -> dict:
    """Longest gap between consecutive events that spans local 03:00, per night.

    Returns the median length in hours and how much it varies (IQR). A person:
    a long gap every night, similar from night to night. A bot: no night.
    """
    zone = ZoneInfo(tz)
    ordered = sorted(t.astimezone(zone) for t in times)
    nights = []
    for a, b in zip(ordered, ordered[1:]):
        three = a.replace(hour=3, minute=0, second=0, microsecond=0)
        if three <= a:
            three += timedelta(days=1)
        if three < b:
            nights.append((b - a).total_seconds() / 3600)
    if not nights:
        return {"nights": 0, "median_h": None, "iqr_h": None}
    nights.sort()
    q = lambda p: nights[min(len(nights) - 1, int(p * len(nights)))]  # noqa: E731
    return {"nights": len(nights), "median_h": round(q(0.5), 2), "iqr_h": round(q(0.75) - q(0.25), 2)}


def _chi_square_p(stat: float, dof: int) -> float:
    """Upper tail of chi-square via Wilson-Hilferty; plenty for a flag."""
    if dof <= 0:
        return 1.0
    z = ((stat / dof) ** (1 / 3) - (1 - 2 / (9 * dof))) / math.sqrt(2 / (9 * dof))
    return 0.5 * math.erfc(z / math.sqrt(2))


def clock_alignment(times: Sequence[datetime]) -> dict:
    """Are seconds-of-minute and minutes-of-hour uniform? Small p = aligned
    to the clock, which people are not."""
    def test(values: list[int], k: int) -> Optional[float]:
        if len(values) < 5 * k:
            return None
        expected = len(values) / k
        counts = Counter(values)
        stat = sum((counts.get(i, 0) - expected) ** 2 / expected for i in range(k))
        return _chi_square_p(stat, k - 1)

    return {
        "second_of_minute_p": test([t.second for t in times], 60),
        "minute_of_hour_p": test([t.minute for t in times], 60),
    }


def sessions(times: Sequence[datetime], cutoff_min: float = float(ref.SESSION_CUTOFF_MIN)) -> list[list[datetime]]:
    """Groups events into sessions: a gap over the cutoff starts a new one
    (60 min, Singer et al. 2016; Halfaker et al. 2015)."""
    ordered = sorted(times)
    out: list[list[datetime]] = []
    for t in ordered:
        if out and (t - out[-1][-1]).total_seconds() <= cutoff_min * 60:
            out[-1].append(t)
        else:
            out.append([t])
    return out


def gap_modes(times: Sequence[datetime]) -> dict:
    """Typical gap inside sessions and between them, in minutes, next to
    Singer et al.'s Reddit commenting modes (6.85 min and ~13 h). Meant for an
    account's *comment* times; for other actions the reference does not apply."""
    split = float(ref.SESSION_CUTOFF_MIN) * 60
    g = gaps(times)
    within = sorted(x for x in g if x <= split)
    between = sorted(x for x in g if x > split)
    med = lambda v: round(v[len(v) // 2] / 60, 2) if v else None  # noqa: E731
    return {
        "within_min": med(within), "between_min": med(between),
        "reddit_within_min": float(ref.WITHIN_SESSION_GAP_MIN),
        "reddit_between_min": float(ref.BETWEEN_SESSION_GAP_MIN),
    }


def synchrony(a: Sequence[datetime], b: Sequence[datetime], window_s: float = 1800.0) -> Optional[float]:
    """Events of `a` with an event of `b` within window_s, divided by what two
    independent accounts with the same activity would show. ~1 = independent;
    well above 1 = acting together. Coarse on purpose: it compares rates over
    the shared period, ignoring both accounts' daily rhythms, so humans in one
    timezone already score somewhat above 1 - compare against a human baseline."""
    if not a or not b:
        return None
    start = max(min(a), min(b))
    end = min(max(a), max(b))
    span = (end - start).total_seconds()
    if span <= 0:
        return None
    a_in = [t for t in a if start <= t <= end]
    b_sorted = sorted(t for t in b if start <= t <= end)
    if not a_in or not b_sorted:
        return None
    keys = [t.timestamp() for t in b_sorted]
    hits = 0
    for t in a_in:
        i = bisect.bisect_left(keys, t.timestamp() - window_s)
        if i < len(keys) and keys[i] <= t.timestamp() + window_s:
            hits += 1
    rate_b = len(b_sorted) / span
    expected = 1.0 - math.exp(-rate_b * 2 * window_s)
    return (hits / len(a_in)) / expected if expected > 0 else None


def timing_report(times: Sequence[datetime], tz: str = "UTC") -> dict:
    """Everything above for one account, rounded, for logs and comparisons."""
    g = gaps(times)
    r = lambda v: None if v is None else round(v, 3)  # noqa: E731
    sess = sessions(times)
    return {
        "events": len(times),
        "burstiness": r(burstiness(g)),
        "burstiness_finite": r(burstiness_finite(g)),
        "memory": r(memory(g)),
        "cce": r(corrected_conditional_entropy(g)),
        "sessions": len(sess),
        "nightly_gap": nightly_gap(times, tz),
        "clock": {k: r(v) for k, v in clock_alignment(times).items()},
        "hourly": [round(v, 3) for v in hourly_profile(times, tz)],
        "weekday": [round(v, 3) for v in weekday_profile(times, tz)],
    }
