# Behaviour features: literature ↔ code ↔ tests

This file shows how the behaviour layer (`backend/app/behaviour/`) maps to the
literature review ([literature-review.md](literature-review.md)). For each
feature it gives the claim the literature makes, the code that implements it,
the value it uses and how firm that value is, and the test that checks it.
Where the literature has no value, it names the measurement that will supply one.

Behaviour version: **2026.11-lit1** (`reference.BEHAVIOUR_VERSION`). Every
behaviour run records it with the persona's full profile. Bump it whenever a
value or model changes, and never change it in the middle of an experiment wave.

## How the mapping is kept honest

- **One source of numbers.** Every value taken from the literature is a `Ref`
  in [`reference.py`](../../backend/app/behaviour/reference.py). Each `Ref` has
  an id, a value, its units, its source and a basis:
  - **literature**: the number the source reports.
  - **direction**: the source gives the shape or the direction of an effect;
    the size here is ours.
  - **assumption**: no source has it; it is a placeholder until our own
    measurement replaces it.

  Code reads these values (e.g. `ref.KEY_HOLD_MS`) instead of hard-coding them,
  so you can find every use of a paper's value by searching for its id.
- **Tests enforce it.** These live in
  [`test_literature_calibration.py`](../../backend/tests/behaviour/test_literature_calibration.py):
  - every `Ref` id appears in this file;
  - this file names no id that doesn't exist;
  - every `Ref` is used by the code;
  - every assumption says how it will be measured;
  - the generated behaviour, measured the way the paper measured it, matches
    the paper's value.
- **Citations.** The sources are named in short form. The full citation and its
  verification tag ([V], [V-cite], [UNVERIFIED], …) are in the literature
  review. Check the tag before you cite anything in the thesis.

## Layer 1: input (mouse, keyboard, wheel)

| Feature | What the literature says | Code | Refs | Tested by |
|---|---|---|---|---|
| Movement time | Fitts's law: time grows with log2(D/W+1); a mouse delivers about 4.3 bits/s | `primitives/mouse.py` `plan_movement` | `mouse.throughput`, `mouse.throughput_sd`, `mouse.intercept`, `mouse.time_spread` | calibration: throughput |
| Early speed peak | Peak speed at about 29% of movement time (71% of the time is spent slowing down). Minimum-jerk peaks at 50%, which is too clean | `Stroke`, `_stroke` (each stroke's speed follows a lognormal curve, Plamondon's sigma-lognormal model) | `mouse.peak_velocity_at`, `mouse.stroke_sigma` | calibration: speed peak; `test_mouse.py` |
| Submovements | About 2.2 per aimed movement: a primary stroke plus corrections that overlap it | `plan_movement` | `mouse.submovements` | calibration: submovements |
| Overshoot or undershoot | The primary stroke overshoots by about 2.7 mm or falls a few percent short; corrections close the gap | `plan_movement` | `mouse.overshoot`, `mouse.overshoot_chance`, `mouse.undershoot` | calibration: overshoot |
| Bowed path | Heading at peak speed is about 4.3° off the straight line to the target | `plan_movement` (heading sweeps across each stroke) | `mouse.heading_error` | calibration: heading error |
| Speed ripple | About 7.85 speed-up/slow-down impulses per second | `sample_movement` (time warp at about 3.9 Hz) | `mouse.impulses` | calibration: impulses |
| Event rate | Pointer events about once per display frame | `sample_movement` | `mouse.sample_interval` | `test_mouse.py` |
| Reaction time | The hand starts about 240 ms after a target appears | `executor.Actor._resolve` | `mouse.reaction` | `test_a_target_that_appears_late_gets_a_reaction_time` |
| Click hold | **Gap in the literature.** Vendors only say "tens of ms" and that bots repeat one value | `executor.Actor._click_here` | `mouse.click_hold`, `mouse.click_hold_range` | `test_click_hold_follows_the_persona_not_its_hesitancy` |
| Typing speed | 51.6 WPM, SD about 20 between people, measured as effective speed | `primitives/keyboard.py` `plan_keystrokes` | `keys.wpm`, `keys.wpm_sd` | calibration: wpm; `test_keyboard_scroll_timing.py` |
| Key hold | 116 ms, SD 23 between people, independent of typing speed; within one person, lognormal with σ 0.34 | `plan_keystrokes` | `keys.hold`, `keys.hold_sd`, `keys.hold_spread` | calibration: hold |
| Gaps between keys | Right-skewed; slower after a word and much slower after a sentence | `plan_keystrokes`, `_pause_after` | `keys.gap_spread`, `keys.word_pause`, `keys.sentence_pause` | `test_typing_slows_after_a_sentence_ends` |
| Rollover | 25% of keystrokes, with about 30 ms overlap (up to 100 ms); faster typists roll over more | `plan_keystrokes` (key down/up timeline), `play` | `keys.rollover`, `keys.rollover_sd`, `keys.rollover_overlap` | calibration: rollover |
| Typos and corrections | Corrections are 5.9–6.5% of keystrokes, keystrokes per character 1.173, uncorrected errors 1.17% | `_key_sequence` (a neighbouring key, sometimes noticed late) | `keys.typo_rate`, `keys.notice_delay`, `keys.uncorrected` | calibration: backspace share and keystrokes per character; `test_typos_are_sometimes_noticed_late`, `test_free_text_may_keep_a_typo_and_is_not_verified` |
| Wheel | Notches as separate events; time between notches is a **gap in the literature** | `primitives/scroll.py` `wheel` | `scroll.notch_px`, `scroll.notch_interval` | `test_notch_gaps_follow_the_persona_and_are_right_skewed` |

Detectors these features answer: BeCAPTCHA-Mouse fits sigma-lognormal models
to single trajectories; Chu et al. 2013 use global mouse and keystroke
features. Iliou et al. 2021 combine mouse movement with web logs and found that
human-like mouse movement is harder to fake than browsing. Results from the
detectors themselves (our own classifier, CreepJS, rebrowser) are in the feed
lab: [TEST_ENVIRONMENT.md](TEST_ENVIRONMENT.md).

## Layer 2: session (reading a feed)

| Feature | What the literature says | Code | Refs | Tested by |
|---|---|---|---|---|
| Reading speed | Silent reading of non-fiction: 238 words per minute | `primitives/timing.py` `reading_time_s` | `read.wpm`, `read.wpm_sd` | calibration: read wpm |
| Screen and glean | Time on a page follows a Weibull distribution with k < 1: most items are glanced at, a few are read long | `item_dwell_s` | `read.dwell_shape`, `read.glance` | calibration: median/mean; `test_dwell_is_mostly_short_with_a_long_tail` |
| Drift within a session | People change during a session (later comments are shorter, replies increase); bots stay the same. Adding this feature raised detection AUC from about 83% to 97% | `executor.Actor._engagement` | `read.session_drift`, `read.session_drift_items` | `test_reading_engagement_drifts_down_over_a_session` |
| Reading before acting | On Renren, 70% of fake-account sessions lasted under 100 s and about 60% had a single click; normal users browse | `ReadFeed` goal; `schedule.ActionMix` | `mix.browse_share` | calibration: browse share |

## Layer 3: account timing

| Feature | What the literature says | Code | Refs | Tested by |
|---|---|---|---|---|
| Daily rhythm | Humans are quiet at night and more active on weekdays; bots are flat | `schedule.py` `Rhythm.weight` | `time.wake`, `time.sleep`, `time.daily_peak`, `time.weekend`, `time.weekend_shift` | calibration: night share and weekend ratio; `test_nobody_is_online_while_asleep` |
| Bursty, memoryless gaps | Human activity has high burstiness B and near-zero memory M | `plan_sessions` (lognormal gaps in activity time) | `time.gap_sigma`, `time.sessions_per_day` | calibration: B and M |
| Session length | About 10% of normal sessions are under 100 s (70% for fake accounts) | `plan_sessions` | `time.session_length`, `time.session_length_sigma` | calibration: share under 100 s |
| Session boundary | A 60-minute gap starts a new session; Reddit gaps between comments peak at about 6.9 min (within a session) and about 13 h (between) | `plan_sessions`; `evaluation/timing_stats.py` `sessions`, `gap_modes` | `time.session_cutoff`, `time.within_gap`, `time.between_gap` | `test_sessions_split_on_the_cutoff` |
| No clock alignment | Cron and timers line up with the clock; detectors use the second-of-minute and minute-of-hour distributions | continuous start times | (checked under `time.session_cutoff`) | calibration: clock p; `test_clock_alignment_flags_cron` |
| Newcomer ramp-up | **Gap in the literature**: no Reddit growth curve for new accounts | `schedule.ramp` | `time.ramp_up`, `time.ramp_up_start` | `test_a_new_account_ramps_up` |

## Layer 4: action mix

| Feature | What the literature says | Code | Refs | Tested by |
|---|---|---|---|---|
| Order of actions | Reading ≫ voting > commenting > posting. The order is documented; the Reddit ratios are not, because votes aren't public | `schedule.ActionMix`, `mix_for` | `mix.vote`, `mix.comment`, `mix.post` | calibration: order |
| Unequal participation | Under 25% of members ever post; superusers write about 75% of the content | `mix_for` (participation level per persona, heavy-tailed) | `mix.participation_sigma` | `test_action_mix_is_ordered_and_heavy_tailed_across_a_fleet` |

## Audit tools: the same measurement for our personas and for humans

[`evaluation/timing_stats.py`](../../backend/app/behaviour/evaluation/timing_stats.py)
takes a list of event times and computes what the detection literature computes:

- burstiness B (Goh & Barabási), with the finite-size correction (Kim & Jo, formula not verified);
- memory M;
- corrected conditional entropy (Chu et al. 2012);
- hour-of-day and day-of-week profiles, and the nightly gap;
- clock-alignment χ² tests (Zhang & Paxson);
- sessions, and the Reddit gap modes (Singer et al.);
- synchrony between two accounts (SynchroTrap, DeBot).

Run it on the fleet's logs and on Social Lab participants with the same code.
That comparison is the result. Synchrony is a check on the fleet itself
(literature review, Step 2d), not a threshold to tune down to.

[`evaluation/calibration.py`](../../backend/app/behaviour/evaluation/calibration.py)
checks the generator against the literature (the snapshot below). The feed lab
checks it against detectors (TEST_ENVIRONMENT.md).

## Calibration snapshot

Generated by `.venv/Scripts/python.exe -m app.behaviour.evaluation.calibration`
(behaviour 2026.11-lit1). Each row generates behaviour with the models,
measures it the way the source did, and compares it with the reference.

| Ref | Measured on generated behaviour | Target | Generated | OK |
|---|---|---|---|---|
| `mouse.peak_velocity_at` | speed peak, share of movement time | 0.29 +/- 0.04 | 0.297 | yes |
| `mouse.submovements` | submovements per aimed movement | 2.2 +/- 0.25 | 2.15 | yes |
| `mouse.overshoot` | overshoot past target, mm (moves that overshoot) | 2.67 +/- 0.8 | 3.01 | yes |
| `mouse.heading_error` | heading error at peak speed, degrees | 4.3 +/- 1.2 | 4.47 | yes |
| `mouse.impulses` | accel/decel impulses per second | 7.85 +/- 1.5 | 7.49 | yes |
| `mouse.throughput` | bits / (movement time - intercept), median | 4.3 +/- 0.6 | 4.27 | yes |
| `keys.wpm` | effective words per minute | 51.56 +/- 5 | 52.7 | yes |
| `keys.hold` | median key hold, ms | 116 +/- 12 | 112 | yes |
| `keys.rollover` | share of keys pressed while another is held | 0.25 +/- 0.08 | 0.188 | yes |
| `keys.typo_rate` | backspaces, share of keystrokes (Dhakal 5.9-6.5%) | 0.062 +/- 0.012 | 0.053 | yes |
| `keys.typo_rate` | keystrokes per character (Dhakal 1.173) | 1.173 +/- 0.06 | 1.12 | yes |
| `read.wpm` | words per minute over many posts | 238 +/- 24 | 255 | yes |
| `read.dwell_shape` | median / mean dwell (< 1: screen and glean) | 0.7 +/- 0.2 | 0.571 | yes |
| `time.session_length` | share of sessions under 100 s (Wang: 10%) | 0.1 +/- 0.05 | 0.0977 | yes |
| `time.gap_sigma` | burstiness B of session gaps (human: bursty, > 0) | >= 0.15 | 0.171 | yes |
| `time.gap_sigma` | memory M of session gaps (human: ~0) | 0 +/- 0.15 | -0.0247 | yes |
| `time.sleep` | share of sessions starting 01:00-05:00 local (flat bot: 0.17) | <= 0.03 | 0.0148 | yes |
| `time.weekend` | weekend / weekday activity per day | 0.8 +/- 0.15 | 0.86 | yes |
| `time.session_cutoff` | clock alignment p, seconds of minute, all personas (cron: ~0) | >= 0.01 | 0.913 | yes |
| `mix.browse_share` | share of actions that are reading | 0.92 +/- 0.05 | 0.925 | yes |
| `mix.vote` | personas with vote > comment > post | 1 +/- 0 | 1 | yes |

Three calibration factors inside the mouse model make the *measured* value
match the paper, because the measurement includes effects the plan alone
doesn't:

- **Heading error, ×0.6:** tremor and speed ripple add to the planned error.
- **Overshoot, ×1.5:** corrections start before the primary stroke ends, which
  eats into the overshoot.
- **Correction-count weights:** set so the mean is about 2.2 submovements.

Each is commented where it's used.

## Gaps: what we will measure ourselves

Every value marked **assumption** or **direction** above becomes a measurement.
Grouped by where the data comes from:

| Source | What to measure | Refs it will replace |
|---|---|---|
| Social Lab: pointer trajectories | Fitts fit per person (throughput, intercept, residual spread), sigma-lognormal fit, how often the primary stroke overshoots, button holds | `mouse.throughput_sd`, `mouse.intercept`, `mouse.time_spread`, `mouse.stroke_sigma`, `mouse.overshoot_chance`, `mouse.undershoot`, `mouse.click_hold`, `mouse.click_hold_range` |
| Social Lab: comment box (timing only) | Gaps between keys when composing, pauses at words and sentences, backspace runs, keystrokes per character | `keys.gap_spread`, `keys.word_pause`, `keys.sentence_pause`, `keys.typo_rate`, `keys.notice_delay` |
| Social Lab and feed lab: wheel and viewport | Size of and time between wheel notches; time each post is on screen against its length; how that changes with position in the session | `scroll.notch_px`, `scroll.notch_interval`, `read.wpm_sd`, `read.dwell_shape`, `read.glance`, `read.session_drift`, `read.session_drift_items` |
| Social Lab: longitudinal cohort | Sessions per day, B and M, hour and weekday profiles, sleep window, session length, ramp-up from day 0, action ratios, participation inequality | all `time.*` assumptions, `mix.vote`, `mix.comment`, `mix.post`, `mix.participation_sigma` |
| Feed lab: human runs | Timestamps of pointer events (frame rate) | `mouse.sample_interval` |
| Public datasets | Aalto 136M keystrokes (per-person gap spread); SapiMouse and Balabit (click holds), to cross-check Social Lab | `keys.gap_spread`, `mouse.click_hold` |

To replace an assumption: change the `Ref`'s value, set its basis to
`literature` (or "measured", citing our dataset), bump `BEHAVIOUR_VERSION`,
rerun the calibration and paste the table above.

## What this layer does not model, and where it lives

- **Environment** (fingerprint, IP, location) is handled by
  `fingerprint.py`, `worker_patch.py` and `fingerprint_audit.py`, with the
  persona check before each run. Literature: review Step 2d, notes 06.
- **Content** (what a comment says, LLM text) is not implemented yet
  (ROADMAP Phase 3). Literature: review Step 2c, notes 04.
- **Coordination between accounts:** each persona's schedule comes from its own
  seed, so the fleet shares no clock. Beyond that, coordination is something we
  measure (`timing_stats.synchrony`) rather than tune. See review Step 2d.
- **Reddit enforcement** is an outcome to observe (account lifecycle and
  monitoring), not an input. See review Step 2d and notes 07.
- **`algorithms/`** holds the older Bezier-based cursor used by the email and
  Reddit signup pipelines. It is not literature-calibrated. Moving those
  pipelines onto `Actor` would put them on this model.
- **`robotic.py`** is the deliberately robotic negative control and should
  stay uncalibrated.
