"""Atomic tests for the typing, scrolling and timing primitives.

How close the generated values are to the literature is tested separately, in
test_literature_calibration.py; these check the mechanics.
"""
from __future__ import annotations

import random
import statistics

import pytest

from app.behaviour.primitives import keyboard, scroll, timing
from tests.behaviour.recorders import RecordingKeyboard, RecordingPage, RecordingSleeper


def _holds(events) -> list[float]:
    down_at: dict[str, float] = {}
    holds = []
    for e in events:
        if e.kind == "down":
            down_at[e.key] = e.at_ms
        else:
            holds.append(e.at_ms - down_at.pop(e.key))
    return holds


def _final_text(keys: list[str]) -> str:
    out: list[str] = []
    for key in keys:
        if key == "Backspace":
            out.pop()
        else:
            out.append(key)
    return "".join(out)


# --- typing ------------------------------------------------------------------

@pytest.mark.asyncio
async def test_typing_sends_one_key_per_character():
    """Per-key events, not Playwright's fill() - which sets the value outright
    and fires no keystroke events at all, so anything listening sees a paste."""
    kb, sleeper = RecordingKeyboard(), RecordingSleeper()
    sent = await keyboard.type_text(kb, "hello@tuta.com", sleeper=sleeper)

    assert kb.pressed == list("hello@tuta.com")
    assert sent == kb.pressed
    assert kb.typed == [], "must not fall back to bulk type()"
    # Every key that went down came up again.
    assert sorted(k for kind, k in kb.events if kind == "up") == sorted(kb.pressed)


@pytest.mark.asyncio
async def test_a_keyboard_without_down_and_up_still_gets_held_presses():
    class PressOnly:
        def __init__(self):
            self.holds = []

        async def press(self, key, *, delay=None):
            self.holds.append(delay)

    kb = PressOnly()
    await keyboard.type_text(kb, "abcdef", sleeper=RecordingSleeper())
    assert len(kb.holds) == 6 and all(h and h >= 25 for h in kb.holds)


def test_keys_are_held_down_for_a_human_length_of_time():
    """A key released the instant it goes down (press() with no delay) is held
    0-2 ms, which no keyboard produces. Holds vary around the persona's median."""
    events = keyboard.plan_keystrokes("the cat sat on a mat " * 20, hold_ms=116.0, rng=random.Random(3))
    holds = _holds(events)
    assert min(holds) >= 25, "a key was released instantly"
    assert 85 < statistics.median(holds) < 135
    assert statistics.stdev(holds) > 10, "holds are nearly constant"


def test_a_double_letter_is_released_before_it_is_pressed_again():
    events = keyboard.plan_keystrokes("a" * 50, rollover=0.9, rng=random.Random(1))
    held = set()
    for e in events:
        if e.kind == "down":
            assert e.key not in held
            held.add(e.key)
        else:
            held.discard(e.key)


def test_keystroke_gaps_are_uneven():
    """Evenly spaced keystrokes are one of the most obvious automation tells."""
    events = keyboard.plan_keystrokes("abcdefghij" * 6, rng=random.Random(2))
    downs = [e.at_ms for e in events if e.kind == "down"]
    gaps = [b - a for a, b in zip(downs, downs[1:])]
    assert statistics.stdev(gaps) > 15, "gaps are nearly constant"


def test_typing_speed_is_the_effective_words_per_minute():
    """wpm is final characters over time, pauses and corrections included,
    the way Dhakal et al. measure it."""
    text = "a perfectly ordinary sentence, typed out once more. " * 6

    def wpm(target: float) -> float:
        rates = []
        for seed in range(8):
            downs = [e.at_ms for e in keyboard.plan_keystrokes(
                text, words_per_minute=target, rng=random.Random(seed)) if e.kind == "down"]
            rates.append(len(text) / 5 / ((downs[-1] - downs[0]) / 60_000))
        return statistics.fmean(rates)

    assert wpm(48.0) == pytest.approx(48.0, rel=0.12)
    assert wpm(100.0) > wpm(48.0) * 1.6


def test_typing_slows_after_a_sentence_ends():
    text = "word. word word. word word. " * 30
    events = keyboard.plan_keystrokes(text, rng=random.Random(4))
    downs = [e for e in events if e.kind == "down"]
    after_stop, elsewhere = [], []
    for prev, cur in zip(downs, downs[1:]):
        (after_stop if prev.key == "." else elsewhere).append(cur.at_ms - prev.at_ms)
    assert statistics.median(after_stop) > 1.8 * statistics.median(elsewhere)


@pytest.mark.asyncio
async def test_a_typo_is_a_neighbouring_key_and_gets_corrected():
    """A plausible typo is an adjacent key, fixed with backspace - sometimes a
    key or two later, which deletes good characters too. A random letter is
    not a typo, and an uncorrected one changes the value."""
    kb, sleeper = RecordingKeyboard(), RecordingSleeper()
    sent = await keyboard.type_text(kb, "gmail.com", typo_chance=1.0, sleeper=sleeper)

    assert "Backspace" in sent
    assert _final_text(sent) == "gmail.com"

    # Each run of n backspaces removes n keys; the first of those is the wrong
    # one, and the first key retyped after the run is the one it stood in for.
    i = 0
    while i < len(sent):
        if sent[i] != "Backspace":
            i += 1
            continue
        n = 0
        while sent[i + n] == "Backspace":
            n += 1
        wrong, intended = sent[i - n], sent[i + n]
        assert wrong in keyboard._NEIGHBOURS[intended.lower()], f"{wrong!r} is not adjacent to {intended!r}"
        i += n


def test_typos_are_sometimes_noticed_late():
    runs = []
    for seed in range(30):
        keys = [e.key for e in keyboard.plan_keystrokes(
            "something longer to type", typo_rate=0.2, rng=random.Random(seed)) if e.kind == "down"]
        n = 0
        for key in keys + [""]:
            if key == "Backspace":
                n += 1
            elif n:
                runs.append(n)
                n = 0
    assert max(runs) >= 2, "every typo was caught on the very next key"
    assert runs.count(1) > len(runs) / 3, "most typos should still be caught quickly"


def test_uncorrected_errors_only_when_allowed():
    text = "this is free text for a comment " * 10
    kept = [e.key for e in keyboard.plan_keystrokes(
        text, typo_rate=0.3, uncorrected_rate=0.3, rng=random.Random(5)) if e.kind == "down"]
    assert _final_text(kept) != text
    fixed = [e.key for e in keyboard.plan_keystrokes(text, typo_rate=0.3, rng=random.Random(5)) if e.kind == "down"]
    assert _final_text(fixed) == text


@pytest.mark.asyncio
async def test_typing_makes_no_mistakes_by_default():
    """Fields with inline validation (an email) can latch an error state on a
    transient wrong value, so typos are opt-in."""
    sleeper = RecordingSleeper()
    for _ in range(20):
        kb = RecordingKeyboard()
        await keyboard.type_text(kb, "someone@example.com", sleeper=sleeper)
        assert "Backspace" not in kb.pressed


# --- scrolling ---------------------------------------------------------------

@pytest.mark.asyncio
async def test_scroll_dispatches_one_event_per_notch():
    """A single large scrollBy has no intermediate positions - anything sampling
    scroll position sees one teleport."""
    page, sleeper = RecordingPage(), RecordingSleeper()
    deltas = await scroll.wheel(page, 5, sleeper=sleeper)

    assert len(deltas) == 5
    assert len(page.evaluated) == 5
    assert all(d > 0 for d in deltas)


@pytest.mark.asyncio
async def test_scrolling_up_uses_negative_deltas():
    page, sleeper = RecordingPage(), RecordingSleeper()
    deltas = await scroll.wheel(page, -3, sleeper=sleeper)
    assert len(deltas) == 3 and all(d < 0 for d in deltas)


@pytest.mark.asyncio
async def test_notch_sizes_vary():
    """Wheels and trackpads do not report a constant delta."""
    page, sleeper = RecordingPage(), RecordingSleeper()
    deltas = await scroll.wheel(page, 30, sleeper=sleeper)
    assert len(set(deltas)) > 1


@pytest.mark.asyncio
async def test_notch_gaps_follow_the_persona_and_are_right_skewed():
    page, sleeper = RecordingPage(), RecordingSleeper()
    await scroll.wheel(page, 400, interval_ms=60.0, sleeper=sleeper)
    gaps = sleeper.waits
    assert statistics.median(gaps) == pytest.approx(0.060, rel=0.15)
    assert statistics.fmean(gaps) > statistics.median(gaps)


@pytest.mark.asyncio
async def test_a_long_scroll_pauses_to_read_and_can_correct_back():
    page, sleeper = RecordingPage(), RecordingSleeper()
    deltas = await scroll.scroll_and_settle(page, 6, sleeper=sleeper)

    # The reading pause is the longest single wait in the sequence.
    assert max(sleeper.waits) > 0.2
    # Any correction has to be in the opposite direction to the scroll.
    assert all(d < 0 for d in deltas[6:])


# --- timing ------------------------------------------------------------------

def test_delays_are_lognormal_not_uniform():
    """Uniform noise is itself a signal - real reaction times cluster just above
    a floor with a long thin tail, they are not evenly spread across a window."""
    samples = [timing.lognormal_delay(1.0) for _ in range(4000)]
    assert statistics.median(samples) == pytest.approx(1.0, rel=0.12)
    # Right-skewed: the mean sits above the median.
    assert statistics.fmean(samples) > statistics.median(samples)
    assert max(samples) > 2.0, "no long tail at all"


def test_delays_are_never_negative_and_respect_a_cap():
    samples = [timing.lognormal_delay(2.0, cap_s=3.0) for _ in range(2000)]
    assert min(samples) >= 0.0
    assert max(samples) <= 3.0


@pytest.mark.asyncio
async def test_pause_reports_how_long_it_waited():
    sleeper = RecordingSleeper()
    waited = await timing.pause(0.5, sleeper=sleeper)
    assert sleeper.waits == [waited]


def test_reading_time_follows_reading_speed():
    """238 words per minute (Brysbaert 2019): 238 words take a minute."""
    assert timing.reading_time_s("word " * 238) == pytest.approx(60.0, rel=0.01)
    assert timing.reading_time_s("word " * 238, words_per_minute=476) == pytest.approx(30.0, rel=0.01)


def test_dwell_is_mostly_short_with_a_long_tail():
    """Screen and glean: Weibull with k < 1 - the median well under the mean,
    and averaged over many posts, roughly the reading time."""
    text = "word " * 120
    rng = random.Random(7)
    samples = [timing.item_dwell_s(text, rng=rng) for _ in range(4000)]
    full = timing.reading_time_s(text)
    assert statistics.median(samples) < 0.8 * statistics.fmean(samples)
    assert statistics.fmean(samples) == pytest.approx(full, rel=0.15)
    assert min(samples) >= 0.25, "even a skipped post is glanced at"
