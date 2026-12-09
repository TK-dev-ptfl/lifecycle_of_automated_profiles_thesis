"""Executes running tasks: each assigned account runs the task's algorithm
at the times its own plan says (app.tasks.schedule).

Once a minute: for every task with status `running` and a known algorithm
(task.payload["algorithm_id"], app.tasks.types), each assigned account gets a
plan if it has none, missed starts are logged, and the first session that is
due runs (app.tasks.session). One session at a time: each opens a visible
browser window on this machine.

An account whose lifecycle state stops tasks (a barrier: suspended,
shadowbanned, blocked, ...) runs nothing more. Pausing or stopping the task
stops new sessions; the plan is kept.

Started with the app: it does nothing until a task is set to running, which is
the explicit decision to let accounts act.
"""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.database import AsyncSessionLocal
from app.models import Task
from app.models.log import LogCategory, LogLevel
from app.models.task import TaskStatus
from app.monitoring import account_state, health_checker
from app.tasks import schedule, session, types
from app.workers.base import LoopWorker


class TaskRunner(LoopWorker):
    name = "task-runner"
    interval_s = 60.0

    def __init__(self) -> None:
        super().__init__()
        self.sessions_run = 0
        self.sessions_missed = 0

    def extra_status(self) -> dict:
        return {"sessions_run": self.sessions_run, "sessions_missed": self.sessions_missed,
                "current_session": session.current()}

    async def run_once(self) -> None:
        if session.busy():
            return
        at = schedule._aware(None)
        todo = None
        async with AsyncSessionLocal() as db:
            tasks = (await db.execute(
                select(Task).where(Task.status == TaskStatus.running).options(selectinload(Task.bots))
            )).scalars().all()
            for task in tasks:
                if types.of_task(task) is None:
                    continue
                for bot in task.bots:
                    state = health_checker.lifecycle_of(bot).get("state", "created")
                    if account_state.ends_task(state):
                        continue
                    plan, new = schedule.ensure_plan(bot, task, at)
                    if new:
                        health_checker.record(
                            db, bot.id, f"task '{task.name}': {len(plan['sessions'])} session(s) planned "
                                        f"in {plan['timezone']}",
                            category=LogCategory.system, task_id=task.id,
                            data={"event": "plan", "seed": plan["seed"], "sessions": plan["sessions"]})
                    run, missed = schedule.due(plan, at)
                    for s in missed:
                        schedule.mark(bot, s["n"], status="missed")
                        health_checker.record(
                            db, bot.id, f"session {s['n']} missed (planned {s['start']})",
                            category=LogCategory.system, level=LogLevel.warn, task_id=task.id,
                            data={"event": "session", "session": s["n"], "status": "missed",
                                  "planned": s["start"]})
                        self.sessions_missed += 1
                    if run is not None and todo is None:
                        todo = (bot.id, bot.name, task.id, run)
            await db.commit()
        if todo is None:
            return
        bot_id, name, task_id, run = todo
        self.log(f"u/{name}: session {run['n']} ({run['length_s'] / 60:.0f} min)")
        result = await session.run_session(bot_id, task_id, n=run["n"], length_s=run["length_s"])
        self.sessions_run += 1
        self.log(f"u/{name}: session {run['n']} -> {result.get('status')}")


task_runner = TaskRunner()
