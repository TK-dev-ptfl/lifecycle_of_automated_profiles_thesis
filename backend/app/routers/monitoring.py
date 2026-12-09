"""Monitoring: how the Reddit accounts ran their tasks, and when each got
blocked or shadowbanned. Read-only - it observes the logs the task runner and
the status checks write (app.monitoring.health_checker)."""
from __future__ import annotations

import csv
import io
from datetime import timezone

from fastapi import APIRouter, Depends
from fastapi.responses import PlainTextResponse
from sqlalchemy import select

from app.auth.utils import get_current_user
from app.constants import REDDIT_PLATFORM_NAME
from app.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Bot, Log, Task
from app.monitoring import account_state, health_checker
from app.tasks import schedule
from app.workers.task_runner import task_runner

router = APIRouter(prefix="/api/monitoring", tags=["monitoring"])


def _iso(dt) -> str | None:
    if dt is None:
        return None
    return (dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)).isoformat()


async def _load(db: AsyncSession):
    bots = list((await db.execute(select(Bot).where(Bot.platform_name == REDDIT_PLATFORM_NAME)
                                  .order_by(Bot.created_at))).scalars())
    ids = [b.id for b in bots]
    logs = list((await db.execute(select(Log).where(Log.bot_id.in_(ids))
                                  .order_by(Log.created_at))).scalars()) if ids else []
    tasks = {t.id: t for t in (await db.execute(select(Task))).scalars()}
    return bots, logs, tasks


@router.get("/runs")
async def runs(limit: int = 300, db: AsyncSession = Depends(get_db), _: str = Depends(get_current_user)):
    bots, logs, tasks = await _load(db)
    names = {b.id: b.name for b in bots}
    accounts = []
    for b in bots:
        life = health_checker.lifecycle_of(b)
        state = life.get("state", "created")
        sessions = schedule.plan_of(b).get("sessions", [])
        count = lambda st: sum(1 for s in sessions if s["status"] == st)  # noqa: E731
        upcoming = [s for s in sessions if s["status"] == "planned"]
        mine = [l for l in logs if l.bot_id == b.id]
        barrier = next((l for l in mine if (l.metadata_ or {}).get("event") == "state"
                        and account_state.ends_task((l.metadata_ or {}).get("state", ""))), None)
        checks = [l for l in mine if (l.metadata_ or {}).get("event") == "check"]
        task = tasks.get(b.task_id)
        accounts.append({
            "bot_id": str(b.id), "name": b.name, "created_at": _iso(b.created_at),
            "task": task.name if task else None, "task_status": task.status.value if task else None,
            "state": state, "since": life.get("since"), "layer": account_state.layer_of(state),
            "sessions": {"planned": len(sessions), "done": count("done"), "missed": count("missed"),
                         "skipped": count("skipped"), "failed": count("failed")},
            "next_session": upcoming[0]["start"] if upcoming and not account_state.ends_task(state) else None,
            "barrier_at": _iso(barrier.created_at) if barrier else None,
            "barrier": barrier.message if barrier else None,
            "last_check_at": _iso(checks[-1].created_at) if checks else None,
        })
    events = [{"id": str(l.id), "at": _iso(l.created_at), "account": names.get(l.bot_id),
               "level": l.level.value, "category": l.category.value, "message": l.message,
               "evidence": (l.metadata_ or {}).get("evidence")}
              for l in reversed(logs[-limit:])]
    return {"accounts": accounts, "events": events, "current_session": task_runner.status().get("current_session")}


@router.get("/runs.csv", response_class=PlainTextResponse)
async def runs_csv(db: AsyncSession = Depends(get_db), _: str = Depends(get_current_user)):
    """Every logged event of every Reddit account: the raw data for the thesis."""
    bots, logs, tasks = await _load(db)
    names = {b.id: b.name for b in bots}
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["time_utc", "account", "task", "level", "category", "event", "state", "message", "evidence"])
    for l in logs:
        meta = l.metadata_ or {}
        task = tasks.get(l.task_id)
        w.writerow([_iso(l.created_at), names.get(l.bot_id), task.name if task else "", l.level.value,
                    l.category.value, meta.get("event", ""), meta.get("state", ""), l.message,
                    meta.get("evidence", "")])
    return out.getvalue()
