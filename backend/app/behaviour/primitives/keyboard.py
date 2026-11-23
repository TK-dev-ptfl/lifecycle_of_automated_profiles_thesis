"""Typing primitives.

Playwright's `type(delay=N)` uses one fixed gap for every keystroke, which is
flat where real typing is not. Here typing is planned as a timeline of key-down
and key-up events first (plan_keystrokes, pure and testable), then played back.

What the timeline rests on (ids in app.behaviour.reference):
  - speed: the persona's words per minute (keys.wpm), right-skewed gaps
    (keys.gap_spread), slower after a space and much slower after a sentence
    (keys.word_pause, keys.sentence_pause);
  - holds: ~116 ms and independent of speed (keys.hold, keys.hold_spread);
  - rollover: a share of keys go down before the previous one is up
    (keys.rollover, keys.rollover_overlap) - zero rollover is itself a tell;
  - mistakes: a neighbouring key, often noticed a key or two later, then
    backspaced and retyped (keys.typo_rate, keys.notice_delay), so backspaces
    are ~6% of keystrokes; optionally a few left uncorrected (keys.uncorrected).
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Optional

from app.behaviour import reference as ref
from app.behaviour.primitives.timing import Sleeper, _real_sleep
from app.behaviour.protocols import KeyboardLike

# Keys adjacent on a QWERTY board. A plausible typo is a neighbouring key, not a
# random letter - "gmaik" happens, "gmaiq" does not.
_NEIGHBOURS = {
    "a": "qwsz", "b": "vghn", "c": "xdfv", "d": "serfcx", "e": "wsdr",
    "f": "drtgvc", "g": "ftyhbv", "h": "gyujnb", "i": "ujko", "j": "huikmn",
    "k": "jiolm", "l": "kop", "m": "njk", "n": "bhjm", "o": "iklp",
    "p": "ol", "q": "wa", "r": "edft", "s": "awedxz", "t": "rfgy",
    "u": "yhji", "v": "cfgb", "w": "qase", "x": "zsdc", "y": "tghu",
    "z": "asx",
}

_SENTENCE_END = ".!?"


@dataclass(frozen=True)
class KeyEvent:
    at_ms: float
    kind: str  # "down" | "up"
    key: str


def _wrong_key(char: str, rng: random.Random) -> str:
    wrong = rng.choice(_NEIGHBOURS[char.lower()])
    return wrong.upper() if char.isupper() else wrong


def _key_sequence(
    text: str, typo_rate: float, notice_delay: float, uncorrected_rate: float, rng: random.Random,
) -> list[tuple[str, bool]]:
    """The keys a person presses to produce `text`: (key, starts_a_correction).

    A typo is noticed after k more characters, k geometric with mean
    notice_delay; then k+1 backspaces and the k+1 characters again.
    """
    keys: list[tuple[str, bool]] = []
    p_notice = 1.0 / (1.0 + max(0.0, notice_delay))
    i = 0
    while i < len(text):
        char = text[i]
        typo = char.lower() in _NEIGHBOURS and rng.random() < typo_rate
        if typo and uncorrected_rate and rng.random() < uncorrected_rate / max(typo_rate, 1e-9):
            keys.append((_wrong_key(char, rng), False))
            i += 1
            continue
        if not typo:
            keys.append((char, False))
            i += 1
            continue
        later = 0
        while rng.random() > p_notice and i + 1 + later < len(text) and later < 4:
            later += 1
        run = text[i:i + 1 + later]
        keys.append((_wrong_key(char, rng), False))
        keys.extend((c, False) for c in run[1:])
        keys.append(("Backspace", True))
        keys.extend(("Backspace", False) for _ in range(len(run) - 1))
        keys.extend((c, False) for c in run)
        i += len(run)
    return keys


def _pause_after(key: str) -> float:
    if key == " ":
        return float(ref.WORD_PAUSE)
    if key in _SENTENCE_END:
        return float(ref.SENTENCE_PAUSE)
    return 1.0


def plan_keystrokes(
    text: str,
    *,
    words_per_minute: float = float(ref.TYPING_WPM),
    hold_ms: float = float(ref.KEY_HOLD_MS),
    rollover: float = float(ref.ROLLOVER_SHARE),
    typo_rate: float = 0.0,
    notice_delay: float = float(ref.NOTICE_DELAY_CHARS),
    uncorrected_rate: float = 0.0,
    rng: Optional[random.Random] = None,
) -> list[KeyEvent]:
    """Key-down/key-up events, in time order, that type `text`.

    typo_rate defaults to 0 because it is not always wanted: in a field with
    inline validation a transient wrong value can trip an error state.
    uncorrected_rate (errors left in) only makes sense for free text.
    """
    rng = rng or random.Random()
    keys = _key_sequence(text, typo_rate, notice_delay, uncorrected_rate, rng)
    multipliers = [1.0] + [_pause_after(k) for k, _ in keys[:-1]]
    # words_per_minute is the *effective* rate (final characters over time, as
    # Dhakal et al. measure it), so the per-key median is shrunk to pay for
    # the word pauses, the corrections and the lognormal's mean exceeding its
    # median. Noticing a typo is extra time on top, as it is for a person.
    spread = float(ref.KEY_GAP_SPREAD)
    budget_ms = len(text) * 60_000.0 / max(1.0, words_per_minute * 5.0)
    per_key_ms = budget_ms / max(1.0, sum(multipliers) * math.exp(spread ** 2 / 2))
    events: list[KeyEvent] = []
    down_at = 0.0
    previous: Optional[tuple[str, float, float]] = None  # key, press time, release time
    released: dict[str, float] = {}
    for (key, correction), multiplier in zip(keys, multipliers):
        gap = max(12.0, rng.lognormvariate(0.0, spread) * per_key_ms * multiplier)
        if correction:
            # Noticing the mistake takes longer than a keystroke.
            gap += min(1500.0, rng.lognormvariate(math.log(300.0), 0.4))
        hold = min(3.0 * hold_ms, max(25.0, rng.lognormvariate(0.0, float(ref.KEY_HOLD_SPREAD)) * hold_ms))

        if previous is not None:
            prev_key, prev_down, prev_up = previous
            down_at += gap
            if prev_key == key:
                # A double letter needs the finger to come up and go down again.
                down_at = max(down_at, prev_down + 70.0)
            rolls = prev_key != key and rng.random() < rollover
            if prev_key == key or (not rolls and prev_up > down_at - 2.0 and down_at - prev_down > 40.0):
                # Released before the next press: the same key cannot go down
                # again while held, and a non-rolling typist lets go first.
                prev_up = min(prev_up, down_at - 2.0)
            elif rolls:
                # Rollover: this key goes down while the previous is still
                # held, typically by ~30 ms and never by more than ~100.
                overlap = min(100.0, rng.lognormvariate(math.log(float(ref.ROLLOVER_OVERLAP_MS)), 0.5))
                if prev_up > down_at:
                    prev_up = min(prev_up, down_at + 100.0)
                elif down_at - prev_up < 150.0:
                    down_at = max(prev_down + 25.0, prev_up - overlap)
            events.append(KeyEvent(prev_up, "up", prev_key))
            released[prev_key] = prev_up
        # A key two back can still be held after a rollover; it has to come up
        # before the same key can go down again.
        down_at = max(down_at, released.get(key, -1e9) + 2.0)
        events.append(KeyEvent(down_at, "down", key))
        previous = (key, down_at, down_at + hold)
    if previous is not None:
        events.append(KeyEvent(previous[2], "up", previous[0]))
    events.sort(key=lambda e: (e.at_ms, e.kind == "down"))
    return events


async def play(keyboard: KeyboardLike, events: list[KeyEvent], sleeper: Sleeper = _real_sleep) -> None:
    """Plays a timeline. Keyboards without down/up get press() with the hold
    as its delay instead, which loses rollover but keeps the rhythm."""
    if hasattr(keyboard, "down") and hasattr(keyboard, "up"):
        now = 0.0
        for event in events:
            await sleeper(max(0.0, event.at_ms - now) / 1000.0)
            now = event.at_ms
            await (keyboard.down if event.kind == "down" else keyboard.up)(event.key)
        return
    downs = [e for e in events if e.kind == "down"]
    ups = {id(d): next(u for u in events if u.kind == "up" and u.key == d.key and u.at_ms >= d.at_ms) for d in downs}
    now = 0.0
    for d in downs:
        await sleeper(max(0.0, d.at_ms - now) / 1000.0)
        hold = ups[id(d)].at_ms - d.at_ms
        await keyboard.press(d.key, delay=hold)
        now = d.at_ms + hold


async def type_text(
    keyboard: KeyboardLike,
    text: str,
    *,
    words_per_minute: float = float(ref.TYPING_WPM),
    typo_chance: float = 0.0,
    hold_ms: float = float(ref.KEY_HOLD_MS),
    rollover: float = float(ref.ROLLOVER_SHARE),
    uncorrected_rate: float = 0.0,
    sleeper: Sleeper = _real_sleep,
) -> list[str]:
    """Types `text` and returns the keys pressed, in order - including any typo
    and its correction, which is what makes the behaviour assertable."""
    events = plan_keystrokes(
        text, words_per_minute=words_per_minute, hold_ms=hold_ms, rollover=rollover,
        typo_rate=typo_chance, uncorrected_rate=uncorrected_rate,
    )
    await play(keyboard, events, sleeper)
    return [e.key for e in events if e.kind == "down"]
