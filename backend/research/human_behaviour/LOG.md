# Research log: iterations in order

Every step, in order:

- what was tried;
- why: [LIT] taken from a paper, [GREY] public non-peer-reviewed source, or
  [ATTEMPT] our own design;
- how it was checked, and the result;
- what it led to.

Dates are commit dates or run dates; the evidence is named in each entry. An
attempt that failed stays here and stays runnable in `baselines/`.

---

## Starting point (before the research, October)

The engineering phase left behind behaviour code, a test page and a judge.
They are the baseline the research starts from.

| Iteration | Date | What | Basis | Evidence |
|---|---|---|---|---|
| Pointing attempt 0 | 7 Oct | Curved path (cubic Bezier with a random bow), points 4–16 ms apart | [ATTEMPT], common practice in automation tools | git `4949252` |
| Pointing attempt 1 | 11 Oct | Added hand timing: duration from Fitts's law; speed rises and falls (minimum-jerk), peaking early; small tremor | [LIT] Fitts 1954, Flash & Hogan 1985 + [ATTEMPT] | git `0d76eff` |
| Feed lab | 7–19 Oct | Test page with in-page checks, CreepJS, rebrowser, reCAPTCHA; a robotic reader as the negative control | [LIT] for the detectors + [ATTEMPT] for the checks | `docs/behaviour/TEST_ENVIRONMENT.md` |
| Judge | 16 Oct | Random-forest stroke classifier trained on SapiMouse, Iliou et al. and BeCAPTCHA Method 1; never on our output. Held-out AUC 0.996–0.999 | [LIT] data and features | `tests/behaviour/test_env/bot_model/REPORT.md` |

---

## Phase 1: literature (16–23 Nov)

**Why:** attempts 0 and 1 were guesses about what looks human. Before changing
the model again, we collected what is actually known.

**What:**
- a systematic review following PRISMA 2020, Kitchenham and Wohlin;
- seven layers that detectors look at: input, session, account timing,
  content, coordination, environment, platform enforcement;
- about 40 measured human values;
- a list of what the literature does not know.

**Result:**
- **Values with a paper behind them:** pointing (Phillips & Triggs 2000),
  typing (Dhakal et al. 2018), reading (Brysbaert 2019), sessions (Wang et al.
  2013; Singer et al. 2016).
- **Missing from the literature:** click holds, desktop scrolling, how people
  compose text while typing, Reddit-specific values.

**Evidence:** `docs/behaviour/literature-review.md`, `docs/behaviour/notes/`.

---

## Phase 2: model built from the literature (23 Nov)

### Attempt 2, all modalities [LIT]

**Why:** replace guesses with published values, and record each value with
its source, so every choice can be traced to a paper.

**What changed:**

| Modality | Change |
|---|---|
| Pointing | Movement as a primary stroke plus corrections, each with a lognormal speed profile (the sigma-lognormal model, Plamondon). Parameters set so speed peaks at 29% of the movement, with about 2.2 strokes, about 2.7 mm overshoot, and a 4.3° heading error (Phillips & Triggs 2000). |
| Typing | 116 ms holds independent of speed; 25% of keys pressed before the previous one is released; typos noticed a key or two late (Dhakal et al. 2018). |
| Reading | 238 words per minute (Brysbaert 2019); most posts glanced at, a few read in full (Liu et al. 2010); less reading as a session goes on (Pozzana & Ferrara 2020). |
| Account timing | Daily rhythm, irregular bursts of sessions (Goh & Barabási 2008; Chu et al. 2012). |

Values the literature does not have were recorded as assumptions, each with
how we will measure it.

**Check:** does the generator reproduce the papers' own numbers? All 21 checks
pass (`app/behaviour/evaluation/calibration.py`).

**What this does not show:** matching averages from papers does not mean a
detector cannot tell. That is Phase 3.

**Evidence:** `app/behaviour/reference.py`, `docs/behaviour/FEATURES.md`.

---

## Phase 3: first evaluation (2–4 Dec)

### I1, iteration 1: model vs robotic control in the feed lab (2 Dec)

**Why:** first look at the whole session against several detectors at once.

**What:** 6 sessions with the model and 6 with the robotic control, each
through a residential proxy.

**Result:**

| Judge | Model | Robotic control |
|---|---|---|
| Stroke classifier (bot probability) | 0.26 | 0.73 |
| Lab behaviour score | 98 | 0 |
| Click hold | 89 ms | 5 ms |
| Key-gap variation | 0.51 | 0.07 |
| reCAPTCHA | 0.3 | 0.3 |
| rebrowser | Playwright detected | Playwright detected |
| CreepJS | canvas patch flagged as a "lie" | canvas patch flagged as a "lie" |

**What it showed:** movement separates the model clearly from a robot. The
remaining detection comes from the tooling and the reputation score, not from
behaviour.

**Missing:** people. Without the manual runs, the AUC against humans cannot
be computed.

**Evidence:** `tests/behaviour/test_env/runs/` (from 2 Dec);
`compare_runs.py --aggregate --since 2026-12-02`.

### U1, iteration 1: every pointing attempt against people (4 Dec)

**Why:** I1 compared with a robot, not with people, and mixed every modality.
U1 isolates one act and compares it with real people.

**What:** 1,500 movements by SapiMouse users 101–120, people the judge never
saw. Every generator drew a movement between the same two points.

**Result:**

| Generator | Basis | Judged human | AUC vs people | Straightness (people 0.84) |
|---|---|---|---|---|
| straight line (Playwright) | naive | 0% | 1.000 | 1.00 |
| BeCAPTCHA Method 1 | [LIT], seen by the judge | 0% | 1.000 | 0.99 |
| WindMouse | [GREY] | 29% | 0.991 | 0.98 |
| our attempt 0 | [ATTEMPT] | 4% | 0.999 | 0.98 |
| our attempt 1 | [LIT] + [ATTEMPT] | 87% | 0.964 | 0.96 |
| **our attempt 2** | **[LIT]** | **99%** | **0.961** | **0.94** |

**What it showed:**
1. Each attempt came closer to people. The biggest step was attempt 1's speed
   profile.
2. Attempt 2 passes the judge's threshold, but people are still ranked as
   more human. Mean bot probability is 0.02 for people vs 0.20 for attempt 2.
3. One visible cause: **paths too straight**. The 4.3° heading error comes
   from a lab task with clear targets; free movement in a browser bows more.
4. Possible second cause: different recorders. The judge's strongest feature
   uses raw event timing.

**Replicability:** run twice with the same seed and got identical tables.

**Evidence:** `results/u1_pointing_2026-12-04_n1500.md`.

---

## Next iterations (planned)

| Iteration | Why | Basis |
|---|---|---|
| U1, iteration 2: judge without raw-timing features | Separate the recorder from the hand (weakness 4 above) | [ATTEMPT] |
| Pointing attempt 3: path bow and end of movement measured on SapiMouse users 1–100 instead of the lab value | Fix the straightness found in U1; re-test on 101–120 | [LIT] data + [ATTEMPT] |
| I1, iteration 2: with people's manual runs | AUC against people, not only against a robot | [LIT] method |
| U3, iteration 1: typing vs the CMU benchmark | Second modality at unit level | [LIT] |
| Task lab T1 | Same recorder for people and bots | [LIT] task design |
