"""When each account runs its task: a plan per account, from its persona.

A task's schedule (task.schedule) says how:

    {"mode": "persona_rhythm", "days": 7, "max_session_min": 20}

persona_rhythm: session starts drawn from the persona's own rhythm
(behaviour.schedule: daily rhythm in its timezone, bursty lognormal gaps,
ramp-up with account age). Every account assigned to the task gets its own
plan, so no two accounts go online on a shared clock. The plan is stored on
the bot (parameters["task_plan"]) with its seed, so it can be regenerated.
"""
from __future__ import annotations

import copy
import random
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional

from app.behaviour.schedule import plan_sessions, rhythm_for
from app.models import Bot, Task

DEFAULT_DAYS = 7
DEFAULT_MAX_SESSION_MIN = 20.0
# A start missed by more than this (the backend was off) is not run late:
# at another hour it would be a session where the rhythm has none.
LATE_LIMIT = timedelta(minutes=30)


def _aware(value: Optional[datetime]) -> datetime:
    if value is None:
        return datetime.now(timezone.utc)
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


def timezone_of(bot: Bot) -> str:
    browser = (bot.parameters or {}).get("browser") or {}
    return ((browser.get("fingerprint") or {}).get("timezone")
            or (browser.get("proxy_exit") or {}).get("timezone") or "UTC")


def account_created(bot: Bot) -> datetime:
    """The account's real age: the date it was made on Reddit when it was
    added by hand (parameters["origin"]["reddit_created"]), else when the row
    was created."""
    made = ((bot.parameters or {}).get("origin") or {}).get("reddit_created")
    if made:
        return datetime.fromisoformat(made).replace(tzinfo=timezone.utc)
    return _aware(bot.created_at)


def plan_of(bot: Bot) -> dict:
    # A deep copy: sessions are edited, and an in-place edit of the stored
    # JSON would leave SQLAlchemy seeing no change.
    return copy.deepcopy((bot.parameters or {}).get("task_plan") or {})


def save_plan(bot: Bot, plan: dict) -> None:
    bot.parameters = {**(bot.parameters or {}), "task_plan": plan}


def make_plan(bot: Bot, task: Task, start: datetime, seed: Optional[int] = None) -> dict:
    sched = task.schedule or {}
    days = float(sched.get("days", DEFAULT_DAYS))
    cap_s = 60.0 * float(sched.get("max_session_min", DEFAULT_MAX_SESSION_MIN))
    seed = secrets.randbits(32) if seed is None else seed
    rhythm = rhythm_for(str(bot.identity_id or bot.id), timezone_of(bot))
    planned = plan_sessions(rhythm, start, start + timedelta(days=days),
                            account_created=account_created(bot), rng=random.Random(seed))
    return {
        "task_id": str(task.id), "seed": seed, "timezone": rhythm.timezone,
        "created": start.isoformat(),
        "sessions": [{"n": i + 1, "start": s.start.isoformat(), "length_s": round(min(s.length_s, cap_s), 1),
                      "status": "planned"} for i, s in enumerate(planned)],
    }


def ensure_plan(bot: Bot, task: Task, at: datetime) -> tuple[dict, bool]:
    """The bot's plan for this task, made now if it has none (or one for
    another task). Returns (plan, newly_made)."""
    plan = plan_of(bot)
    if plan.get("task_id") == str(task.id):
        return plan, False
    plan = make_plan(bot, task, at)
    save_plan(bot, plan)
    return plan, True


def due(plan: dict, at: datetime) -> tuple[Optional[dict], list[dict]]:
    """(the session to run now, the sessions missed)."""
    run, missed = None, []
    for s in plan.get("sessions", []):
        if s["status"] != "planned":
            continue
        start = datetime.fromisoformat(s["start"])
        if start > at:
            break
        if at - start > LATE_LIMIT:
            missed.append(s)
        elif run is None:
            run = s
    return run, missed


def mark(bot: Bot, n: int, **fields) -> None:
    plan = plan_of(bot)
    for s in plan.get("sessions", []):
        if s["n"] == n:
            s.update(fields)
    save_plan(bot, plan)
