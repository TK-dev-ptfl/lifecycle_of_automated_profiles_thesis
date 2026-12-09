"""U1: does one pointing movement look like a hand's?

Design (TESTS.md, U1):
  - Human reference: SapiMouse users 101-120 (never seen by the detector).
  - Paired: every generator draws a movement between the *same* start and end
    points as each human stroke, so geometry is controlled.
  - Judge: the stroke classifier (random forest on 23 kinematic features,
    trained on SapiMouse 1-100, Iliou et al. humans and bots, and BeCAPTCHA
    Method 1 synthetics). It has never seen windmouse or any of our attempts.
  - Measures per generator: mean bot probability, share judged human
    (p < 0.5), AUC against the humans with a bootstrap 95% interval, and three
    kinematic features next to the human medians.

Run:  .venv/Scripts/python.exe -m research.human_behaviour.unit.u1_pointing
Writes research/human_behaviour/results/u1_pointing_<date>_n<strokes>.md
"""
from __future__ import annotations

import argparse
import random
import statistics
from datetime import date
from pathlib import Path

from app.behaviour.evaluation.mouse_features import FEATURE_NAMES, features
from app.behaviour.evaluation.mouse_model import MODEL_PATH, _load, stroke_probability
from app.behaviour.reference import BEHAVIOUR_VERSION
from research.human_behaviour import stats
from research.human_behaviour.baselines.pointing import GENERATORS, ORIGIN, generate
from research.human_behaviour.data import sapimouse

RESULTS = Path(__file__).resolve().parents[1] / "results"
SHOWN = ("peak_position", "straightness", "end_speed_ratio")


def run(max_strokes: int = 1500, seed: int = 20261204) -> dict:
    model = _load(str(MODEL_PATH))
    rng = random.Random(seed)
    human = sapimouse.held_out_strokes()
    rng.shuffle(human)
    human = human[:max_strokes]

    scores: dict[str, list[float]] = {"human": []}
    feats: dict[str, list[list[float]]] = {"human": []}
    for _, stroke in human:
        v = features(stroke)
        if v is None:
            continue
        scores["human"].append(stroke_probability(v, model))
        feats["human"].append(v)
        start, end = (stroke[0][1], stroke[0][2]), (stroke[-1][1], stroke[-1][2])
        for name in GENERATORS:
            g = features(generate(name, start, end, rng))
            if g is None:
                continue
            scores.setdefault(name, []).append(stroke_probability(g, model))
            feats.setdefault(name, []).append(g)
    return {"scores": scores, "features": feats, "n_human": len(scores["human"]), "seed": seed}


def report(result: dict) -> str:
    scores, feats = result["scores"], result["features"]
    idx = {n: FEATURE_NAMES.index(n) for n in SHOWN}
    lines = [
        f"# U1 pointing - {date.today().isoformat()}",
        "",
        f"Behaviour version {BEHAVIOUR_VERSION}; seed {result['seed']}; "
        f"{result['n_human']} human strokes (SapiMouse users 101-120), each paired with one "
        "stroke per generator between the same two points. Judge: stroke classifier "
        "(`app/behaviour/evaluation/mouse_model.json`).",
        "",
        "| Generator | Origin | n | Mean bot p | Judged human | AUC vs humans [95% CI] | "
        + " | ".join(SHOWN) + " |",
        "|---|---|---|---|---|---|" + "---|" * len(SHOWN),
    ]
    h = scores["human"]

    def kin(name: str) -> str:
        return " | ".join(stats.fmt(statistics.median(v[idx[f]] for v in feats[name])) for f in SHOWN)

    lines.append(f"| human | SapiMouse 101-120 | {len(h)} | {statistics.fmean(h):.3f} | "
                 f"{sum(p < 0.5 for p in h) / len(h):.0%} | 0.5 (reference) | {kin('human')} |")
    for name in GENERATORS:
        s = scores.get(name, [])
        if not s:
            continue
        lo, hi = stats.bootstrap_ci(h, s)
        lines.append(
            f"| {name} | {ORIGIN[name]} | {len(s)} | {statistics.fmean(s):.3f} | "
            f"{sum(p < 0.5 for p in s) / len(s):.0%} | {stats.auc(h, s):.3f} [{lo:.3f}-{hi:.3f}] | {kin(name)} |"
        )
    lines += [
        "",
        "AUC 0.5 = the classifier cannot tell the generator from these humans; 1.0 = it always can.",
        "Kinematic columns are medians of the classifier's own features (resampled to 16 ms).",
    ]
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-strokes", type=int, default=1500)
    args = ap.parse_args()
    if not sapimouse.available():
        raise SystemExit(f"SapiMouse not found at {sapimouse.ROOT} - see bot_model/README.md")
    text = report(run(args.max_strokes))
    RESULTS.mkdir(exist_ok=True)
    out = RESULTS / f"u1_pointing_{date.today().isoformat()}_n{args.max_strokes}.md"
    out.write_text(text + "\n", encoding="utf-8")
    print(text)
    print(f"\nwritten to {out}")


if __name__ == "__main__":
    main()
