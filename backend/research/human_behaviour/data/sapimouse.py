"""SapiMouse (Antal et al.): 120 people moving and clicking a mouse in a
browser task. Human reference for pointing (U1).

The files are not copied here: they already sit where the classifier's
training script expects them (tests/behaviour/test_env/bot_model/data, see its
README for the download). Only users 101-120 are used for evaluation, because
the classifier was trained on users 1-100 - testing on people it has seen
would flatter the human side.
"""
from __future__ import annotations

import csv
import glob
from pathlib import Path

from app.behaviour.evaluation.mouse_features import strokes

ROOT = Path(__file__).resolve().parents[3] / "tests" / "behaviour" / "test_env" / "bot_model" / "data" / "sapimouse" / "sapimouse"
HELD_OUT_USERS = range(101, 121)


def available() -> bool:
    return ROOT.is_dir()


def held_out_strokes(per_session: int = 60) -> list[tuple[int, list[tuple[float, float, float]]]]:
    """(user, stroke) for held-out users; a stroke is (t_ms, x, y) samples,
    cut the same way the classifier cuts every input (mouse_features.strokes)."""
    out = []
    for user in HELD_OUT_USERS:
        for path in sorted(glob.glob(str(ROOT / f"user{user}" / "*.csv"))):
            moves = []
            with open(path, newline="", encoding="utf-8") as fh:
                for row in csv.DictReader(fh):
                    if row.get("state") == "Move":
                        moves.append((float(row["client timestamp"]), float(row["x"]), float(row["y"])))
            for stroke in strokes(moves)[:per_session]:
                out.append((user, stroke))
    return out
