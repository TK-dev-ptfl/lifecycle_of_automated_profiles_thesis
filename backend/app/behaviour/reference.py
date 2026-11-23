"""Every number the behaviour layer takes from the literature, in one place.

Each value is a `Ref`: what it is, its units, where it comes from, and how firm
that is. The rest of the layer reads these instead of hard-coding constants, so

  - the link from a line of code to a paper is mechanical: grep the Ref id;
  - docs/behaviour/FEATURES.md lists every id (a test enforces it), with the
    full citation and how the feature is tested;
  - a value we do not have yet is visible as such: basis=ASSUMPTION, with
    `measure` naming how the thesis will measure it (Social Lab, feed lab or a
    public dataset). Replacing an assumption with a measurement means changing
    one Ref and its basis, nothing else.

Bases:
  LITERATURE  a number reported by the cited source, used as is or converted.
  DIRECTION   the source establishes the shape or direction (e.g. "dwell is
              Weibull with k < 1", "humans drift within a session"), the
              magnitude here is ours.
  ASSUMPTION  no usable source; a placeholder until our own measurement.

Source keys match the literature review (docs/behaviour/literature-review.md),
where each carries its verification tag. Verify a citation there before quoting
it in the thesis.

Bump BEHAVIOUR_VERSION whenever a value or a model here changes, so every
experiment wave records exactly which behaviour it ran (a wave must not change
behaviour mid-run).
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Union

BEHAVIOUR_VERSION = "2026.11-lit1"


class Basis(str, Enum):
    LITERATURE = "literature"
    DIRECTION = "direction"
    ASSUMPTION = "assumption"


Value = Union[float, tuple[float, ...]]


@dataclass(frozen=True)
class Ref:
    id: str
    value: Value
    unit: str
    basis: Basis
    source: str
    note: str = ""
    # For ASSUMPTION and DIRECTION: how we will measure the real value.
    measure: str = ""

    def __float__(self) -> float:
        if isinstance(self.value, tuple):
            raise TypeError(f"{self.id} is a range, not a single value")
        return float(self.value)


L, D, A = Basis.LITERATURE, Basis.DIRECTION, Basis.ASSUMPTION

# CSS pixels per millimetre at the 96 dpi reference pixel.
PX_PER_MM = 96 / 25.4

# --- L1 pointing -------------------------------------------------------------

POINTING_THROUGHPUT = Ref(
    "mouse.throughput", 4.3, "bits/s", L, "ISO 9241-9 mouse studies (arXiv 0804.3103)",
    "Typical ISO throughput, rarely above 5. Movement time = intercept + ID / throughput "
    "(Fitts, Shannon form ID = log2(D/W + 1)).")
POINTING_THROUGHPUT_SD = Ref(
    "mouse.throughput_sd", 0.6, "bits/s", A, "-",
    "Spread between people; keeps personas inside the reported 3.5-5 band.",
    "Social Lab pointing trajectories: fit per participant.")
POINTING_INTERCEPT = Ref(
    "mouse.intercept", 0.06, "s", A, "-",
    "Fitts intercept; small, so short adjustments still take a few frames.",
    "Social Lab: regress movement time on ID.")
PEAK_VELOCITY_AT = Ref(
    "mouse.peak_velocity_at", 0.29, "fraction of movement time", L, "Phillips & Triggs 2000",
    "71% of movement time is deceleration. A symmetric minimum-jerk curve (peak at 0.5, "
    "Flash & Hogan 1985) is too clean.")
SUBMOVEMENTS = Ref(
    "mouse.submovements", 2.2, "per aimed movement", L, "Phillips & Triggs 2000; Meyer et al. 1988",
    "One primary stroke plus corrective ones (stochastic optimised submovements).")
OVERSHOOT_MM = Ref(
    "mouse.overshoot", 2.67, "mm", L, "Phillips & Triggs 2000",
    "Mean overshoot of the primary stroke past the target, ~10 CSS px.")
HEADING_ERROR_DEG = Ref(
    "mouse.heading_error", 4.3, "degrees", L, "Phillips & Triggs 2000",
    "Angle between the cursor's heading at peak velocity and the straight line to the "
    "target. Sets how much a path bows.")
VELOCITY_IMPULSES = Ref(
    "mouse.impulses", 7.85, "accel/decel impulses per s", L, "Phillips & Triggs 2000",
    "Speed is modulated, not smooth: ~3.9 speed-up/slow-down cycles per second.")
STROKE_SIGMA = Ref(
    "mouse.stroke_sigma", (0.14, 0.24), "log-time", D, "Plamondon sigma-lognormal; BeCAPTCHA-Mouse 2022",
    "Each stroke has a lognormal speed profile (the model detectors fit). Range chosen so "
    "the whole movement peaks at mouse.peak_velocity_at.",
    "Fit sigma-lognormal to Social Lab trajectories.")
OVERSHOOT_CHANCE = Ref(
    "mouse.overshoot_chance", 0.75, "share of aimed movements (median persona)", A, "-",
    "How often the primary stroke flies past rather than falls short.",
    "Social Lab trajectories: share of primary strokes ending past the target.")
PRIMARY_UNDERSHOOT = Ref(
    "mouse.undershoot", 0.04, "fraction of distance (median)", D, "Meyer et al. 1988",
    "A primary stroke that falls short does so by a few percent; corrections close the gap.",
    "Social Lab trajectories.")
MOVEMENT_TIME_SPREAD = Ref(
    "mouse.time_spread", 0.15, "lognormal sigma", A, "-",
    "Trial-to-trial variation of one person's movement time for the same ID.",
    "Social Lab: residuals of the per-person Fitts fit.")
REACTION_MS = Ref(
    "mouse.reaction", 240.0, "ms", L, "Phillips & Triggs 2000",
    "Time from something appearing to the hand starting to move toward it.")
CLICK_HOLD_MS = Ref(
    "mouse.click_hold", 95.0, "ms (median)", A, "gap: only vendor claims ('tens of ms')",
    "Persona median; right-skewed within a person, by analogy with key holds.",
    "Social Lab mousedown/mouseup; cross-check SapiMouse and Balabit raw logs.")
CLICK_HOLD_RANGE_MS = Ref(
    "mouse.click_hold_range", (60.0, 150.0), "ms", A, "gap",
    "Range persona medians are drawn from.",
    "As mouse.click_hold.")
SAMPLE_INTERVAL_MS = Ref(
    "mouse.sample_interval", (13.0, 18.0), "ms", A, "-",
    "Pointer events arrive about once per display frame (60 Hz).",
    "Feed lab: mousemove timestamps of human runs.")

# --- L1 typing ---------------------------------------------------------------

TYPING_WPM = Ref(
    "keys.wpm", 51.56, "words/min", L, "Dhakal et al. CHI 2018",
    "136M keystrokes, 168k typists, transcription. Between-person SD ~20.")
TYPING_WPM_SD = Ref("keys.wpm_sd", 20.0, "words/min", L, "Dhakal et al. CHI 2018")
KEY_HOLD_MS = Ref(
    "keys.hold", 116.0, "ms", L, "Dhakal et al. CHI 2018",
    "Keypress duration; barely changes with skill, so it is not scaled by typing speed. "
    "The CMU password benchmark gives 86 ms; Dhakal is free text, which is what we type.")
KEY_HOLD_SD_MS = Ref("keys.hold_sd", 23.0, "ms", L, "Dhakal et al. CHI 2018", "Between people.")
KEY_HOLD_SPREAD = Ref(
    "keys.hold_spread", 0.34, "lognormal sigma", L, "Killourhy & Maxion 2009 (CMU benchmark)",
    "Within one person: 5th-95th percentile about 0.57x-1.7x the median.")
KEY_GAP_SPREAD = Ref(
    "keys.gap_spread", 0.42, "lognormal sigma", A, "-",
    "Within-person spread of inter-key intervals (right-skewed).",
    "Aalto 136M keystrokes: fit per participant.")
ROLLOVER_SHARE = Ref(
    "keys.rollover", 0.25, "share of keystrokes", L, "Dhakal et al. CHI 2018",
    "Next key goes down before the previous is released. SD 0.17 between people.")
ROLLOVER_SD = Ref("keys.rollover_sd", 0.17, "share", L, "Dhakal et al. CHI 2018")
ROLLOVER_OVERLAP_MS = Ref(
    "keys.rollover_overlap", 30.0, "ms", L, "Dhakal et al. CHI 2018", "Typical overlap; up to ~100.")
TYPO_RATE = Ref(
    "keys.typo_rate", 0.043, "per character", D, "Dhakal et al. CHI 2018",
    "Derived so backspaces are ~6% of keystrokes (Dhakal: corrections 5.9-6.5%) and "
    "keystrokes per character ~1.15 (Dhakal KSPC 1.173), given keys.notice_delay.",
    "Social Lab comment box: backspace share and KSPC.")
NOTICE_DELAY_CHARS = Ref(
    "keys.notice_delay", 0.8, "mean characters typed after a typo before noticing", A, "-",
    "Typos are often noticed a key or two later, so the fix deletes good characters too.",
    "Social Lab comment box: run length of backspace bursts.")
UNCORRECTED_RATE = Ref(
    "keys.uncorrected", 0.0117, "per character", L, "Dhakal et al. CHI 2018",
    "Errors left in the final text. Only applied where the caller allows it (free text).")
WORD_PAUSE = Ref(
    "keys.word_pause", 1.35, "x inter-key interval after a space", D, "Salthouse 1986 (unverified)",
    "Typing slows at word boundaries.",
    "Social Lab comment box (composition, not transcription).")
SENTENCE_PAUSE = Ref(
    "keys.sentence_pause", 2.5, "x inter-key interval after . ! ?", A, "gap: composition pauses",
    "Composing pauses at sentence ends to plan the next one.",
    "Social Lab comment box.")

# --- L1 scrolling --------------------------------------------------------------

NOTCH_PX = Ref(
    "scroll.notch_px", 100.0, "CSS px per wheel notch", A, "platform convention (unverified)",
    "Chrome on Windows reports deltaY 100 per notch at 100% zoom.",
    "Feed lab: wheel deltaY in human runs.")
NOTCH_INTERVAL_MS = Ref(
    "scroll.notch_interval", 45.0, "ms (persona median)", A, "gap: no desktop reference",
    "Time between notches inside one flick of the wheel; right-skewed, not uniform.",
    "Social Lab / feed lab wheel events.")

# --- L2 session ----------------------------------------------------------------

READING_WPM = Ref(
    "read.wpm", 238.0, "words/min", L, "Brysbaert 2019",
    "Silent reading of non-fiction (fiction 260, aloud 183). 190 studies.")
READING_WPM_SD = Ref(
    "read.wpm_sd", 40.0, "words/min", A, "-",
    "Spread between people.",
    "Social Lab: per-post viewport time against post length.")
DWELL_SHAPE = Ref(
    "read.dwell_shape", 0.75, "Weibull k", D, "Liu, White & Dumais SIGIR 2010",
    "Dwell is Weibull with k < 1 ('screen and glean': most items glanced, a few read "
    "long). k itself is ours.",
    "Social Lab: fit Weibull to per-post viewport time.")
GLANCE_S = Ref(
    "read.glance", 0.35, "s", A, "-",
    "Floor: even a skipped post is looked at.",
    "Social Lab per-post viewport time, lower tail.")
SESSION_DRIFT = Ref(
    "read.session_drift", 0.35, "max relative drop in reading time", D,
    "Pozzana & Ferrara 2020; Singer et al. 2016",
    "Humans change within a session (later comments shorter, more replies); bots are "
    "stationary. Reading time falls by up to this much as a session goes on.",
    "Social Lab: per-post dwell against position in session.")
SESSION_DRIFT_ITEMS = Ref(
    "read.session_drift_items", 15.0, "items (time constant)", A, "-",
    "How quickly the drift sets in.", "As read.session_drift.")

# --- L3 account timing -----------------------------------------------------------

SESSION_CUTOFF_MIN = Ref(
    "time.session_cutoff", 60.0, "min", L, "Singer et al. 2016; Halfaker et al. 2015",
    "Inactivity that ends a session.")
WITHIN_SESSION_GAP_MIN = Ref(
    "time.within_gap", 6.85, "min (mode)", L, "Singer et al. 2016",
    "Reddit: gaps between comments inside a session.")
BETWEEN_SESSION_GAP_MIN = Ref(
    "time.between_gap", 794.0, "min (mode)", L, "Singer et al. 2016",
    "Reddit: gaps between commenting sessions (~13 h).")
SESSION_LENGTH_MIN = Ref(
    "time.session_length", 9.0, "min (median)", D, "Wang et al. USENIX Sec 2013",
    "Lognormal; spread chosen so ~10% of sessions are under 100 s, as for normal users "
    "(Sybils: 70%).",
    "Social Lab session logs.")
SESSION_LENGTH_SIGMA = Ref(
    "time.session_length_sigma", 1.3, "lognormal sigma", D, "Wang et al. USENIX Sec 2013",
    "See time.session_length.", "Social Lab session logs.")
SESSIONS_PER_DAY = Ref(
    "time.sessions_per_day", 2.0, "sessions/day (median persona)", A, "gap: no Reddit figure",
    "Heavy-tailed between personas.",
    "Social Lab longitudinal cohort.")
GAP_SIGMA = Ref(
    "time.gap_sigma", 1.4, "lognormal sigma of gaps between sessions", D,
    "Goh & Barabasi 2008; Barabasi 2005",
    "Above ~0.83 a lognormal gives burstiness B > 0, the human (bursty) side; independent "
    "draws give memory ~ 0, also the human side.",
    "Social Lab: B and M per participant.")
SLEEP_HOURS = Ref(
    "time.sleep", 7.5, "h", A, "-",
    "Nightly inactive window, persona-consistent. Chu et al. 2012: humans have a night "
    "trough, bots are flat.",
    "Social Lab hour-of-day profile.")
WAKE_HOUR = Ref(
    "time.wake", 7.5, "local hour (median persona)", A, "-",
    "Persona chronotype; SD 1 h between personas.", "Social Lab hour-of-day profile.")
DAILY_PEAK = Ref(
    "time.daily_peak", 0.75, "fraction of the waking day", D, "Golder & Macy 2011 (unverified)",
    "Activity is not flat while awake; it peaks in the evening.",
    "Social Lab hour-of-day profile.")
WEEKEND_SHIFT_H = Ref(
    "time.weekend_shift", 1.0, "h later wake on Sat/Sun", A, "-", "", "Social Lab day-of-week profile.")
WEEKEND_FACTOR = Ref(
    "time.weekend", 0.8, "relative activity on Sat/Sun", D, "Chu et al. TDSC 2012",
    "Humans are more active Mon-Fri on Twitter 2009; the magnitude is ours.",
    "Social Lab day-of-week profile.")
RAMP_UP_DAYS = Ref(
    "time.ramp_up", 14.0, "days to full activity", A, "gap: no Reddit newcomer curve",
    "New accounts start at a fraction of their eventual rate.",
    "Social Lab cohort from day 0.")
RAMP_UP_START = Ref(
    "time.ramp_up_start", 0.35, "activity on day 0 / full activity", A, "gap", "", "As time.ramp_up.")

# --- L4 action mix ----------------------------------------------------------------

BROWSE_SHARE = Ref(
    "mix.browse_share", 0.92, "share of actions that are browsing", L, "Benevenuto et al. IMC 2009",
    "Orkut clickstreams: browsing is 92% of activity. Sets the order read >> act.")
VOTE_PER_READ = Ref(
    "mix.vote", 0.06, "votes per post read (median persona)", A, "gap: votes are not public",
    "Ordering read > vote > comment > post is supported (van Mierlo 2014; Oswald 2025); "
    "the ratios are not.",
    "Social Lab action logs.")
COMMENT_PER_READ = Ref(
    "mix.comment", 0.012, "comments per post read (median persona)", A, "gap", "", "Social Lab action logs.")
POST_PER_READ = Ref(
    "mix.post", 0.002, "posts per post read (median persona)", A, "gap", "", "Social Lab action logs.")
PARTICIPATION_SIGMA = Ref(
    "mix.participation_sigma", 1.0, "lognormal sigma between personas", D, "van Mierlo 2014",
    "Participation is heavy-tailed: under 25% ever post, superusers write ~75%.",
    "Social Lab: per-participant action counts.")


def all_refs() -> list[Ref]:
    """Every Ref in this module, for documentation checks and calibration."""
    return [v for v in globals().values() if isinstance(v, Ref)]
