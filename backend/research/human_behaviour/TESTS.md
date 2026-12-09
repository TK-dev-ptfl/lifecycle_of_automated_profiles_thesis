# The tests, explained

Every test is the same experiment at a different scale:

1. **People do something.** Their recording is the *human sample*.
2. **The bot does the same thing.** Our model, our earlier attempts, and some
   naive or published bots each produce their own *bot samples*.
3. **A judge scores every sample** with "how bot-like is this". The judge is a
   detector that has seen people and *other* bots, but never ours.
4. **Compare the scores.** If the judge cannot tell our samples from people's,
   the behaviour passes at that level. The measured differences show what
   still gives the bot away.

The main number is the **AUC**: the probability that the judge rates a random
bot sample as more bot-like than a random human sample.

- **0.5:** it cannot tell them apart (the goal).
- **1.0:** it always can.

Next to it:

- **judged human:** the share of samples under the judge's 0.5 threshold, what
  a deployed detector would let through;
- **the measurements that differ most,** which point to the cause.

Where the human data comes from (sources A, B, C) is explained in
[README §3](README.md#3-data-three-sources-used-for-different-things).

## Why it is designed this way

| Choice | Why | Basis |
|---|---|---|
| Compare with people, not only with a robotic control | Beating a robot only shows we are not maximally mechanical; the question is about people | own design |
| The judge never saw our generator | A detector trained on our output proves nothing when we beat it; detectors mostly learn their training set | [LIT] Hays et al. 2023 |
| The people in the test were not in the judge's training set | Otherwise the human side looks more human than new people would | standard held-out evaluation |
| Same start and end points (or the same task) for people and bot | Controls geometry and task, so the difference is the behaviour | [LIT] BeCAPTCHA-Mouse builds its synthetic bots on real strokes' endpoints |
| AUC as the main number | Independent of any threshold; reads directly as "can it tell" | [LIT] Hanley & McNeil 1982 |
| Earlier attempts and naive bots measured every time | A single number says little; showing each attempt moved closer is the evidence the design works | own design |
| Several judges at the integration level | One judge has blind spots; detectors in practice combine signals | [LIT] Iliou et al. 2021 |

## Unit level

### U1: one mouse movement (done; iterations in LOG.md)

| | |
|---|---|
| **Question** | Does a single movement from A to B move like a hand? |
| **Human sample** | Source A: SapiMouse, 1,500 movements by users 101–120 (people clicking targets in a browser). |
| **Bot samples** | For each human movement, every generator draws one between the same two points:<br>- *linear*: what Playwright does by default;<br>- *BeCAPTCHA Method 1*: a published synthetic bot;<br>- *WindMouse*: popular in automation tools;<br>- *our attempts 0, 1, 2*. |
| **Judge** | Our stroke classifier (random forest, 23 features of the movement: speed profile, straightness, turning, jerk). Trained on SapiMouse users 1–100, Iliou et al. people and bots, and BeCAPTCHA Method 1. Never on our model or on WindMouse. |
| **Measures** | AUC with a 95% interval, share judged human, and the medians of speed-peak position, straightness and end speed against people's. |
| **Why so** | Mouse kinematics are what mouse detectors use [LIT: BeCAPTCHA-Mouse; Chu et al. 2013] and what motor-control research describes [LIT: Fitts; Flash & Hogan; Plamondon]. One movement at a time isolates the motor signal from what the page is about. |
| **Result so far** | Each attempt moved closer to people. Attempt 2 is judged human 99% of the time, but the AUC is still 0.96, so the judge still ranks people as more human. The visible cause: our paths are too straight. |
| **Known weakness** | People's movements and ours come from different recorders (different event rates), and the judge's strongest feature is based on raw event timing. Part of the gap may be the recorder, not the hand. Planned check: the same test with a judge trained without timing features; in the long run the task lab (source B) removes the difference. |

### U2: click (planned)

| | |
|---|---|
| **Question** | Is the button held, and is there a pause before the press, the way people do it? |
| **Human sample** | Source A: SapiMouse and Balabit button events. Later source B, task T2. |
| **Bot samples** | Our model; a zero-length click (Playwright default); a fixed delay. |
| **Judge** | Comparison of the hold and pause distributions with people's (Kolmogorov–Smirnov), plus a small classifier on those two values. |
| **Why** | Bots repeat identical holds. No paper gives a human value, only vendors' "tens of ms", so this is a gap we fill ourselves [ATTEMPT]. |

### U3: typing (planned; the model already matches the literature's averages)

| | |
|---|---|
| **Question** | Does the rhythm of key presses look like a person typing? |
| **Human sample** | Source A: CMU benchmark (51 typists, fixed password), Aalto 136M (copying sentences). Later source B, task T4 (copying and composing). |
| **Bot samples** | Our model; a fixed delay per key; uniform random delay. |
| **Judge** | The CMU benchmark's own anomaly detectors [LIT: Killourhy & Maxion 2009], plus a classifier on holds, gaps, overlaps and corrections. |
| **Why** | Holds, gaps and rollover are what keystroke research measures [LIT: Dhakal et al. 2018]. Copying and composing differ, and no public data covers composing, so the task lab adds it. |

### U4: scrolling (planned)

| | |
|---|---|
| **Question** | Does the wheel move in human rhythm (bursts of notches, pauses, overshoot and return)? |
| **Human sample** | Source B (task T5, feed-lab manual runs). No public desktop dataset exists. |
| **Why** | There is a gap in the literature [ATTEMPT]: the model's values are assumptions until this test measures people. |

### U5: reading (planned; the model already matches the literature's averages)

| | |
|---|---|
| **Question** | Is time on a post related to its length, the way people's is (mostly glances, a few read in full)? |
| **Human sample** | Source B (task T6, feed lab), then source C. |
| **Why** | [LIT: Brysbaert 2019, reading speed; Liu et al. 2010, Weibull-shaped dwell times]. |

## Task level (designed)

**T1–T7** are short set tasks on one page of our own, done by people and by
the bot in exactly the same way:

- T1 click targets;
- T2 button sequence;
- T3 drag and drop;
- T4 typing;
- T5 scroll to a line;
- T6 read and answer;
- T7 a short form combining them.

**Why:** in U1–U5 the people come from other researchers' pages and devices,
so the difference can partly be the recording. Here both sides are recorded by
the same page.

**Design:** follows established tasks [LIT: the ISO 9241-9 pointing task; the
CMU fixed-text design; MacKenzie's phrase set]. Collection reuses Social Lab's
consent and storage.

## Integration level

### I1: a whole session (model and robotic control measured; human runs being collected)

| | |
|---|---|
| **Question** | In a whole reading session on a realistic feed, can detectors tell the model from people? |
| **Human sample** | Source B: people reading the same feed-lab page by hand (`--scenario feed-lab-manual`). |
| **Bot samples** | Our model; the robotic control (the negative check that the judges work). |
| **Judges** | The lab's in-page behaviour checks, the stroke classifier per session, CreepJS, rebrowser, reCAPTCHA v3. |
| **Why** | Detectors in practice see sessions, and some signals only exist there: the rhythm of reading and scrolling, the order of acts. Several judges at once, because a bot is caught by its weakest layer [LIT: Iliou et al. 2021]. |
| **Result so far** | Model vs robotic control (6 + 6 runs):<br>- stroke classifier 0.26 vs 0.73;<br>- behaviour score 98 vs 0;<br>- reCAPTCHA 0.3 for both;<br>- rebrowser and CreepJS detect the tooling in both. |

### I2: drift within a session (planned)

Do people read and act differently later in a session, and does the model?
[LIT: Pozzana & Ferrara 2020: session-position features raised detection AUC
from about 0.83 to 0.97.]

### I3: consistency across modalities (planned)

Do one persona's typing, pointing and reading fit one person (e.g. a fast
typist who points slowly)? No published test exists [ATTEMPT].

## E2E level (designed)

| | |
|---|---|
| **Question** | Can the agent reach a goal on a site it has not seen, and stay undetected while doing so? |
| **Goals** | E1: read 20 posts. E2: collect information on a topic. E3: like 30 posts. |
| **Sites** | Our own test sites with different layouts (feed, forum, shop, form). Never real platforms. |
| **How the agent finds its way** | It reads the layout from the page (DOM or accessibility tree) [ATTEMPT]. Option to compare: an LLM decides *what* to do, our model decides *how* the hand moves [ATTEMPT]. |
| **Measures** | Goal success, time, cost, and detection at every level above. |
| **Why own sites** | We know the ground truth, and nothing touches real platforms (the Zurich r/changemyview case; Reddit's rules). |
