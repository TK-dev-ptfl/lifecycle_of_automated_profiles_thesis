"""Cursor primitives: paths, moves, drags, clicks.

The shared idea is that a real cursor is driven by a hand, so it never travels in
a straight line at constant speed, never lands exactly on a target's centre, and
never starts or stops instantly. Each function here produces one such motion and
nothing else; combining them into something purposeful is the algorithms' job.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Optional

from app.behaviour import reference as ref

from app.behaviour.primitives.timing import Sleeper, _real_sleep, pause
from app.behaviour.protocols import MouseLike

Point = tuple[float, float]


def bezier_path(start: Point, end: Point, steps: int, curviness: float = 0.22) -> list[Point]:
    """A cubic Bézier from start to end, sampled at `steps` points.

    Two control points are offset perpendicular to the straight line, which is
    what gives the path its bow. The offsets are random per call and can fall on
    either side, so repeated trips between the same two points never retrace the
    same arc - a fixed curve would be as recognisable as a straight line.

    Returned points are in order and the last one is exactly `end`; the caller is
    expected to add its own overshoot or landing error if it wants any.
    """
    steps = max(2, steps)
    (x0, y0), (x1, y1) = start, end
    dx, dy = x1 - x0, y1 - y0
    distance = (dx * dx + dy * dy) ** 0.5
    if distance == 0:
        return [end] * steps

    # Unit normal to the direction of travel.
    nx, ny = -dy / distance, dx / distance
    bow = distance * curviness

    def control(at: float) -> Point:
        offset = random.uniform(-bow, bow)
        return (x0 + dx * at + nx * offset, y0 + dy * at + ny * offset)

    c1, c2 = control(0.33), control(0.66)

    path: list[Point] = []
    for i in range(steps):
        t = (i + 1) / steps
        u = 1 - t
        # Standard cubic Bézier basis.
        bx = u**3 * x0 + 3 * u**2 * t * c1[0] + 3 * u * t**2 * c2[0] + t**3 * x1
        by = u**3 * y0 + 3 * u**2 * t * c1[1] + 3 * u * t**2 * c2[1] + t**3 * y1
        path.append((bx, by))
    path[-1] = end
    return path


TimedPoint = tuple[float, float, float]


@dataclass(frozen=True)
class Stroke:
    """One submovement in the sigma-lognormal model (Plamondon): a speed profile
    that is lognormal in time, and a heading that sweeps evenly from
    theta + sweep to theta - sweep over the stroke, so the stroke bows to one
    side and still ends `length` px away along theta.

    begin/end are where the stroke effectively starts and stops (+-3 sigma).
    """

    t0: float
    mu: float
    sigma: float
    amplitude: float  # chord length the stroke covers, px
    theta: float      # chord direction, radians
    sweep: float      # half the heading change across the stroke, radians
    begin: float
    end: float

    def progress(self, t: float) -> float:
        """Share of the stroke's distance covered by time t (lognormal CDF)."""
        if t <= self.t0:
            return 0.0
        z = (math.log(t - self.t0) - self.mu) / self.sigma
        return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))

    def offset(self, s: float) -> Point:
        """Displacement after covering share s of the stroke."""
        if abs(self.sweep) < 1e-6:
            d = self.amplitude * s
            return (d * math.cos(self.theta), d * math.sin(self.theta))
        # Path length chosen so the chord is exactly `amplitude` despite the bow.
        length = self.amplitude * self.sweep / math.sin(self.sweep)
        a = self.theta + self.sweep
        b = a - 2.0 * self.sweep * s
        k = length / (2.0 * self.sweep)
        return (k * (math.sin(a) - math.sin(b)), k * (math.cos(b) - math.cos(a)))

    def peak_time(self) -> float:
        return self.t0 + math.exp(self.mu - self.sigma ** 2)


def _stroke(begin: float, span: float, sigma: float, amplitude: float, theta: float, sweep: float) -> Stroke:
    """A stroke that runs from `begin` for `span` seconds (+-3 sigma)."""
    scale = span / (math.exp(3 * sigma) - math.exp(-3 * sigma))
    mu = math.log(scale)
    t0 = begin - math.exp(mu - 3 * sigma)
    return Stroke(t0, mu, sigma, amplitude, theta, sweep, begin, begin + span)


def plan_movement(
    start: Point,
    end: Point,
    *,
    target_size: float = 40.0,
    throughput: float = float(ref.POINTING_THROUGHPUT),
    heading_error_deg: float = float(ref.HEADING_ERROR_DEG),
    overshoot_chance: float = float(ref.OVERSHOOT_CHANCE),
    rng: random.Random | None = None,
) -> list[Stroke]:
    """The submovements of one aimed movement from start to end.

    What each part rests on (ids in app.behaviour.reference):
      - total time follows Fitts's law at the persona's throughput
        (mouse.throughput, mouse.intercept, mouse.time_spread);
      - a primary stroke carries most of the distance and either overshoots by
        ~2.7 mm (mouse.overshoot) or falls a few percent short
        (mouse.undershoot); corrective strokes then close the gap, ~2.2
        submovements in all (mouse.submovements);
      - each stroke is lognormal in time (mouse.stroke_sigma), which puts the
        speed peak early: ~29% of the movement time (mouse.peak_velocity_at);
      - the heading at the speed peak is off the straight line by the persona's
        heading error (mouse.heading_error), which is what bows the path.

    The strokes' net displacement is exactly end - start.
    """
    rng = rng or random
    distance = _distance(start, end)
    theta = math.atan2(end[1] - start[1], end[0] - start[0])

    bits = math.log2(distance / max(8.0, target_size) + 1.0)
    total = (float(ref.POINTING_INTERCEPT) + bits / max(1.0, throughput)) \
        * rng.lognormvariate(0.0, float(ref.MOVEMENT_TIME_SPREAD))
    total = max(0.08, total)

    lo, hi = ref.STROKE_SIGMA.value
    sigma = rng.uniform(lo, hi)

    # Corrections: none for a nudge, otherwise drawn so the mean count of all
    # submovements is ~2.2. An overshoot always needs at least one.
    overshoots = distance >= 40 and rng.random() < overshoot_chance
    if distance < 40:
        corrections = 1 if rng.random() < 0.3 else 0
    else:
        corrections = rng.choices((0, 1, 2, 3), weights=(0.32, 0.45, 0.17, 0.06))[0]
    if overshoots:
        corrections = max(1, corrections)

    # The bow: heading at the speed peak is `error` off the chord. The peak
    # comes after share Phi(-sigma) of the distance, where a symmetric sweep
    # has turned through sweep*(1 - 2*Phi(-sigma)) of its half-angle.
    # 0.6 calibrates for the tremor and speed ripple sample_movement adds on
    # top, so the heading error *measured* at the peak matches the persona's.
    error = 0.6 * math.radians(heading_error_deg) * rng.lognormvariate(0.0, 0.35)
    at_peak = abs(1.0 - 2.0 * 0.5 * (1.0 + math.erf(-sigma / math.sqrt(2.0))))
    sweep = min(math.radians(40), error / max(0.05, at_peak)) * rng.choice((-1.0, 1.0))

    if corrections == 0:
        return [_stroke(0.0, total, sigma, distance, theta, sweep)]

    if overshoots:
        # x1.5: the next stroke starts before this one stops, which eats into
        # the overshoot; this makes the overshoot *measured* on the path match.
        mean_px = 1.5 * float(ref.OVERSHOOT_MM) * ref.PX_PER_MM
        # Lognormal with sigma 0.6 has mean = median * 1.197.
        past = min(distance * 0.25, rng.lognormvariate(math.log(mean_px / 1.197), 0.6))
        reach = distance + past
    else:
        short = min(0.3, rng.lognormvariate(math.log(float(ref.PRIMARY_UNDERSHOOT)), 0.6))
        reach = distance * (1.0 - short)
    # A small angular miss, which the corrections also take care of.
    aim = theta + math.radians(rng.gauss(0.0, 1.5))

    # Each correction starts before the previous stroke has stopped (they
    # overlap, as submovements do) and is shorter than it.
    primary = total / (0.82 + 0.25 * (corrections - 1) + 0.3)
    strokes = [_stroke(0.0, primary, sigma, reach, aim, sweep)]
    at = (reach * math.cos(aim), reach * math.sin(aim))
    begin, span = 0.0, primary
    for j in range(corrections):
        begin += 0.82 * span
        span = 0.3 * primary
        rx, ry = (end[0] - start[0]) - at[0], (end[1] - start[1]) - at[1]
        residual = math.hypot(rx, ry)
        cover = 1.0 if j == corrections - 1 else rng.uniform(0.6, 1.2)
        amp = residual * cover
        direction = math.atan2(ry, rx)
        strokes.append(_stroke(begin, span, rng.uniform(lo, hi), amp, direction, sweep * 0.3))
        at = (at[0] + amp * math.cos(direction), at[1] + amp * math.sin(direction))
    return strokes


def sample_movement(
    start: Point, end: Point, strokes: list[Stroke], rng: random.Random | None = None,
) -> list[TimedPoint]:
    """Samples strokes the way pointer events arrive: about once a frame
    (mouse.sample_interval), as (x, y, seconds-to-wait-before-this-sample).

    Two things ride on top of the strokes. Speed is modulated at ~3.9 Hz,
    which gives the ~7.85 acceleration/deceleration impulses per second humans
    show (mouse.impulses); and a small, smoothed sideways tremor that fades out
    near the end keeps the heading from turning in one perfectly smooth sweep.
    The last point is exactly `end`.
    """
    rng = rng or random
    finish = max(s.end for s in strokes)
    lo, hi = ref.SAMPLE_INTERVAL_MS.value
    omega = 2 * math.pi * float(ref.VELOCITY_IMPULSES) / 2.0
    # Time warp t -> t + eps*sin(omega t + phase); eps*omega < 1 keeps it monotonic.
    eps = 0.3 / omega
    phase = rng.uniform(0, 2 * math.pi)
    distance = max(1.0, _distance(start, end))
    tremor_px = min(1.2, 0.25 + distance / 1200.0)
    theta = math.atan2(end[1] - start[1], end[0] - start[0])
    nx, ny = -math.sin(theta), math.cos(theta)

    out: list[TimedPoint] = []
    t = 0.0
    wobble = 0.0
    while True:
        dt = rng.uniform(lo, hi) / 1000.0
        t += dt
        if t >= finish:
            out.append((end[0], end[1], dt))
            return out
        warped = min(finish, max(0.0, t + eps * math.sin(omega * t + phase)))
        x, y = start
        for s in strokes:
            ox, oy = s.offset(s.progress(warped))
            x, y = x + ox, y + oy
        wobble = 0.65 * wobble + rng.gauss(0.0, tremor_px)
        fade = max(0.0, 1.0 - t / finish)
        out.append((x + nx * wobble * fade, y + ny * wobble * fade, dt))


def human_path(
    start: Point,
    end: Point,
    *,
    target_size: float = 40.0,
    throughput: float = float(ref.POINTING_THROUGHPUT),
    heading_error_deg: float = float(ref.HEADING_ERROR_DEG),
    overshoot_chance: float = float(ref.OVERSHOOT_CHANCE),
) -> list[TimedPoint]:
    """A pointing movement as (x, y, seconds-to-wait-before-this-sample).

    plan_movement decides the submovements, sample_movement turns them into
    pointer events. The persona's traits come in as the keyword arguments
    (BehaviourProfile.pointing() gives them). The last point is exactly `end`.
    """
    if _distance(start, end) < 1.0:
        return [(end[0], end[1], random.uniform(0.008, 0.016))]
    strokes = plan_movement(
        start, end, target_size=target_size, throughput=throughput,
        heading_error_deg=heading_error_deg, overshoot_chance=overshoot_chance,
    )
    return sample_movement(start, end, strokes)


def steps_for_distance(distance: float) -> int:
    """How many intermediate points a move of this length should be made of.

    Longer travel gets more samples, but sub-linearly - a cursor crossing the
    screen is not sampled a thousand times. Bounded at both ends so a tiny
    adjustment still takes more than one jump (instant teleports are the tell)
    and a long sweep does not turn into hundreds of round trips to the browser.
    """
    return int(max(8, min(60, distance ** 0.55)))


async def move_to(
    mouse: MouseLike,
    start: Point,
    end: Point,
    *,
    sleeper: Sleeper = _real_sleep,
) -> list[Point]:
    """Moves the cursor along a curved path and returns the path it took.

    Playwright's own `steps=` interpolates linearly, so it is used one segment at
    a time here rather than for the whole trip - the curve has to come from us.
    """
    path: list[Point] = []
    for x, y, wait in human_path(start, end):
        # Without a gap per sample the whole path is delivered in one tick and
        # the motion is instantaneous in wall time even though its shape is right.
        await sleeper(wait)
        await mouse.move(x, y)
        path.append((x, y))
    return path


async def drag(
    mouse: MouseLike,
    start: Point,
    end: Point,
    *,
    sleeper: Sleeper = _real_sleep,
) -> list[Point]:
    """Press at start, move along a curve, release at end.

    A drag is not a move with the button held: the press and release each need
    their own settling pause, or the whole gesture takes exactly as long as the
    travel and reads as synthetic.
    """
    await mouse.move(start[0], start[1])
    await pause(0.09, spread=0.4, cap_s=0.6, sleeper=sleeper)
    await mouse.down()
    path = await move_to(mouse, start, end, sleeper=sleeper)
    await pause(0.07, spread=0.4, cap_s=0.5, sleeper=sleeper)
    await mouse.up()
    return path


async def click_at(
    mouse: MouseLike,
    point: Point,
    *,
    sleeper: Sleeper = _real_sleep,
) -> None:
    """Press and release in place, with a hold in between.

    The hold is the point of this existing separately from Playwright's click():
    a real button press lasts tens of milliseconds, and a zero-length one is
    visible to anything watching pointer events.
    """
    await mouse.move(point[0], point[1])
    await pause(0.08, spread=0.4, cap_s=0.5, sleeper=sleeper)
    await mouse.down()
    await pause(0.065, spread=0.35, cap_s=0.4, sleeper=sleeper)
    await mouse.up()


def landing_point(box: dict, *, bias: float = 0.34) -> Point:
    """A point inside an element's bounding box to aim at.

    Deliberately not the centre. Clicking the exact centre pixel of every target
    is a strong signal; a hand lands somewhere in the middle region, scattered.
    `bias` is the fraction of the box's size the landing point may wander from
    the centre - 0.34 keeps it comfortably inside while never being predictable.

    Takes Playwright's bounding_box() dict shape: x, y, width, height.
    """
    cx = box["x"] + box["width"] / 2
    cy = box["y"] + box["height"] / 2
    return (
        cx + random.uniform(-1, 1) * box["width"] * bias,
        cy + random.uniform(-1, 1) * box["height"] * bias,
    )


def overshoot_point(target: Point, from_point: Point, amount: float = 0.1) -> Optional[Point]:
    """Where the cursor flies slightly past the target before settling back, or
    None when the trip is too short to overshoot plausibly.

    Fast pointing motions routinely overshoot and correct - it is a consequence
    of moving ballistically rather than tracking. A cursor that stops dead on
    target every single time is doing something a hand cannot.
    """
    distance = _distance(from_point, target)
    if distance < 120:
        return None
    dx = (target[0] - from_point[0]) / distance
    dy = (target[1] - from_point[1]) / distance
    past = distance * random.uniform(amount * 0.5, amount)
    return (target[0] + dx * past, target[1] + dy * past)


def _distance(a: Point, b: Point) -> float:
    return ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5


async def drift(
    mouse: MouseLike,
    around: Point,
    *,
    radius: float = 26.0,
    moves: int = 3,
    sleeper: Sleeper = _real_sleep,
) -> list[Point]:
    """Small aimless motion near a point, as a hand resting on a mouse produces.

    A cursor that is perfectly still between actions is a cursor nobody is
    holding. This is the idle tremor that fills those gaps: a few short hops
    within `radius`, far too small to be mistaken for travel toward anything.

    Returned so a caller can log or assert on it; the points are absolute, not
    relative to `around`.
    """
    path: list[Point] = []
    at = around
    for _ in range(max(0, moves)):
        point = (
            around[0] + random.uniform(-radius, radius),
            around[1] + random.uniform(-radius, radius),
        )
        # Each hop is a small movement of its own, not a jump: even a nudge of
        # the hand passes through the pixels in between.
        for x, y, wait in human_path(at, point, target_size=radius):
            await sleeper(wait)
            await mouse.move(x, y)
            path.append((x, y))
        at = point
        await sleeper(random.uniform(0.05, 0.22))
    return path


async def trace_line(
    mouse: MouseLike,
    start: Point,
    end: Point,
    *,
    sleeper: Sleeper = _real_sleep,
) -> list[Point]:
    """Follows a line of text with the cursor, the way some people do while
    reading.

    Distinct from move_to: this is slow, nearly straight (you are tracking, not
    pointing), and the pacing is the point - a pointing motion that took this
    long would look broken, and a tracking motion that took as long as a point
    would not look like reading.
    """
    path = bezier_path(start, end, steps_for_distance(_distance(start, end)), curviness=0.04)
    for point in path:
        await mouse.move(point[0], point[1])
        await sleeper(random.uniform(0.02, 0.06))
    return path
