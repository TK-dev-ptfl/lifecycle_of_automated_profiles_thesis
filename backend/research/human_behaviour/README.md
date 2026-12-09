# Research: what makes automated interaction look human, and what gives it away

Started 2026-11-16. This folder is the research part of the behaviour layer.
The model being studied is in [`app/behaviour/`](../../app/behaviour/), the
literature it is built on is in [`docs/behaviour/`](../../../docs/behaviour/README.md),
and the experiments on it are here.

| Read | For |
|---|---|
| this file | the question, the process so far, the data, the levels, and what we found |
| [TESTS.md](TESTS.md) | every test explained: what it asks, which data, what is compared, why it is designed so |
| [LOG.md](LOG.md) | every iteration in order: what was tried, why, the result, the next step |
| `results/` | the raw result of every run, never overwritten |

## 1. Question

**How close can automated browser interaction get to a person's, and which
properties give it away?**

Studied at four levels, from a single act to a whole goal. At each level the
bot is judged against **people**, by detectors that **never saw our
generator**.

The project needed this because the first engineering phase (Reddit account
creation, May–November) kept running into detection. The question here is
general, on any website; applying it back to Reddit comes later.

## 2. The process so far

| Phase | Dates | What was done | Basis | Output |
|---|---|---|---|---|
| 0. Starting point | 7 Oct – 19 Oct | Behaviour code from the engineering phase:<br>- curved mouse paths (attempt 0) and hand-like timing (attempt 1);<br>- a feed-lab test page with detectors;<br>- a stroke classifier as an independent judge | own attempts; judge built on published data | git `4949252`, `0d76eff`; `docs/behaviour/TEST_ENVIRONMENT.md`; `bot_model/REPORT.md` |
| 1. Literature | 16 – 23 Nov | Systematic review (PRISMA): 7 layers of what detectors look at, about 40 human reference values, and what the literature does not know | literature | `docs/behaviour/literature-review.md` |
| 2. Model from the literature | 23 Nov | Attempt 2: every parameter taken from a paper, with its source (`app/behaviour/reference.py`); checked that the generator reproduces the papers' values | literature | `docs/behaviour/FEATURES.md`; calibration 21/21 |
| 3. First evaluation | 2 – 4 Dec | Integration: model vs robotic control in the feed lab. Unit: all attempts vs real people's mouse movements | own test design on literature methods | `results/`, LOG.md |
| 4. Next | from 5 Dec | Attempt 3 (fix what U1 found); typing and click tests; task lab for our own human data; human baseline in the feed lab | — | plan below |

## 3. Data: three sources, used for different things

The bot's movements are always generated. The **human** side comes from one
of three places:

| Source | What it is | Used for | Status |
|---|---|---|---|
| **A. Public datasets** | Recordings other researchers published:<br>- SapiMouse: 120 people, mouse;<br>- Iliou et al.: people and bots, mouse and web logs;<br>- CMU benchmark: 51 typists;<br>- Aalto 136M: typing. | Training the judges, and as the human reference in unit tests, so no data collection is needed to start | in use (SapiMouse, Iliou, CMU downloaded) |
| **B. Our lab recordings** | People and bots doing exactly the same thing on our own pages:<br>- manual runs in the feed lab;<br>- the task lab: short set tasks such as click these targets or type this sentence. | The fairest comparison: same page, same task, same recorder for both sides | feed-lab manual runs: being collected; task lab: designed |
| **C. Social Lab** | Our consented mock social network, where people browse, like and comment freely. | Natural-session behaviour (rhythm, reading, actions) and values the literature does not have | built 27 Oct; number of participants to be reported; limitation: people on a mock network may not behave as on a real one |

Why all three:
- **A** gives large, independent data now, but recorded on other people's
  pages and devices.
- **B** removes that difference.
- **C** is the only source of behaviour in a realistic setting.

## 4. Levels, and where each stands

| Level | Unit of analysis | Human data | Tests | Status |
|---|---|---|---|---|
| **Unit** | one act: a mouse movement, a click, typing, a wheel flick, reading one post | A (later B) | U1 pointing, U2 click, U3 typing, U4 scrolling, U5 reading | **U1 done** (two iterations measured); calibration of all five against the literature done |
| **Task** | one set task, done identically by people and bots | B | T1–T7 | designed |
| **Integration** | a whole browsing session on a realistic page | B, later C | I1 session, I2 drift, I3 consistency | **I1: model and robotic control measured**, human runs being collected |
| **E2E** | reaching a goal on a site whose layout the agent reads itself | B | E1–E3 | designed |

Each test is described in [TESTS.md](TESTS.md).

## 5. What makes interaction look bot-like (findings so far)

Evidence:
- **[lit]:** reported in a paper.
- **[U1], [I1]:** measured by us in that test.

| What gives a bot away | Evidence | Fixed in our model? |
|---|---|---|
| Straight paths at constant speed | [lit] BeCAPTCHA-Mouse; [U1] linear: 0% judged human | yes (attempt 0 onward) |
| No acceleration and deceleration; the speed peak in the wrong place | [lit] Phillips & Triggs 2000; [U1] attempt 0: 4% → attempt 1: 87% judged human | yes (attempts 1–2) |
| **Paths straighter than people's** | [U1] straightness 0.94 vs 0.84 | **no**, the target of attempt 3 |
| Zero-length clicks and key presses | [lit] vendors; [I1] robotic control: clicks held 5 ms vs 89 ms | yes |
| Evenly spaced keystrokes, constant holds, no rollover | [lit] Dhakal et al. 2018; [I1] key-gap variation 0.07 vs 0.51 | yes |
| Reading nothing, or the same time per post | [lit] Wang et al. 2013, Liu et al. 2010 | yes (attempt 2) |
| The same behaviour all session | [lit] Pozzana & Ferrara 2020 | yes (attempt 2); not yet tested (I2) |
| **The automation tooling itself** | [I1] rebrowser detects Playwright; CreepJS reports our canvas patch as a "lie" | **no**: not behaviour |
| **Reputation scores** | [I1] reCAPTCHA 0.3 for both model and robotic control | **no**: not behaviour |

The main result so far: **movement is largely solved; what still gives the
bot away is the tooling and reputation around it, and some motor details**
(path curvature).

## 6. Rules followed by every test

1. **People are the reference.** A robotic control only shows that the judge
   works.
2. **Judges never see our generator.** Otherwise a pass would be circular
   (Hays et al. 2023: detectors learn their training data).
3. **The people in a test were not in the judge's training data.**
4. **Every result is compared with naive generators and with our own earlier
   attempts,** to show the change is real.
5. **Replicable:**
   - fixed seeds;
   - failed attempts kept as runnable code copied from their commits;
   - result files never overwritten and naming their commit and behaviour
     version.

## 7. Running

From `backend/`:

```bash
.venv/Scripts/python.exe -m research.human_behaviour.run_all            # every level, about 1 minute
.venv/Scripts/python.exe -m research.human_behaviour.run_all --quick    # smaller samples
.venv/Scripts/python.exe -m research.human_behaviour.run_all --only U1
```

Every stage ends as one of:

- `done`;
- `skipped`: data missing; the report says what to download;
- `planned`;
- `error`.

The first stage runs the code's own tests (pytest), so no result comes from
broken code. Feed-lab sessions open real browsers and human ones need a
person, so they are recorded with `run_feed_reader.py`
(`docs/behaviour/TEST_ENVIRONMENT.md` §8); `run_all` aggregates them.

## Layout

```
run_all.py             every stage, unit to e2e
stats.py               AUC, bootstrap intervals
baselines/pointing.py  mouse generators: naive, literature, grey, our attempts v0, v1, v2 (kept forever)
data/sapimouse.py      human reference for U1 (source A)
unit/u1_pointing.py    U1
results/               one file per run
tests/                 pytest for this code (not the research tests)
```
