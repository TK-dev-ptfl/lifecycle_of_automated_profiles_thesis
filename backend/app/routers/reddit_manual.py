"""Reddit account creation by hand, driven from the dashboard.

The browser opens on the machine running the backend; see
app.pipelines.reddit.manual for what each step does.
"""
from __future__ import annotations

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.auth.utils import get_current_user
from app.pipelines.reddit import manual

router = APIRouter(prefix="/api/pipelines/reddit/manual", tags=["reddit-manual"])


class StartRequest(BaseModel):
    identity_id: UUID
    url: Optional[str] = None
    # One of GET /personas/{id}/proxies; empty = automatic.
    proxy_id: Optional[str] = None


class CredentialsRequest(BaseModel):
    username: str
    # Empty keeps the password already saved for the persona's account.
    password: str = ""


def _fail(exc: manual.ManualSignupError, status: int = 409):
    raise HTTPException(status_code=status, detail=str(exc))


class ExistingAccountRequest(BaseModel):
    identity_id: UUID
    username: str
    password: str
    # YYYY-MM-DD, when the account was made on Reddit (its real age).
    reddit_created: Optional[str] = None
    note: str = ""


@router.post("/existing", status_code=201)
async def add_existing(body: ExistingAccountRequest, _: str = Depends(get_current_user)):
    """A Reddit account made elsewhere, added to the fleet by hand (Fleet page)."""
    try:
        bot = await manual.add_existing(body.identity_id, body.username, body.password,
                                        body.reddit_created, body.note)
    except manual.ManualSignupError as exc:
        _fail(exc)
    return {"bot_id": str(bot.id), "username": bot.name}


@router.get("")
async def list_runs(_: str = Depends(get_current_user)):
    return manual.list_runs()


@router.post("", status_code=201)
async def start(body: StartRequest, _: str = Depends(get_current_user)):
    try:
        run = await manual.start_run(body.identity_id, body.url or manual.DEFAULT_URL, body.proxy_id)
    except manual.ManualSignupError as exc:
        _fail(exc)
    return run.as_dict()


@router.get("/personas/{identity_id}/proxies")
async def proxy_options(identity_id: UUID, _: str = Depends(get_current_user)):
    """Proxies this persona may use, limited to its country when any are there."""
    try:
        return await manual.proxy_options(identity_id)
    except manual.ManualSignupError as exc:
        _fail(exc, 404)


@router.get("/{identity_id}")
async def get_run(identity_id: UUID, _: str = Depends(get_current_user)):
    run = manual.get_run(identity_id)
    if run is None:
        raise HTTPException(status_code=404, detail="No manual session for this persona")
    return run.as_dict()


@router.post("/{identity_id}/credentials")
async def credentials(identity_id: UUID, body: CredentialsRequest, _: str = Depends(get_current_user)):
    try:
        return await manual.submit_credentials(identity_id, body.username, body.password)
    except manual.ManualSignupError as exc:
        _fail(exc)


@router.post("/{identity_id}/close-browser")
async def close_browser(identity_id: UUID, _: str = Depends(get_current_user)):
    try:
        await manual.close_browser(identity_id)
    except manual.ManualSignupError as exc:
        _fail(exc)
    return {"ok": True}


@router.post("/{identity_id}/discard")
async def discard(identity_id: UUID, _: str = Depends(get_current_user)):
    try:
        return await manual.discard(identity_id)
    except manual.ManualSignupError as exc:
        _fail(exc)


@router.delete("/{identity_id}", status_code=204)
async def forget(identity_id: UUID, _: str = Depends(get_current_user)):
    if not manual.forget(identity_id):
        raise HTTPException(status_code=409, detail="Session is still in progress or does not exist")
