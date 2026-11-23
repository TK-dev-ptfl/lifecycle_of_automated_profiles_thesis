"""The variables: what makes one simulated person move differently from another.

Everything in the behaviour layer that varies between people lives here, as a
field on a profile. Algorithms read a profile and pass concrete numbers down to
the primitives, which stay dumb - that way the primitives remain individually
testable with explicit arguments, and "how human does this feel" is one object
you can swap, persist, or derive per identity. Where the typical value and the
spread between people come from is in reference.py.

Why per identity and not global: a fleet whose every member moves at exactly the
same speed, pauses for exactly as long and misses targets by exactly as much is a
fleet with one fingerprint. derive_for() turns an identity id into a stable,
distinct profile, so the same account behaves consistently across sessions while
differing from its siblings.
"""
from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass, replace

from app.behaviour import reference as ref


@dataclass(frozen=True)
class BehaviourProfile:
    """One person's motor and attention characteristics.

    Frozen so a profile can't drift mid-session: a bot that gets faster as a run
    goes on is a bot whose timing is a function of the run, not of the person.
    (The change within a session that people do show - reading less as it goes
    on - is modelled explicitly by the executor, read.session_drift.)

    Defaults are the literature's typical values; the ids in brackets are in
    reference.py and docs/behaviour/FEATURES.md.
    """

    # --- typing ----------------------------------------------------------------
    # Effective words per minute, five characters per word [keys.wpm].
    typing_wpm: float = float(ref.TYPING_WPM)
    # Per-character chance of a neighbouring-key typo that gets corrected
    # [keys.typo_rate]. 0 on the presets; derive_for gives every persona some.
    typo_chance: float = 0.0
    # Median keydown-to-keyup time; independent of speed [keys.hold].
    key_hold_ms: float = float(ref.KEY_HOLD_MS)
    # Chance a key goes down before the previous one is up [keys.rollover].
    rollover: float = float(ref.ROLLOVER_SHARE)

    # --- pointing --------------------------------------------------------------
    # Fitts throughput: how fast this hand points [mouse.throughput].
    pointing_throughput: float = float(ref.POINTING_THROUGHPUT)
    # Heading off the straight line at peak speed: how much paths bow
    # [mouse.heading_error].
    heading_error_deg: float = float(ref.HEADING_ERROR_DEG)
    # Chance the primary stroke flies past the target [mouse.overshoot_chance].
    overshoot_chance: float = float(ref.OVERSHOOT_CHANCE)
    # How far a click may land from an element's centre, as a fraction of its
    # size. 0 would mean pixel-perfect centre clicks every time, which is a
    # stronger signal than any amount of jitter.
    aim_scatter: float = 0.34
    # Median mouse-button hold [mouse.click_hold] - an assumption until measured.
    click_hold_ms: float = float(ref.CLICK_HOLD_MS)

    # --- attention -------------------------------------------------------------
    # Multiplier on every deliberate pause. 0.5 is brisk and familiar with the
    # page; 2.0 is distracted or reading carefully.
    hesitancy: float = 1.0
    # Idle gestures before committing to an action, as an inclusive range.
    wander_range: tuple[int, int] = (2, 4)
    # Seconds to keep waiting for something expected to appear.
    patience_s: float = 20.0
    # How much the hand moves while nothing is being done: the share of idle
    # moments that see some motion rather than a resting mouse. Nobody is at 0
    # (a cursor frozen for a whole session is nobody's) and nobody is at 1.
    restlessness: float = 0.5
    # Chance, per post, of following its text with the cursor while reading -
    # a habit some people have strongly and others not at all.
    reads_with_cursor: float = 0.3
    # Silent reading speed [read.wpm].
    reading_wpm: float = float(ref.READING_WPM)
    # Median time between wheel notches in one flick [scroll.notch_interval].
    notch_interval_ms: float = float(ref.NOTCH_INTERVAL_MS)

    # --- derived helpers -------------------------------------------------------
    def think_s(self) -> float:
        """Median pause before a deliberate action."""
        return 0.55 * self.hesitancy

    def read_s(self) -> float:
        """Median pause on seeing something new."""
        return 2.2 * self.hesitancy

    def settle_s(self) -> float:
        """Median pause between arriving on a target and pressing."""
        return 0.08 * self.hesitancy

    def pointing(self) -> dict:
        """The keyword arguments primitives.mouse.human_path takes from a person."""
        return {
            "throughput": self.pointing_throughput,
            "heading_error_deg": self.heading_error_deg,
            "overshoot_chance": self.overshoot_chance,
        }

    def with_(self, **changes) -> "BehaviourProfile":
        """A copy with some fields changed, for a one-off adjustment without
        mutating a shared profile."""
        return replace(self, **changes)


# Presets, as starting points rather than a taxonomy. A real fleet should use
# derive_for() so no two members are identical.
BRISK = BehaviourProfile(
    typing_wpm=72.0, hesitancy=0.55, wander_range=(1, 2), aim_scatter=0.28, typo_chance=0.0,
    rollover=0.45, pointing_throughput=5.0,
)
AVERAGE = BehaviourProfile()
CAREFUL = BehaviourProfile(
    typing_wpm=34.0, hesitancy=1.7, wander_range=(3, 6), aim_scatter=0.38, typo_chance=0.02,
    rollover=0.1, pointing_throughput=3.6,
)


def _clamp(value: float, low: float, high: float) -> float:
    return min(high, max(low, value))


def derive_for(identity_key: str, base: BehaviourProfile = AVERAGE) -> BehaviourProfile:
    """A stable, distinct profile for one identity.

    Seeded from a hash of the identity's key, so the same identity always gets
    the same profile - its behaviour is consistent across sessions, the way a
    person's is - while two identities get meaningfully different ones, spread
    the way people differ (between-person SDs in reference.py). Each trait has
    its own seed, so adding a trait never changes an existing identity's others.

    The spread is deliberately wide on the motor traits (people differ a lot in
    typing speed and precision) and narrower on patience, which is more about the
    situation than the person.
    """
    def draw(trait: str) -> random.Random:
        digest = hashlib.sha256(f"{identity_key}|{trait}".encode("utf-8")).digest()
        return random.Random(int.from_bytes(digest[:8], "big"))

    wpm = _clamp(draw("typing_wpm").gauss(base.typing_wpm, float(ref.TYPING_WPM_SD)), 20.0, 120.0)
    return base.with_(
        typing_wpm=wpm,
        typo_chance=_clamp(draw("typo").gauss(float(ref.TYPO_RATE), 0.015), 0.005, 0.08),
        key_hold_ms=_clamp(draw("key_hold").gauss(base.key_hold_ms, float(ref.KEY_HOLD_SD_MS)), 60.0, 180.0),
        # Faster typists roll over more (Dhakal et al.: 40-70% for the fastest).
        rollover=_clamp(
            draw("rollover").gauss(base.rollover + (wpm - float(ref.TYPING_WPM)) * 0.006,
                                   float(ref.ROLLOVER_SD) * 0.7),
            0.02, 0.75),
        pointing_throughput=_clamp(
            draw("throughput").gauss(base.pointing_throughput, float(ref.POINTING_THROUGHPUT_SD)), 3.2, 5.4),
        heading_error_deg=_clamp(base.heading_error_deg * draw("heading").lognormvariate(0.0, 0.3), 2.0, 9.0),
        overshoot_chance=_clamp(draw("overshoot").gauss(base.overshoot_chance, 0.15), 0.3, 1.0),
        aim_scatter=_clamp(draw("aim").gauss(base.aim_scatter, 0.07), 0.15, 0.45),
        click_hold_ms=_clamp(base.click_hold_ms * draw("click_hold").lognormvariate(0.0, 0.2),
                             *ref.CLICK_HOLD_RANGE_MS.value),
        hesitancy=_clamp(draw("hesitancy").gauss(base.hesitancy, 0.35), 0.4, 2.5),
        wander_range=_jitter_range(base.wander_range, draw("wander")),
        patience_s=max(8.0, draw("patience").gauss(base.patience_s, 4.0)),
        restlessness=_clamp(draw("restlessness").gauss(base.restlessness, 0.18), 0.2, 0.85),
        reads_with_cursor=_clamp(draw("reads_with_cursor").gauss(base.reads_with_cursor, 0.2), 0.0, 0.8),
        reading_wpm=_clamp(draw("reading").gauss(base.reading_wpm, float(ref.READING_WPM_SD)), 150.0, 350.0),
        notch_interval_ms=_clamp(base.notch_interval_ms * draw("notch").lognormvariate(0.0, 0.3), 20.0, 110.0),
    )


def _jitter_range(base: tuple[int, int], rng: random.Random) -> tuple[int, int]:
    low = max(0, base[0] + rng.choice((-1, 0, 0, 1)))
    high = max(low, base[1] + rng.choice((-1, 0, 1, 1)))
    return (low, high)
