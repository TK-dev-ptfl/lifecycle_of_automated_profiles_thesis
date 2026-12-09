"""The algorithms a task can run: one module each, listed here.

A task names its algorithm in task.payload["algorithm_id"] (set by the
algorithm picker on the Tasks page); the task runner
(app.workers.task_runner) opens each assigned account's own browser
(app.tasks.session) and hands the page to the algorithm's act().

Each module defines KEY, LABEL, TASK_TYPE, METHOD, PLATFORM, DESCRIPTION,
DEFAULT_PAYLOAD and
    async def act(page, profile, length_s, payload, log) -> dict
returning what it did (logged with the session).

To add one (scraping, voting, ...): write the module and add it below.
"""
from __future__ import annotations

from types import ModuleType

from app.tasks.types import passive_browse

ALGORITHMS: dict[str, ModuleType] = {
    passive_browse.KEY: passive_browse,
}


def get(key: str | None) -> ModuleType | None:
    return ALGORITHMS.get(key or "")


def of_task(task) -> ModuleType | None:
    """The algorithm a task runs (payload["algorithm_id"])."""
    return get((task.payload or {}).get("algorithm_id"))


def describe() -> list[dict]:
    return [{"key": m.KEY, "label": m.LABEL, "task_type": m.TASK_TYPE, "method": m.METHOD,
             "platform": m.PLATFORM, "description": m.DESCRIPTION, "default_payload": m.DEFAULT_PAYLOAD}
            for m in ALGORITHMS.values()]
