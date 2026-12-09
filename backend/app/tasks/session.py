"""One task session of one account: open its own browser, act, leave.

The browser is the one the account was created in (app.pipelines.reddit
.manual): the persona's fingerprint, persistent profile and its own proxy,
with a visible window, never headless. The persona check runs first.

What the account's own page shows is observed on arrival and before leaving
(monitoring.account_state), with a screenshot each time, and logged. A state
other than `active` stops the account's task: the record is of when the first
barrier came, not an attempt to get past it.

The session does not start, and logs why, rather than change what the site
sees: when the account's own proxy is down (no move to a new IP), or the
persona check finds a critical mismatch.
"""
from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from uuid import UUID

from app.behaviour import fingerprint_audit
from app.behaviour.profile import derive_for
from app.behaviour.reference import BEHAVIOUR_VERSION
from app.database import AsyncSessionLocal
from app.models import Bot, Identity, Task
from app.models.bot import BotState, BotStatus
from app.models.log import LogCategory, LogLevel
from app.monitoring import account_state, health_checker
from app.pipelines.reddit import manual
from app.tasks import schedule, types

BACKEND = Path(__file__).resolve().parents[2]
EVIDENCE_DIR = BACKEND / "account_evidence"

_lock = asyncio.Lock()
_current: Optional[dict] = None


def current() -> Optional[dict]:
    """The session in progress, for the dashboard."""
    return dict(_current) if _current else None


def busy() -> bool:
    return _lock.locked()


class Skip(Exception):
    """The session did not start, for a reason that is not a failure."""


async def _write(fn) -> None:
    async with AsyncSessionLocal() as db:
        await fn(db)
        await db.commit()


async def _observe(page, bot: Bot, task_id: UUID, tag: str) -> account_state.PageView:
    try:
        await page.wait_for_load_state("domcontentloaded", timeout=20_000)
    except Exception:
        pass
    text = ""
    try:
        text = await page.evaluate(account_state.PAGE_TEXT_JS)
    except Exception:
        pass

    async def visible(selector: str) -> bool:
        try:
            loc = page.locator(selector).first
            return await loc.count() > 0 and await loc.is_visible()
        except Exception:
            return False

    view = account_state.classify(text, login_button=await visible(account_state.LOGIN_BUTTON),
                                  user_menu=await visible(account_state.USER_MENU), url=page.url)
    shot = EVIDENCE_DIR / bot.name / f"{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}_{tag}.png"
    try:
        shot.parent.mkdir(parents=True, exist_ok=True)
        await page.screenshot(path=str(shot))
        evidence = str(shot.relative_to(BACKEND))
    except Exception as exc:  # noqa: BLE001
        evidence = f"screenshot failed: {exc}"
    data = {**view.as_dict(), "event": "observe", "tag": tag, "evidence": evidence}

    async def save(db):
        row = await db.get(Bot, bot.id)
        health_checker.record(db, bot.id, f"{tag}: page shows {view.state} ({view.matched})",
                              category=LogCategory.detection, task_id=task_id, data=data)
        health_checker.set_state(db, row, view.state, source="auto",
                                 reason=f"seen on {tag}: {view.matched}", task_id=task_id, data=data)
    async def unknown(db):
        # Not a state change: the screenshot says what was there.
        health_checker.record(db, bot.id, f"{tag}: page matched no known state ({view.matched})",
                              category=LogCategory.detection, level=LogLevel.warn, task_id=task_id, data=data)

    await _write(save if view.state != "unknown" else unknown)
    return view


async def run_session(bot_id: UUID, task_id: UUID, *, n: Optional[int], length_s: float,
                      reason: str = "scheduled") -> dict:
    """One session; returns what it did. One at a time across the fleet: one
    visible window, and no two accounts online in step."""
    global _current
    if _lock.locked():
        raise RuntimeError("another session is running")
    async with _lock:
        async with AsyncSessionLocal() as db:
            bot = await db.get(Bot, bot_id)
            task = await db.get(Task, task_id)
            identity = await db.get(Identity, bot.identity_id) if bot and bot.identity_id else None
        if bot is None or task is None:
            raise RuntimeError("account or task not found")
        algorithm = types.of_task(task)
        _current = {"bot_id": str(bot.id), "name": bot.name, "task": task.name, "session": n,
                    "reason": reason, "length_s": length_s, "phase": "starting",
                    "started_at": datetime.now(timezone.utc).isoformat()}
        logs: list[str] = []

        def log(message: str) -> None:
            logs.append(f"{datetime.now(timezone.utc).strftime('%H:%M:%S')} {message}")
            del logs[:-200]
            if _current is not None:
                _current["last"] = message

        async def set_running(db):
            row = await db.get(Bot, bot.id)
            row.status, row.state = BotStatus.running, BotState.in_task
            row.last_active = datetime.now(timezone.utc)
        await _write(set_running)

        result = {"event": "session", "session": n, "reason": reason, "task": task.name,
                  "algorithm": getattr(algorithm, "KEY", None),
                  "behaviour_version": BEHAVIOUR_VERSION, "planned_length_s": length_s}
        try:
            if algorithm is None:
                raise Skip(f"task has no known algorithm ({(task.payload or {}).get('algorithm_id')!r})")
            if identity is None:
                raise Skip("account has no persona to open its browser with")
            result.update(await _drive(bot, identity, task, algorithm, length_s, log))
            status = "done"
        except Skip as exc:
            result.update(outcome="skipped", why=str(exc))
            status = "skipped"
        except Exception as exc:  # noqa: BLE001 - logged, the runner goes on
            result.update(outcome="failed", why=f"{type(exc).__name__}: {exc}")
            status = "failed"
        finally:
            _current = None
        result["status"] = status
        result["log_tail"] = logs[-20:]
        label = f"session {n}" if n else "session (started by hand)"
        if status == "done":
            text = (f"{label} done: {result.get('items_read', 0)} post(s) read in "
                    f"{result.get('elapsed_s', 0):.0f}s" if "items_read" in result
                    else f"{label} done: {result.get('outcome', '')}")
            category, level = LogCategory.action, LogLevel.info
        else:
            text, category = f"{label} {status}: {result.get('why')}", LogCategory.system
            level = LogLevel.warn if status == "skipped" else LogLevel.error

        async def finish(db):
            row = await db.get(Bot, bot.id)
            health_checker.record(db, bot.id, text, category=category, level=level, task_id=task.id, data=result)
            if n:
                schedule.mark(row, n, status=status, ran_at=datetime.now(timezone.utc).isoformat())
            if row.status == BotStatus.running:
                row.status = BotStatus.stopped
        await _write(finish)
        return result


async def _drive(bot: Bot, identity: Identity, task: Task, algorithm, length_s: float, log) -> dict:
    from playwright.async_api import async_playwright
    from app.utilities.runtime import browser_launch_blocked_reason

    blocked = browser_launch_blocked_reason()
    if blocked:
        raise Skip(f"cannot run a browser here: {blocked}")

    _current["phase"] = "proxy"
    try:
        proxy = manual.pin_place(await manual.choose_proxy(identity, bot, None, log=log), bot)
    except manual.ManualSignupError as exc:
        raise Skip(f"no proxy: {exc}") from exc
    if bot.proxy_id is not None and proxy.proxy_id != bot.proxy_id:
        raise Skip("the account's own proxy is down; not moving the account to a new IP")

    fp = manual.fingerprint_of(identity, proxy, bot)
    manual.check_same_browser(bot, fp)
    payload = {**algorithm.DEFAULT_PAYLOAD, **(task.payload or {})}
    out: dict = {"exit_ip": proxy.exit_ip, "country": proxy.country_code, "browser": fp.channel}

    _current["phase"] = "browser"
    async with async_playwright() as pw:
        context, fp = await manual.open_browser(pw, fp, proxy, manual.profile_dir_of(identity))
        try:
            await manual.verify_exit(context, proxy.exit_ip)
            checks = await manual.check_persona(context, fp, proxy)
            out["persona_check"] = fingerprint_audit.summary(checks)
            critical = [c for c in checks if not c["ok"] and c["critical"]]
            if critical:
                raise Skip(f"persona check: {len(critical)} critical mismatch(es), e.g. "
                           f"{critical[0]['signal']}; stopped before the site was opened")

            page = context.pages[0] if context.pages else await context.new_page()
            _current["phase"] = "arriving"
            await page.goto(payload["start_url"], wait_until="domcontentloaded", timeout=45_000)
            arrival = await _observe(page, bot, task.id, "arrival")
            out["arrival"] = arrival.state
            if arrival.state != "active":
                out["outcome"] = f"stopped on arrival: page shows {arrival.state}"
                return out

            _current["phase"] = "acting"
            out.update(await algorithm.act(page, derive_for(str(identity.id)), length_s, payload, log))

            _current["phase"] = "leaving"
            out["leaving"] = (await _observe(page, bot, task.id, "leaving")).state
            out["outcome"] = "completed"
            return out
        finally:
            try:
                await context.close()
            except Exception:
                pass
