"""Does the generator reproduce the literature? Measure it and compare.

For every reference value the models are supposed to reproduce, this
generates behaviour with the models, measures it the way the source measured
it, and compares. tests/behaviour/test_literature_calibration.py asserts every
row is within tolerance; the command prints the table that
docs/behaviour/FEATURES.md quotes:

    .venv/Scripts/python.exe -m app.behaviour.evaluation.calibration

Rows are about the *generator*. Whether the result also looks human to a
detector is a separate question, answered in the feed lab
(docs/behaviour/TEST_ENVIRONMENT.md).
"""
from __future__ import annotations

import math
import random
import statistics
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from app.behaviour import reference as ref
from app.behaviour.evaluation import timing_stats
from app.behaviour.primitives import keyboard, mouse, timing
from app.behaviour.schedule import mix_for, plan_sessions, rhythm_for


@dataclass(frozen=True)
class Row:
    ref_id: str
    what: str
    literature: float
    generated: float
    tolerance: float
    # "near": within tolerance of the target. "min": at least target - tolerance.
    # "max": at most target + tolerance.
    kind: str = "near"

    @property
    def ok(self) -> bool:
        if self.kind == "min":
            return self.generated >= self.literature - self.tolerance
        if self.kind == "max":
            return self.generated <= self.literature + self.tolerance
        return abs(self.generated - self.literature) <= self.tolerance

    @property
    def target(self) -> str:
        if self.kind == "min":
            return f">= {self.literature - self.tolerance:g}"
        if self.kind == "max":
            return f"<= {self.literature + self.tolerance:g}"
        return f"{self.literature:g} +/- {self.tolerance:g}"


def _pointing(n: int, rng: random.Random) -> dict:
    peaks, strokes, headings, impulses, overshoots, throughputs = [], [], [], [], [], []
    for _ in range(n):
        start = (rng.uniform(100, 400), rng.uniform(100, 700))
        end = (rng.uniform(800, 1300), rng.uniform(100, 700))
        plan = mouse.plan_movement(start, end, target_size=40.0, rng=rng)
        strokes.append(len(plan))
        samples = mouse.sample_movement(start, end, plan, rng)
        times, points, t = [], [start], 0.0
        for x, y, wait in samples:
            t += wait
            times.append(t)
            points.append((x, y))
        speeds = [math.dist(points[i], points[i + 1]) / samples[i][2] for i in range(len(samples))]
        smooth = [statistics.fmean(speeds[max(0, i - 1):i + 2]) for i in range(len(speeds))]
        k = max(range(len(smooth)), key=smooth.__getitem__)
        peaks.append(times[k] / times[-1])
        chord = math.atan2(end[1] - start[1], end[0] - start[0])
        heading = math.atan2(points[k + 1][1] - points[k][1], points[k + 1][0] - points[k][0])
        headings.append(math.degrees(abs((heading - chord + math.pi) % (2 * math.pi) - math.pi)))
        acc = [b - a for a, b in zip(smooth, smooth[1:])]
        impulses.append(sum(1 for a, b in zip(acc, acc[1:]) if (a > 0) != (b > 0)) / times[-1])
        distance = math.dist(start, end)
        ux, uy = (end[0] - start[0]) / distance, (end[1] - start[1]) / distance
        past = max((x - start[0]) * ux + (y - start[1]) * uy for x, y in points) - distance
        if past > 1.0:
            overshoots.append(past / ref.PX_PER_MM)
        bits = math.log2(distance / 40.0 + 1)
        throughputs.append(bits / max(0.05, times[-1] - float(ref.POINTING_INTERCEPT)))
    return {
        "peak": statistics.fmean(peaks), "strokes": statistics.fmean(strokes),
        "heading": statistics.fmean(headings), "impulses": statistics.fmean(impulses),
        "overshoot_mm": statistics.fmean(overshoots), "throughput": statistics.median(throughputs),
    }


def _typing(rng: random.Random) -> dict:
    text = ("i read the whole thread and honestly the second answer is right. it is not "
            "about the price, it is about how long the thing lasts. thanks for posting! ") * 4
    rates, holds, rolls, backspace, kspc = [], [], [], [], []
    for _ in range(12):
        events = keyboard.plan_keystrokes(
            text, words_per_minute=float(ref.TYPING_WPM), rollover=float(ref.ROLLOVER_SHARE),
            typo_rate=float(ref.TYPO_RATE), rng=rng)
        downs = [e for e in events if e.kind == "down"]
        rates.append(len(text) / 5 / ((downs[-1].at_ms - downs[0].at_ms) / 60_000))
        held: dict[str, float] = {}
        rolled = 0
        for e in events:
            if e.kind == "down":
                rolled += bool(held)
                held[e.key] = e.at_ms
            else:
                holds.append(e.at_ms - held.pop(e.key))
        rolls.append(rolled / len(downs))
        backspace.append(sum(d.key == "Backspace" for d in downs) / len(downs))
        kspc.append(len(downs) / len(text))
    return {
        "wpm": statistics.fmean(rates), "hold": statistics.median(holds),
        "rollover": statistics.fmean(rolls), "backspace": statistics.fmean(backspace),
        "kspc": statistics.fmean(kspc),
    }


def _reading(rng: random.Random) -> dict:
    words = 150
    text = "word " * words
    dwell = [timing.item_dwell_s(text, rng=rng) for _ in range(6000)]
    return {
        "wpm": words / statistics.fmean(dwell) * 60,
        "median_over_mean": statistics.median(dwell) / statistics.fmean(dwell),
    }


def _schedule(personas: int, days: int) -> dict:
    start = datetime(2026, 1, 5, tzinfo=timezone.utc)
    end = start + timedelta(days=days)
    short, total, bursts, memories, night, weekday, weekend, pooled = 0, 0, [], [], [], [], [], []
    for i in range(personas):
        key = f"calibration-persona-{i}"
        rhythm = rhythm_for(key, "Europe/Bratislava")
        plan = plan_sessions(rhythm, start, end, rng=random.Random(i))
        times = [s.start for s in plan]
        short += sum(s.length_s < 100 for s in plan)
        total += len(plan)
        g = timing_stats.gaps(times)
        bursts.append(timing_stats.burstiness(g))
        memories.append(timing_stats.memory(g))
        hours = timing_stats.hourly_profile(times, rhythm.timezone)
        night.append(sum(hours[1:5]))
        profile = timing_stats.weekday_profile(times, rhythm.timezone)
        weekday.append(statistics.fmean(profile[:5]))
        weekend.append(statistics.fmean(profile[5:]))
        pooled.extend(times)
    return {
        "short_share": short / total, "burstiness": statistics.median(bursts),
        "memory": statistics.median(memories), "night_share": statistics.fmean(night),
        "weekend_ratio": statistics.fmean(weekend) / statistics.fmean(weekday),
        "clock_p": timing_stats.clock_alignment(pooled)["second_of_minute_p"],
    }


def _mix(personas: int) -> dict:
    shares = []
    for i in range(personas):
        mix = mix_for(f"calibration-persona-{i}")
        acts = mix.vote + mix.comment + mix.post
        shares.append(1.0 / (1.0 + acts))
    ordered = sum(
        1 for i in range(personas)
        if (m := mix_for(f"calibration-persona-{i}")).vote > m.comment > m.post
    ) / personas
    return {"browse_share": statistics.median(shares), "ordered": ordered}


def report(seed: int = 20261116) -> list[Row]:
    rng = random.Random(seed)
    p = _pointing(500, rng)
    k = _typing(rng)
    r = _reading(rng)
    s = _schedule(40, 28)
    m = _mix(200)
    return [
        Row("mouse.peak_velocity_at", "speed peak, share of movement time", float(ref.PEAK_VELOCITY_AT), p["peak"], 0.04),
        Row("mouse.submovements", "submovements per aimed movement", float(ref.SUBMOVEMENTS), p["strokes"], 0.25),
        Row("mouse.overshoot", "overshoot past target, mm (overshooting moves)", float(ref.OVERSHOOT_MM), p["overshoot_mm"], 0.8),
        Row("mouse.heading_error", "heading error at peak speed, degrees", float(ref.HEADING_ERROR_DEG), p["heading"], 1.2),
        Row("mouse.impulses", "accel/decel impulses per second", float(ref.VELOCITY_IMPULSES), p["impulses"], 1.5),
        Row("mouse.throughput", "bits / (movement time - intercept), median", float(ref.POINTING_THROUGHPUT), p["throughput"], 0.6),
        Row("keys.wpm", "effective words per minute", float(ref.TYPING_WPM), k["wpm"], 5.0),
        Row("keys.hold", "median key hold, ms", float(ref.KEY_HOLD_MS), k["hold"], 12.0),
        Row("keys.rollover", "share of keys pressed while another is held", float(ref.ROLLOVER_SHARE), k["rollover"], 0.08),
        Row("keys.typo_rate", "backspaces, share of keystrokes (Dhakal 5.9-6.5%)", 0.062, k["backspace"], 0.012),
        Row("keys.typo_rate", "keystrokes per character (Dhakal KSPC 1.173)", 1.173, k["kspc"], 0.06),
        Row("read.wpm", "words per minute over many posts", float(ref.READING_WPM), r["wpm"], 24.0),
        Row("read.dwell_shape", "median / mean dwell (< 1: screen and glean)", 0.7, r["median_over_mean"], 0.2),
        Row("time.session_length", "share of sessions under 100 s (Wang: 10%)", 0.10, s["short_share"], 0.05),
        Row("time.gap_sigma", "burstiness B of session gaps (human: bursty, > 0)", 0.15, s["burstiness"], 0.0, "min"),
        Row("time.gap_sigma", "memory M of session gaps (human: ~0)", 0.0, s["memory"], 0.15),
        Row("time.sleep", "share of sessions starting 01:00-05:00 local (flat bot: 0.17)", 0.0, s["night_share"], 0.03, "max"),
        Row("time.weekend", "weekend / weekday activity per day", float(ref.WEEKEND_FACTOR), s["weekend_ratio"], 0.15),
        Row("time.session_cutoff", "clock alignment p, seconds of minute, all personas (cron: ~0)", 0.01, s["clock_p"], 0.0, "min"),
        Row("mix.browse_share", "share of actions that are reading", float(ref.BROWSE_SHARE), m["browse_share"], 0.05),
        Row("mix.vote", "personas with vote > comment > post", 1.0, m["ordered"], 0.0),
    ]


def as_markdown(rows: list[Row]) -> str:
    lines = [
        f"Generated by `python -m app.behaviour.evaluation.calibration`, behaviour {ref.BEHAVIOUR_VERSION}.",
        "",
        "| Ref | Measured on generated behaviour | Target | Generated | OK |",
        "|---|---|---|---|---|",
    ]
    for row in rows:
        lines.append(f"| `{row.ref_id}` | {row.what} | {row.target} | {row.generated:.3g} | "
                     f"{'yes' if row.ok else '**no**'} |")
    return "\n".join(lines)


if __name__ == "__main__":
    print(as_markdown(report()))
