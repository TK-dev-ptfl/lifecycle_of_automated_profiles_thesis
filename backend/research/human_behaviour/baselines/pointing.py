"""Pointing generators: ours, our earlier attempts, and the usual naive ones.

Every generator takes a start and an end point and returns one movement as
(t_ms, x, y) samples, starting at t = 0 on the start point and ending on the
end point. Positions are rounded to whole pixels, as browsers report them.
Each generator is labelled with where it comes from, because the comparison is
the point: does the literature-calibrated model move more like a hand than
what it replaced and what bots commonly use?

    linear           [NAIVE] straight line at constant speed, one event per
                     frame - what Playwright's mouse.move(steps=n) produces.
    becaptcha_fn     [LIT] BeCAPTCHA-Mouse Method 1 (Acien et al. 2022):
                     linear/quadratic/exponential shape x constant/log/
                     Gaussian velocity. The detector was trained against this
                     family, so it is the "seen" generator.
    windmouse        [GREY] WindMouse (B. J. Land, 2021, public blog/code):
                     gravity pulls to the target, wind adds wander. A common
                     choice in automation tooling; never seen by the detector.
    ours_v0_bezier   [ATTEMPT 0, git 4949252, 2026-10-07] cubic Bezier with
                     random bow, sampled at sub-linear steps, 4-16 ms apart.
    ours_v1_minjerk  [ATTEMPT 1, git 0d76eff, 2026-10-11] Bezier shape, Fitts
                     duration, skewed minimum-jerk speed profile, smoothed
                     tremor.
    ours_v2_siglog   [ATTEMPT 2, behaviour 2026.11-lit1, 2026-11-23]
                     sigma-lognormal submovements calibrated on Phillips &
                     Triggs 2000 (app.behaviour.primitives.mouse).

v0 and v1 are copied verbatim (apart from returning samples instead of
driving a mouse) from the commits named, so they can be re-measured.
"""
from __future__ import annotations

import math
import random
from typing import Callable, Optional

from app.behaviour.primitives import mouse as current

Point = tuple[float, float]
Sample = tuple[float, float, float]  # (t_ms, x, y)
Generator = Callable[[Point, Point, random.Random], list[Sample]]


def _finish(samples: list[Sample]) -> list[Sample]:
    return [(t, float(round(x)), float(round(y))) for t, x, y in samples]


def _dist(a: Point, b: Point) -> float:
    return math.hypot(b[0] - a[0], b[1] - a[1])


# --- naive ------------------------------------------------------------------------

def linear(start: Point, end: Point, rng: random.Random) -> list[Sample]:
    steps = max(8, int(_dist(start, end) / 25))
    out = [(0.0, *start)]
    for i in range(1, steps + 1):
        s = i / steps
        out.append((i * 16.7, start[0] + (end[0] - start[0]) * s, start[1] + (end[1] - start[1]) * s))
    return _finish(out)


def becaptcha_fn(start: Point, end: Point, rng: random.Random) -> list[Sample]:
    """BeCAPTCHA-Mouse Method 1, as re-implemented in the classifier's
    train.py (synthetic_like), but with its own Fitts-like timing instead of a
    real stroke's timestamps."""
    distance = _dist(start, end)
    duration = 120 + 150 * math.log2(distance / 40 + 1) * rng.uniform(0.8, 1.2)
    m = max(8, int(duration / 16))
    (x0, y0), (x1, y1) = start, end
    dx, dy = x1 - x0, y1 - y0
    span = distance or 1.0
    nx, ny = -dy / span, dx / span
    shape = rng.choice(("linear", "quadratic", "exponential"))
    profile = rng.choice(("constant", "logarithmic", "gaussian"))
    a, k, sigma = rng.uniform(-0.35, 0.35), rng.uniform(1.0, 4.0), rng.uniform(0.15, 0.3)

    def cdf(u: float) -> float:
        return 0.5 * (1 + math.erf((u - 0.5) / (sigma * math.sqrt(2))))

    def progress(u: float) -> float:
        if profile == "constant":
            return u
        if profile == "logarithmic":
            return (math.exp(k * u) - 1) / (math.exp(k) - 1)
        return (cdf(u) - cdf(0)) / (cdf(1) - cdf(0))

    def offset(s: float) -> float:
        if shape == "linear":
            return 0.0
        if shape == "quadratic":
            return 4 * a * span * s * (1 - s)
        return a * span * ((math.exp(k * s) - 1) / (math.exp(k) - 1) - s)

    out = []
    for i in range(m):
        s = progress(i / (m - 1))
        h = offset(s)
        out.append((i * duration / (m - 1), x0 + dx * s + nx * h, y0 + dy * s + ny * h))
    return _finish(out)


def windmouse(start: Point, end: Point, rng: random.Random) -> list[Sample]:
    """WindMouse with its commonly used defaults (G0=9, W0=3, M0=15, D0=12),
    one event per ~16 ms."""
    g0, w0, m0, d0 = 9.0, 3.0, 15.0, 12.0
    x, y = start
    vx = vy = wx = wy = 0.0
    t = 0.0
    out = [(t, x, y)]
    sqrt3, sqrt5 = math.sqrt(3), math.sqrt(5)
    for _ in range(2000):
        dist = math.hypot(end[0] - x, end[1] - y)
        if dist < 1:
            break
        w = min(w0, dist)
        if dist >= d0:
            wx = wx / sqrt3 + (rng.random() * 2 - 1) * w / sqrt5
            wy = wy / sqrt3 + (rng.random() * 2 - 1) * w / sqrt5
        else:
            wx /= sqrt3
            wy /= sqrt3
            m0 = m0 / sqrt3 if m0 >= 3 else rng.random() * 3 + 3
        vx += wx + g0 * (end[0] - x) / dist
        vy += wy + g0 * (end[1] - y) / dist
        v = math.hypot(vx, vy)
        if v > m0:
            clip = m0 / 2 + rng.random() * m0 / 2
            vx, vy = vx / v * clip, vy / v * clip
        x, y = x + vx, y + vy
        t += 16.0
        out.append((t, x, y))
    out.append((t + 16.0, *end))
    return _finish(out)


# --- our attempts ----------------------------------------------------------------------

def _cubic(p0: Point, c1: Point, c2: Point, p1: Point, t: float) -> Point:
    u = 1 - t
    return (
        u**3 * p0[0] + 3 * u**2 * t * c1[0] + 3 * u * t**2 * c2[0] + t**3 * p1[0],
        u**3 * p0[1] + 3 * u**2 * t * c1[1] + 3 * u * t**2 * c2[1] + t**3 * p1[1],
    )


def ours_v0_bezier(start: Point, end: Point, rng: random.Random) -> list[Sample]:
    """git 4949252: bezier_path() + move_to()."""
    distance = _dist(start, end)
    steps = int(max(8, min(60, distance ** 0.55)))
    (x0, y0), (x1, y1) = start, end
    dx, dy = x1 - x0, y1 - y0
    nx, ny = -dy / distance, dx / distance
    bow = distance * 0.22

    def control(at: float) -> Point:
        offset = rng.uniform(-bow, bow)
        return (x0 + dx * at + nx * offset, y0 + dy * at + ny * offset)

    c1, c2 = control(0.33), control(0.66)
    t = 0.0
    out = [(t, x0, y0)]
    for i in range(steps):
        t += rng.uniform(4, 16)
        out.append((t, *_cubic(start, c1, c2, end, (i + 1) / steps)))
    out[-1] = (t, x1, y1)
    return _finish(out)


def ours_v1_minjerk(start: Point, end: Point, rng: random.Random, target_size: float = 40.0) -> list[Sample]:
    """git 0d76eff: human_path() with Fitts timing and a skewed minimum-jerk
    speed profile."""
    distance = _dist(start, end)
    bits = math.log2(distance / max(8.0, target_size) + 1.0)
    duration = rng.uniform(0.07, 0.15) + rng.uniform(0.08, 0.13) * bits
    samples = max(5, int(duration / rng.uniform(0.010, 0.016)))
    (x0, y0), (x1, y1) = start, end
    dx, dy = x1 - x0, y1 - y0
    nx, ny = -dy / distance, dx / distance
    bow = distance * 0.22
    side = rng.choice((-1.0, 1.0))
    o1 = side * bow * rng.uniform(0.5, 1.0)
    o2 = (side if rng.random() < 0.8 else -side) * bow * rng.uniform(0.5, 1.0)
    c1 = (x0 + dx * 0.33 + nx * o1, y0 + dy * 0.33 + ny * o1)
    c2 = (x0 + dx * 0.66 + nx * o2, y0 + dy * 0.66 + ny * o2)
    skew = rng.uniform(0.78, 0.95)
    tremor_px = min(1.6, 0.35 + distance / 900.0)
    wobble = 0.0
    t = 0.0
    out = [(t, x0, y0)]
    for i in range(1, samples + 1):
        tau = (i / samples) ** skew
        s = 10 * tau**3 - 15 * tau**4 + 6 * tau**5
        bx, by = _cubic(start, c1, c2, end, s)
        wobble = 0.65 * wobble + rng.gauss(0.0, tremor_px)
        fade = 1.0 - s
        t += duration / samples * rng.uniform(0.7, 1.3) * 1000
        out.append((t, bx + nx * wobble * fade, by + ny * wobble * fade))
    out[-1] = (t, x1, y1)
    return _finish(out)


def ours_v2_siglog(start: Point, end: Point, rng: random.Random, target_size: float = 40.0) -> list[Sample]:
    """The current model, app.behaviour.primitives.mouse."""
    plan = current.plan_movement(start, end, target_size=target_size, rng=rng)
    t = 0.0
    out = [(t, *start)]
    for x, y, wait in current.sample_movement(start, end, plan, rng):
        t += wait * 1000
        out.append((t, x, y))
    return _finish(out)


GENERATORS: dict[str, Generator] = {
    "linear": linear,
    "becaptcha_fn": becaptcha_fn,
    "windmouse": windmouse,
    "ours_v0_bezier": ours_v0_bezier,
    "ours_v1_minjerk": ours_v1_minjerk,
    "ours_v2_siglog": ours_v2_siglog,
}

ORIGIN = {
    "linear": "naive (Playwright steps)",
    "becaptcha_fn": "literature: Acien et al. 2022, Method 1 (seen by the detector)",
    "windmouse": "grey literature: Land 2021",
    "ours_v0_bezier": "our attempt 0 (git 4949252, 2026-10-07)",
    "ours_v1_minjerk": "our attempt 1 (git 0d76eff, 2026-10-11)",
    "ours_v2_siglog": "our attempt 2 (behaviour 2026.11-lit1, 2026-11-23)",
}


def generate(name: str, start: Point, end: Point, rng: Optional[random.Random] = None) -> list[Sample]:
    return GENERATORS[name](start, end, rng or random.Random())
