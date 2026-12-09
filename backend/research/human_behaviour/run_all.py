"""Run every test of the research, unit to e2e, with one command.

    cd backend
    .venv/Scripts/python.exe -m research.human_behaviour.run_all
    .venv/Scripts/python.exe -m research.human_behaviour.run_all --quick       # fewer samples
    .venv/Scripts/python.exe -m research.human_behaviour.run_all --only U1,I1

Each stage runs on its own and reports one of:

    done     ran and produced a result
    skipped  needs data that is not here (named in the report)
    planned  designed in TESTS.md, not implemented yet
    error    crashed; the traceback is in the report

One stage failing never stops the others. Everything is seeded, so the same
data, code and seed give the same numbers. The report names the git commit,
the behaviour version and the seeds, and is written to
results/all_<date>.md; each stage also writes its own result file.
"""
from __future__ import annotations

import argparse
import io
import subprocess
import time
import traceback
from contextlib import redirect_stdout
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Callable

from app.behaviour.reference import BEHAVIOUR_VERSION

HERE = Path(__file__).resolve().parent
BACKEND = HERE.parents[1]
RESULTS = HERE / "results"


@dataclass
class Stage:
    id: str
    level: str
    title: str
    run: Callable[[argparse.Namespace], str] | None = None  # returns Markdown
    status: str = ""
    output: str = ""
    seconds: float = 0.0


class Skip(Exception):
    """Raised by a stage whose data is missing."""


# --- stages --------------------------------------------------------------------

def harness(args) -> str:
    """pytest of the harness and of the behaviour model, so a result is never
    reported from broken code."""
    proc = subprocess.run(
        [str(BACKEND / ".venv" / "Scripts" / "python.exe"), "-m", "pytest", "-q", "-p", "no:cacheprovider",
         "research/human_behaviour/tests", "tests/behaviour",
         "--deselect", "tests/behaviour/test_fingerprint_audit.py"],
        cwd=BACKEND, capture_output=True, text=True,
    )
    last = (proc.stdout.strip().splitlines() or ["(no output)"])[-1]
    if proc.returncode != 0:
        raise RuntimeError(f"tests failed: {last}\n\n{proc.stdout[-3000:]}")
    return f"pytest: {last}"


def calibration(args) -> str:
    from app.behaviour.evaluation import calibration as cal
    rows = cal.report()
    text = cal.as_markdown(rows)
    bad = [r for r in rows if not r.ok]
    if bad:
        raise RuntimeError(text)
    return text


def u1(args) -> str:
    from research.human_behaviour.data import sapimouse
    from research.human_behaviour.unit import u1_pointing
    if not sapimouse.available():
        raise Skip(f"SapiMouse missing at {sapimouse.ROOT} (download: bot_model/README.md)")
    n = 500 if args.quick else 1500
    text = u1_pointing.report(u1_pointing.run(n))
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f"u1_pointing_{date.today().isoformat()}_n{n}.md").write_text(text + "\n", encoding="utf-8")
    return text


def i1(args) -> str:
    """Aggregates the feed-lab runs recorded since the current behaviour
    version (runs are made with run_feed_reader.py; they open real browsers,
    so they are recorded separately, not launched from here)."""
    import sys
    sys.path.insert(0, str(BACKEND / "tests" / "behaviour" / "test_env"))
    import compare_runs  # noqa: E402
    buf = io.StringIO()
    with redirect_stdout(buf):
        compare_runs.print_aggregate(since=args.since)
    out = buf.getvalue().strip()
    if "runs" not in out:
        raise Skip("no feed-lab runs recorded since " + args.since)
    return "```\n" + out + "\n```"


def planned(args) -> str:  # placeholder, never called
    return ""


STAGES = [
    Stage("H", "harness", "Code checks (pytest)", harness),
    Stage("C", "unit", "Calibration against the literature (U1-U5 values)", calibration),
    Stage("U1", "unit", "Pointing vs people (SapiMouse 101-120)", u1),
    Stage("U2", "unit", "Click hold and pre-click pause"),
    Stage("U3", "unit", "Typing vs people (CMU, Aalto)"),
    Stage("U4", "unit", "Scrolling rhythm"),
    Stage("U5", "unit", "Reading dwell"),
    Stage("T1-T7", "task", "Task lab: same tasks for people and bots"),
    Stage("I1", "integration", "Feed-lab session: model vs control vs people", i1),
    Stage("I2", "integration", "Drift within a session"),
    Stage("I3", "integration", "Consistency across modalities"),
    Stage("E1-E3", "e2e", "Goals on own test sites, layout read by the agent"),
]


# --- runner ----------------------------------------------------------------------

def _commit() -> str:
    try:
        sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=BACKEND,
                             capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain"], cwd=BACKEND,
                               capture_output=True, text=True).stdout.strip()
        return sha + (" + uncommitted changes" if dirty else "")
    except Exception:
        return "unknown"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="fewer samples, for a fast check")
    ap.add_argument("--only", default="", help="comma-separated stage ids, e.g. U1,I1")
    ap.add_argument("--since", default="2026-12-02T00:00", help="I1: count feed-lab runs since this time")
    args = ap.parse_args()
    wanted = {s.strip() for s in args.only.split(",") if s.strip()}

    for stage in STAGES:
        if wanted and stage.id not in wanted:
            continue
        if stage.run is None:
            stage.status = "planned"
            print(f"[{stage.id:6}] planned   {stage.title}")
            continue
        start = time.time()
        try:
            stage.output = stage.run(args)
            stage.status = "done"
        except Skip as exc:
            stage.status, stage.output = "skipped", str(exc)
        except Exception:
            stage.status, stage.output = "error", traceback.format_exc()
        stage.seconds = time.time() - start
        print(f"[{stage.id:6}] {stage.status:9} {stage.title} ({stage.seconds:.0f}s)")

    ran = [s for s in STAGES if s.status]
    lines = [
        f"# All tests - {datetime.now().isoformat(timespec='minutes')}",
        "",
        f"Commit {_commit()}; behaviour {BEHAVIOUR_VERSION}; {'quick' if args.quick else 'full'} run. "
        "Seeds are fixed in each stage.",
        "",
        "| Stage | Level | Test | Status | Time |",
        "|---|---|---|---|---|",
        *[f"| {s.id} | {s.level} | {s.title} | {s.status} | {s.seconds:.0f}s |" for s in ran],
    ]
    for s in ran:
        if s.output:
            lines += ["", f"## {s.id}: {s.title} ({s.status})", "", s.output]
    RESULTS.mkdir(exist_ok=True)
    out = RESULTS / f"all_{datetime.now().strftime('%Y-%m-%d_%H%M')}{'_quick' if args.quick else ''}.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nreport: {out}")


if __name__ == "__main__":
    main()
