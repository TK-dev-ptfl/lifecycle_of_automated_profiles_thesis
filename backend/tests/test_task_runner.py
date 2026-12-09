"""Tasks executed on accounts, and the monitoring record - without a browser."""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import delete

from app.constants import REDDIT_PLATFORM_ID, REDDIT_PLATFORM_NAME
from app.database import AsyncSessionLocal
from app.models import Bot, Log, Task
from app.models.bot import BotState, BotStatus
from app.models.task import TaskStatus, TaskType
from app.monitoring import account_state, health_checker
from app.tasks import schedule, session


# --- what the account's page shows ---------------------------------------------------

def test_a_logged_in_page_is_active():
    assert account_state.classify("Home Popular", login_button=False, user_menu=True).state == "active"


def test_block_and_challenge_pages_win_over_login_markers():
    v = account_state.classify("You've been blocked by network security.", login_button=True, user_menu=False)
    assert v.state == "network_block"
    v = account_state.classify("Prove your humanity", login_button=False, user_menu=True)
    assert v.state == "extra_verification"


def test_a_lost_session_is_logged_out_and_nothing_found_is_unknown_not_a_guess():
    assert account_state.classify("Log In", login_button=True, user_menu=False).state == "logged_out"
    assert account_state.classify("", login_button=False, user_menu=False,
                                  url="https://www.reddit.com/login/").state == "logged_out"
    assert account_state.classify("new", login_button=False, user_menu=False).state == "unknown"


def test_every_barrier_has_a_detection_layer():
    for state, (_meaning, layer, stops) in account_state.STATES.items():
        if stops:
            assert layer, state


# --- fixtures ------------------------------------------------------------------------

@pytest.fixture(autouse=True)
async def clean():
    async with AsyncSessionLocal() as db:
        await db.execute(delete(Log))
        await db.execute(delete(Bot).where(Bot.platform_name == REDDIT_PLATFORM_NAME))
        await db.execute(delete(Task))
        await db.commit()
    yield


async def _account(name: str) -> uuid.UUID:
    async with AsyncSessionLocal() as db:
        bot = Bot(name=name, platform_id=REDDIT_PLATFORM_ID, platform_name=REDDIT_PLATFORM_NAME,
                  parameters={"browser": {"fingerprint": {"timezone": "America/New_York"}}})
        db.add(bot)
        await db.commit()
        return bot.id


async def _task(status=TaskStatus.running, algorithm="passive_browse", bots=()) -> uuid.UUID:
    async with AsyncSessionLocal() as db:
        task = Task(name="warm-up", platform_id=REDDIT_PLATFORM_ID, type=TaskType.warmup, status=status,
                    payload={"algorithm_id": algorithm}, schedule={"days": 7, "max_session_min": 20})
        db.add(task)
        await db.flush()
        for b in bots:
            (await db.get(Bot, b)).task_id = task.id
        await db.commit()
        return task.id


# --- plans ---------------------------------------------------------------------------

async def test_a_plan_is_irregular_capped_and_reproducible_from_its_seed():
    bot_id, task_id = await _account("planned"), None
    task_id = await _task(bots=[bot_id])
    async with AsyncSessionLocal() as db:
        bot, task = await db.get(Bot, bot_id), await db.get(Task, task_id)
        start = datetime(2026, 12, 7, 12, tzinfo=timezone.utc)
        a = schedule.make_plan(bot, task, start, seed=7)
        b = schedule.make_plan(bot, task, start, seed=7)
    assert a == b and len(a["sessions"]) >= 2
    assert all(s["length_s"] <= 20 * 60 for s in a["sessions"])
    starts = [datetime.fromisoformat(s["start"]) for s in a["sessions"]]
    gaps = [(y - x).total_seconds() for x, y in zip(starts, starts[1:])]
    assert len(set(round(g) for g in gaps)) == len(gaps)   # no fixed timer


def test_due_runs_the_current_session_and_reports_late_ones_missed():
    at = datetime.now(timezone.utc)
    plan = {"sessions": [
        {"n": 1, "start": (at - timedelta(hours=3)).isoformat(), "length_s": 60, "status": "planned"},
        {"n": 2, "start": (at - timedelta(minutes=2)).isoformat(), "length_s": 60, "status": "planned"},
        {"n": 3, "start": (at + timedelta(hours=2)).isoformat(), "length_s": 60, "status": "planned"},
    ]}
    run, missed = schedule.due(plan, at)
    assert run["n"] == 2 and [m["n"] for m in missed] == [1]


# --- the runner ----------------------------------------------------------------------

async def _runner_with_fake_sessions(monkeypatch):
    from app.workers.task_runner import TaskRunner
    ran = []

    async def fake(bot_id, task_id, *, n, length_s, reason="scheduled"):
        ran.append((bot_id, n))
        async with AsyncSessionLocal() as db:
            schedule.mark(await db.get(Bot, bot_id), n, status="done")
            await db.commit()
        return {"status": "done"}

    monkeypatch.setattr(session, "run_session", fake)
    return TaskRunner(), ran


async def _make_due(bot_id, task_id):
    async with AsyncSessionLocal() as db:
        bot, task = await db.get(Bot, bot_id), await db.get(Task, task_id)
        plan = schedule.make_plan(bot, task, datetime.now(timezone.utc), seed=1)
        plan["sessions"] = [{"n": 1, "start": (datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat(),
                             "length_s": 90, "status": "planned"}]
        schedule.save_plan(bot, plan)
        await db.commit()


async def test_a_running_task_runs_each_due_session_once(monkeypatch):
    bot_id = await _account("runner")
    task_id = await _task(bots=[bot_id])
    await _make_due(bot_id, task_id)
    runner, ran = await _runner_with_fake_sessions(monkeypatch)
    await runner.run_once()
    await runner.run_once()
    assert ran == [(bot_id, 1)]


async def test_a_paused_task_or_a_blocked_account_runs_nothing(monkeypatch):
    paused_bot, blocked_bot = await _account("paused"), await _account("blocked")
    paused = await _task(status=TaskStatus.paused, bots=[paused_bot])
    running = await _task(bots=[blocked_bot])
    await _make_due(paused_bot, paused)
    await _make_due(blocked_bot, running)
    async with AsyncSessionLocal() as db:
        bot = await db.get(Bot, blocked_bot)
        health_checker.set_state(db, bot, "suspended", source="manual", reason="test")
        await db.commit()
    runner, ran = await _runner_with_fake_sessions(monkeypatch)
    await runner.run_once()
    assert ran == []


async def test_a_new_assignment_gets_a_logged_plan(monkeypatch):
    bot_id = await _account("fresh")
    await _task(bots=[bot_id])
    runner, _ran = await _runner_with_fake_sessions(monkeypatch)
    await runner.run_once()
    async with AsyncSessionLocal() as db:
        bot = await db.get(Bot, bot_id)
        assert schedule.plan_of(bot)["sessions"]
        logs = (await db.execute(Log.__table__.select().where(Log.bot_id == bot_id))).all()
    assert any("planned" in row.message for row in logs)


# --- the record ----------------------------------------------------------------------

async def test_a_barrier_flags_the_bot_in_the_fleet():
    bot_id = await _account("flagged")
    async with AsyncSessionLocal() as db:
        bot = await db.get(Bot, bot_id)
        assert health_checker.set_state(db, bot, "network_block", source="auto", reason="block page")
        assert not health_checker.set_state(db, bot, "network_block", source="auto", reason="again")
        await db.commit()
        assert bot.state == BotState.blocked and bot.status == BotStatus.banned and not bot.is_healthy


async def test_a_status_check_by_hand_shows_in_monitoring_and_the_export(client, auth_headers, db_session):
    bot = Bot(name="checked", platform_id=REDDIT_PLATFORM_ID, platform_name=REDDIT_PLATFORM_NAME)
    db_session.add(bot)
    await db_session.commit()
    bot_id = bot.id
    r = await client.post(f"/api/bots/{bot_id}/status-check", headers=auth_headers,
                          json={"state": "shadowbanned", "karma": 1, "note": "profile missing when logged out"})
    assert r.status_code == 200, r.text
    data = (await client.get("/api/monitoring/runs", headers=auth_headers)).json()
    acc = next(a for a in data["accounts"] if a["bot_id"] == str(bot_id))
    assert acc["state"] == "shadowbanned" and acc["barrier_at"] and acc["last_check_at"]
    csv_text = (await client.get("/api/monitoring/runs.csv", headers=auth_headers)).text
    assert "checked" in csv_text and "shadowbanned" in csv_text

    bad = await client.post(f"/api/bots/{bot_id}/status-check", headers=auth_headers, json={"state": "fine"})
    assert bad.status_code == 422


async def test_tasks_list_their_algorithms(client, auth_headers):
    algos = (await client.get("/api/tasks/algorithms", headers=auth_headers)).json()
    assert [a["key"] for a in algos] == ["passive_browse"]


# --- an existing account added by hand -------------------------------------------------

async def test_an_existing_account_is_added_once_per_persona_with_its_real_age(client, auth_headers):
    from app.models import Identity
    async with AsyncSessionLocal() as db:
        ident = Identity(display_name="Existing Person", username=f"existing_{uuid.uuid4().hex[:6]}",
                         password_hash="x", location="US", age=30)
        db.add(ident)
        await db.commit()
        ident_id = ident.id

    body = {"identity_id": str(ident_id), "username": "u/old_account", "password": "pw",
            "reddit_created": "2024-03-01", "note": "made by hand in 2024"}
    r = await client.post("/api/pipelines/reddit/manual/existing", headers=auth_headers, json=body)
    assert r.status_code == 201, r.text
    assert r.json()["username"] == "old_account"

    again = await client.post("/api/pipelines/reddit/manual/existing", headers=auth_headers, json=body)
    assert again.status_code == 409

    async with AsyncSessionLocal() as db:
        bot = await db.get(Bot, uuid.UUID(r.json()["bot_id"]))
        assert bot.identity_id == ident_id and bot.platform_name == REDDIT_PLATFORM_NAME
        assert schedule.account_created(bot) == datetime(2024, 3, 1, tzinfo=timezone.utc)
