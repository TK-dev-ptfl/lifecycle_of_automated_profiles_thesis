"""Goals: what to achieve, declared separately from how a hand achieves it.

A goal names an intention and a target. It carries no coordinates, no selectors
syntax, no timing, and no idea which environment it will run in - all of that is
supplied at execution time by the Environment and the BehaviourProfile.

That separation is the point. Pointing this at a new site means writing a list of
goals and picking a profile; it does not mean touching a single line of motor
behaviour. The same list runs unchanged against the simulator and a real page.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Union

from app.behaviour.environment import Target


@dataclass(frozen=True)
class Wander:
    """Drift around aimlessly for a moment.

    Not decoration: arriving somewhere and moving in one straight line to the
    single control you intend to use is a strong signal. count=None means "take
    it from the profile", which is the usual case.
    """

    count: Optional[int] = None
    reason: str = "looking around"


@dataclass(frozen=True)
class Dwell:
    """Pause as if reading or deciding. Scaled by the profile's hesitancy."""

    seconds: Optional[float] = None
    reason: str = "reading"


@dataclass(frozen=True)
class ScrollTo:
    """Bring a target into view, the way a wheel does - in notches, with an
    overshoot and a correction, not one jump."""

    target: Target


@dataclass(frozen=True)
class ClickOn:
    """Travel to a target and click it."""

    target: Target


@dataclass(frozen=True)
class TypeInto:
    """Click into a field and type a value, then verify the field took it.

    `verify` exists because per-key typing can be swallowed by a field that
    re-renders mid-stream, and discovering that at submit time is far worse than
    discovering it here.
    """

    target: Target
    text: str
    verify: bool = True
    # Free text (a comment, a post): a person leaves the odd typo in
    # (keys.uncorrected). Never for credentials or anything validated, and it
    # turns off `verify`, since the field will not hold exactly `text`.
    free_text: bool = False


@dataclass(frozen=True)
class WaitFor:
    """Wait for a target to become actionable, up to the profile's patience."""

    target: Target
    timeout_s: Optional[float] = None


@dataclass(frozen=True)
class FeedSchema:
    """Where the items are and what to read out of each one.

    This is the entire site-specific surface of feed reading. `item` finds the
    repeated element; `fields` maps the names the algorithm (and the caller) use
    to queries resolved inside each item. Pointing the same algorithm at a
    different site means writing a different schema and changing nothing else.
    """

    item: Target
    fields: dict[str, str]


@dataclass(frozen=True)
class ReadFeed:
    """Work down a feed, reading posts the way a person does.

    Not "scrape N items": the reading is the behaviour. Each post is looked at
    for a time proportional to how much it actually says, the cursor drifts while
    that happens, and scrolling continues only while new items keep appearing.

    `want` is an upper bound, not a promise - a short feed ends early, which is
    why the collected items are returned rather than assumed.
    """

    schema: FeedSchema
    want: int = 10
    # Guard against a feed that keeps returning the same items (an infinite
    # scroll that has stopped loading): give up after this many fruitless scrolls.
    max_barren_scrolls: int = 3


Goal = Union[Wander, Dwell, ScrollTo, ClickOn, TypeInto, WaitFor, ReadFeed]
