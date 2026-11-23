# Human-like behaviour: research, model, measurement

Everything about how the bots behave like people, and how we know they do, is in this folder.
The code is in [`backend/app/behaviour/`](../../backend/app/behaviour/) and its tests are in
[`backend/tests/behaviour/`](../../backend/tests/behaviour/).

| File | What it is | Use it when |
|---|---|---|
| [literature-review.md](literature-review.md) | **Step 1–2.** A systematic review protocol (PRISMA 2020 / Kitchenham / Wohlin) and a seven-layer taxonomy of how human and bot behaviour differ, with human reference values, datasets, gaps, and the citations still to verify | Writing chapter 2, choosing values, checking a citation |
| [notes/](notes/) | The research notes behind the review, one per layer (01 protocol … 07 Reddit enforcement), each with a verification tag on every source | Checking where a claim in the review comes from |
| [FEATURES.md](FEATURES.md) | **Step 3.** Every behaviour feature, mapped to its literature claim, the code, the reference values, and the test; the calibration snapshot; what we still have to measure ourselves | Writing chapter 3.7, changing the model, planning Social Lab measurements |
| [TEST_ENVIRONMENT.md](TEST_ENVIRONMENT.md) | The feed lab: how human-likeness is measured against detectors (our mouse classifier, CreepJS, rebrowser), why that is valid, the protocol for thesis numbers | Running and reporting H6 and any behaviour comparison |

## How the pieces connect

```
literature-review.md ──► reference.py (every value, with source and basis)
                              │
                              ▼
           primitives/ · profile.py · executor.py · schedule.py   (the model)
                              │
          ┌───────────────────┴───────────────────┐
          ▼                                       ▼
 evaluation/calibration.py               feed lab + detectors
 does it match the papers?               does it look human to detectors?
 (FEATURES.md snapshot)                  (TEST_ENVIRONMENT.md)
          │                                       │
          └──────────► Social Lab measurements ◄──┘
                 replace assumptions, provide the human baseline
                 (evaluation/timing_stats.py runs on both)
```

Commands, from `backend/`:

```bash
.venv/Scripts/python.exe -m pytest tests/behaviour -q                 # all behaviour tests
.venv/Scripts/python.exe -m app.behaviour.evaluation.calibration      # calibration table
```
