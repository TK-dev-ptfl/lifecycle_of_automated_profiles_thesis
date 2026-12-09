"""What happens to an account, written to its log: the monitoring record.

Everything goes into the existing `logs` table (one row per event, bot_id and
task_id set), so the Fleet's bot page, the Monitoring page and the CSV export
all read the same rows:

    category action     a task session ran: what it did, how long
    category system     a session was skipped or missed, and why
    category detection  what the account's own page showed (account_state),
                        and status checks done by hand
    level    flag       the account hit a barrier (state that stops its task)

The current lifecycle state is also kept on the bot, in
parameters["lifecycle"] = {"state", "since"}, and reflected in bot.state /
bot.status so the Fleet shows it: a barrier marks the bot blocked, and
banned (suspended, shadowbanned, network block) or flagged (the rest).
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from app.models import Bot, Log
from app.models.bot import BotState, BotStatus
from app.models.log import LogCategory, LogLevel
from app.monitoring import account_state

BANNED = {"suspended", "shadowbanned", "network_block", "creation_failed"}


def now() -> datetime:
    return datetime.now(timezone.utc)


def lifecycle_of(bot: Bot) -> dict:
    return dict((bot.parameters or {}).get("lifecycle") or {"state": "created", "since": None})


def record(db, bot_id: UUID, message: str, *, category: LogCategory = LogCategory.action,
           level: LogLevel = LogLevel.info, task_id: Optional[UUID] = None,
           data: Optional[dict] = None) -> Log:
    row = Log(bot_id=bot_id, task_id=task_id, level=level, category=category,
              message=message, metadata_=data or {})
    db.add(row)
    return row


def set_state(db, bot: Bot, state: str, *, source: str, reason: str,
              task_id: Optional[UUID] = None, data: Optional[dict] = None) -> bool:
    """Moves the account to `state`; logs and returns True only on a change."""
    if state not in account_state.STATES:
        raise ValueError(f"unknown state {state}")
    current = lifecycle_of(bot)
    if current.get("state") == state:
        return False
    bot.parameters = {**(bot.parameters or {}),
                      "lifecycle": {"state": state, "since": now().isoformat()}}
    barrier = account_state.ends_task(state)
    layer = account_state.layer_of(state)
    if barrier:
        bot.state = BotState.blocked
        bot.status = BotStatus.banned if state in BANNED else BotStatus.flagged
        bot.is_healthy = False
        bot.flag_count = (bot.flag_count or 0) + 1
    elif state == "active":
        bot.is_healthy = True
    record(db, bot.id, f"state {current.get('state')} -> {state} ({source}): {reason}",
           category=LogCategory.detection, level=LogLevel.flag if barrier else LogLevel.info,
           task_id=task_id,
           data={**(data or {}), "event": "state", "state": state, "previous": current.get("state"),
                 "layer": layer, "source": source})
    return True


def manual_check(db, bot: Bot, state: str, *, karma: Optional[int], note: str, evidence: str) -> None:
    """A status check done by hand: the only way to see a shadowban (the
    profile looked up from a separate, logged-out window)."""
    if state not in account_state.MANUAL_STATES:
        raise ValueError(f"state must be one of {account_state.MANUAL_STATES}")
    data = {"event": "check", "state": state, "karma": karma, "note": note, "evidence": evidence,
            "source": "manual"}
    text = f"checked by hand: {state}" + (f" - {note}" if note else "")
    record(db, bot.id, text, category=LogCategory.detection, task_id=bot.task_id, data=data)
    set_state(db, bot, state, source="manual", reason=text, task_id=bot.task_id, data=data)
