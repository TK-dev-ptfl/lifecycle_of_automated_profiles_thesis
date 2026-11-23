"""Pauses and delays, as distributions rather than constants.

Every other primitive gets its timing from here, so "how human does this run
feel" is tunable in one place and testable without waiting in real time: each
function returns the number of seconds it will sleep for, and `sleeper` can be
swapped for a recorder.
"""
from __future__ import annotations

import asyncio
import math
import random
from typing import Awaitable, Callable, Optional

from app.behaviour import reference as ref

Sleeper = Callable[[float], Awaitable[None]]


async def _real_sleep(seconds: float) -> None:
    await asyncio.sleep(seconds)


def lognormal_delay(median_s: float, spread: float = 0.45, cap_s: float | None = None) -> float:
    """A delay drawn from a log-normal distribution around median_s.

    Log-normal rather than uniform because that is the shape human reaction and
    decision times actually have: a floor nobody beats, a dense cluster just
    above it, and a long thin tail of distractions. Uniform noise is itself a
    signal - real timings are never evenly spread across a window.
    """
    value = random.lognormvariate(0.0, spread) * median_s
    if cap_s is not None:
        value = min(value, cap_s)
    return max(0.0, value)


async def pause(
    median_s: float,
    spread: float = 0.45,
    cap_s: float | None = None,
    sleeper: Sleeper = _real_sleep,
) -> float:
    """Sleeps for a lognormal_delay and returns how long it slept, so callers
    can log it and tests can assert on it without the clock being involved."""
    seconds = lognormal_delay(median_s, spread=spread, cap_s=cap_s)
    await sleeper(seconds)
    return seconds


async def think(sleeper: Sleeper = _real_sleep) -> float:
    """The gap before a deliberate action - deciding to click something, moving
    on to the next field. Around half a second."""
    return await pause(0.55, spread=0.5, cap_s=4.0, sleeper=sleeper)


async def read(sleeper: Sleeper = _real_sleep) -> float:
    """Looking at something new: a page that just loaded, a modal that just
    opened. Seconds, not milliseconds, and occasionally much longer."""
    return await pause(2.2, spread=0.55, cap_s=12.0, sleeper=sleeper)


def reading_time_s(text: str, words_per_minute: float = float(ref.READING_WPM)) -> float:
    """Time to read a passage straight through at a persona's reading speed
    (read.wpm: 238 wpm silent, Brysbaert 2019). No jitter: item_dwell_s adds
    how people actually spend time on a post."""
    words = max(1, len(text.split()))
    return words / max(60.0, words_per_minute) * 60.0


def item_dwell_s(
    text: str,
    *,
    words_per_minute: float = float(ref.READING_WPM),
    shape: float = float(ref.DWELL_SHAPE),
    engagement: float = 1.0,
    rng: Optional[random.Random] = None,
) -> float:
    """How long one post in a feed is looked at.

    Reading time scaled by a Weibull draw with mean 1 and shape k < 1
    (read.dwell_shape, Liu, White & Dumais 2010): most posts get a fraction of
    their reading time - screened and skipped - and a few get read in full or
    re-read, the heavy tail. A constant dwell per post, or one that is simply
    proportional to length, is a flat, machine-shaped signal.

    engagement < 1 shortens it; the executor lowers it as a session goes on
    (read.session_drift). Never below a glance (read.glance).
    """
    rng = rng or random
    full = reading_time_s(text, words_per_minute)
    scale = 1.0 / math.gamma(1.0 + 1.0 / shape)
    share = min(4.0, rng.weibullvariate(scale, shape))
    return max(float(ref.GLANCE_S) * rng.uniform(0.8, 1.4), full * share * engagement)
