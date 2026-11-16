"""Manual Reddit account creation (app.pipelines.reddit.manual): which proxy a
persona gets, what saving writes, and a whole dashboard session end to end.

Proxy rules under test: Webshare only; a proxy is reserved only while a Reddit
account is tied to it; assignment to a persona is a preference; health is
recorded, never a filter.

No real browser and no network: the geo probe and the browser are stand-ins.
Runs on the suite's temp database (see conftest), never the developer's.
"""
from __future__ import annotations

import asyncio
import uuid
from dataclasses import replace
from datetime import datetime, timezone

import pytest
from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models import Bot, Email, Identity, Proxy
from app.models.email_platform import EmailPlatform, EmailPlatformType
from app.models.identity import IdentityStatus
from app.models.proxy import ProxyType
from app.pipelines.reddit import manual
from app.utilities import runtime


def _geo(proxy):
    return {"status": "success", "countryCode": "de", "timezone": "Europe/Berlin",
            "query": f"exit-{proxy.host}", "isp": "Test ISP", "hosting": False}


@pytest.fixture
def probe(monkeypatch):
    """Every proxy answers except hosts starting with 'dead'."""
    seen = []

    def fake(proxy):
        seen.append(proxy.host)
        return None if proxy.host.startswith("dead") else _geo(proxy)
    monkeypatch.setattr(manual, "_probe", fake)
    return seen


PARKED = "parked-webshare"


@pytest.fixture
async def isolated_pool():
    """Only this test's Webshare proxies exist: every other one in the shared
    temp DB is relabelled for the test, then put back."""
    async with AsyncSessionLocal() as db:
        for p in (await db.execute(select(Proxy).where(Proxy.provider == "webshare"))).scalars():
            p.provider = PARKED
        await db.commit()
    yield
    async with AsyncSessionLocal() as db:
        for p in (await db.execute(select(Proxy).where(Proxy.provider == PARKED))).scalars():
            p.provider = "webshare"
        await db.commit()


async def _identity(**extra) -> Identity:
    async with AsyncSessionLocal() as db:
        identity = Identity(display_name="Test Person", username=f"tp_{uuid.uuid4().hex[:8]}",
                            password_hash="x", location="DE", age=30, **extra)
        db.add(identity)
        await db.commit()
        return identity


async def _proxy(host, *, owner=None, country="DE", healthy=True, provider="webshare") -> Proxy:
    async with AsyncSessionLocal() as db:
        proxy = Proxy(host=host, port=8000, provider=provider, type=ProxyType.residential,
                      country=country, assigned_bot_id=owner, is_healthy=healthy)
        db.add(proxy)
        await db.commit()
        return proxy


async def _account(identity, proxy, name=None) -> Bot:
    """A Reddit account of `identity` tied to `proxy` - what reserves it."""
    fp = manual.fingerprint_for(str(identity.id), country_code="DE")
    chosen = manual.ChosenProxy(proxy.id, {}, "", False, "1.1.1.1", "DE", "Europe/Berlin", "", False)
    return await manual.save_account(identity, None, chosen, fp, manual.profile_dir_of(identity),
                                     name or f"acc_{uuid.uuid4().hex[:6]}", "pw")


async def _reload(model, id_):
    async with AsyncSessionLocal() as db:
        return await db.get(model, id_)


# --- proxy choice ------------------------------------------------------------

async def test_the_persona_keeps_its_own_proxy(probe, isolated_pool):
    identity = await _identity()
    own = await _proxy("own-1", owner=identity.id)
    free = await _proxy("free-1")

    chosen = await manual.choose_proxy(identity, None)

    assert chosen.proxy_id == own.id and not chosen.newly_claimed
    assert chosen.exit_ip == "exit-own-1" and chosen.country_code == "DE"
    assert (await _reload(Proxy, free.id)).assigned_bot_id is None


async def test_a_down_own_proxy_falls_back_to_an_unassigned_one_which_is_assigned_not_retired(probe, isolated_pool):
    identity = await _identity()
    dead = await _proxy("dead-own", owner=identity.id)
    free = await _proxy("free-2")

    chosen = await manual.choose_proxy(identity, None)

    assert chosen.proxy_id == free.id and chosen.newly_claimed
    row = await _reload(Proxy, free.id)
    assert row.assigned_bot_id == identity.id and row.consumed_at is None
    # Down is recorded, not punished: the row stays, marked down.
    assert (await _reload(Proxy, dead.id)).is_healthy is False


async def test_health_is_never_a_filter(probe, isolated_pool):
    identity = await _identity()
    was_down = await _proxy("back-up", healthy=False)
    chosen = await manual.choose_proxy(identity, None)
    assert chosen.proxy_id == was_down.id
    assert (await _reload(Proxy, was_down.id)).is_healthy is True


async def test_automatic_never_takes_another_personas_proxy_but_picking_does(probe, isolated_pool):
    identity, other = await _identity(), await _identity()
    theirs = await _proxy("theirs", owner=other.id)

    with pytest.raises(manual.ManualSignupError, match="No unassigned"):
        await manual.choose_proxy(identity, None)
    assert "theirs" not in probe

    chosen = await manual.choose_proxy(identity, None, str(theirs.id))
    assert chosen.proxy_id == theirs.id and chosen.newly_claimed
    assert (await _reload(Proxy, theirs.id)).assigned_bot_id == identity.id


async def test_a_proxy_tied_to_another_personas_reddit_account_is_reserved(probe, isolated_pool):
    identity, other = await _identity(), await _identity()
    reserved = await _proxy("reserved", owner=other.id)
    await _account(other, reserved)

    assert (await manual.proxy_options(identity.id))["options"] == []
    with pytest.raises(manual.ManualSignupError, match="reserved by another persona"):
        await manual.choose_proxy(identity, None, str(reserved.id))
    # ...even when no persona is assigned to it any more.
    async with AsyncSessionLocal() as db:
        (await db.get(Proxy, reserved.id)).assigned_bot_id = None
        await db.commit()
    with pytest.raises(manual.ManualSignupError):
        await manual.choose_proxy(identity, None)


async def test_nothing_alive_refuses_instead_of_going_direct(probe, isolated_pool):
    identity = await _identity()
    await _proxy("dead-free")
    with pytest.raises(manual.ManualSignupError, match="answered"):
        await manual.choose_proxy(identity, None)


# --- saving ------------------------------------------------------------------

async def test_saving_adds_the_account_to_the_fleet(probe, isolated_pool):
    async with AsyncSessionLocal() as db:
        platform = EmailPlatform(type=EmailPlatformType.classic, name="Tuta", domain="tuta.com")
        db.add(platform)
        await db.commit()
    address = f"{uuid.uuid4().hex[:10]}@tuta.com"
    identity = await _identity(email=address)
    async with AsyncSessionLocal() as db:
        db.add(Email(type=EmailPlatformType.classic, provider_id=platform.id, address=address))
        await db.commit()
    await _proxy("own-3", owner=identity.id)
    chosen = await manual.choose_proxy(identity, None)
    fp = manual.fingerprint_of(identity, chosen)
    profile_dir = manual.profile_dir_of(identity)

    bot = await manual.save_account(identity, None, chosen, fp, profile_dir, "reddit_user", "s3cret")

    bot = await _reload(Bot, bot.id)
    assert (bot.name, bot.password, bot.identity_id, bot.proxy_id) == \
        ("reddit_user", "s3cret", identity.id, chosen.proxy_id)
    assert bot.parameters["browser"]["channel"] == fp.channel
    assert bot.parameters["browser"]["proxy_exit"]["ip"] == "exit-own-3"
    assert (await _reload(Identity, identity.id)).status == IdentityStatus.active
    async with AsyncSessionLocal() as db:
        email = (await db.execute(select(Email).where(Email.address == address))).scalar_one()
    assert email.used_by_bot_id == bot.id

    # A second session for the same persona finds the account and its proxy.
    existing = await manual.account_of(identity.id)
    again = await manual.choose_proxy(identity, existing)
    assert again.proxy_id == chosen.proxy_id
    updated = await manual.save_account(identity, existing, again, fp, profile_dir, "reddit_user", "n3w")
    assert (await _reload(Bot, updated.id)).password == "n3w"
    async with AsyncSessionLocal() as db:
        assert len((await db.execute(select(Bot).where(Bot.identity_id == identity.id))).scalars().all()) == 1


# --- a whole session through the API -----------------------------------------

class FakePage:
    def __init__(self):
        self.visited = []

    async def goto(self, url, **_kw):
        self.visited.append(url)
        if "hangs" in url:
            raise TimeoutError("Page.goto: Timeout 30000ms exceeded.")


class FakeContext:
    """A browser window: closing it (by the person, or the dashboard) ends the wait."""

    def __init__(self):
        self.pages = [FakePage()]
        self._closed = asyncio.Event()

    async def wait_for_event(self, name, timeout=None):
        assert name == "close"
        await self._closed.wait()

    async def close(self):
        self._closed.set()

    def person_closes_window(self):
        self._closed.set()


# What the stand-in persona check reports; a test may put mismatches in it.
persona_checks: list[dict] = []


@pytest.fixture
def fake_browser(monkeypatch, tmp_path):
    persona_checks.clear()
    windows: list[FakeContext] = []

    class FakePlaywright:
        async def __aenter__(self):
            return object()

        async def __aexit__(self, *exc):
            return False

    async def fake_open(_pw, fp, _proxy, profile_dir):
        window = FakeContext()
        windows.append(window)
        return window, fp

    async def fake_verify(_context, expected_ip):
        return expected_ip

    monkeypatch.setattr(manual, "_playwright", FakePlaywright)
    monkeypatch.setattr(manual, "open_browser", fake_open)
    monkeypatch.setattr(manual, "verify_exit", fake_verify)

    async def fake_bind(_context, fp):
        return fp

    async def fake_check(_context, _fp, _proxy):
        return list(persona_checks)
    monkeypatch.setattr(manual, "bind_real_browser", fake_bind)
    monkeypatch.setattr(manual, "check_persona", fake_check)
    monkeypatch.setattr(manual, "PROFILES_DIR", manual.BACKEND / "browser_profiles" / "_pytest")
    monkeypatch.setattr(runtime, "browser_launch_blocked_reason", lambda: None)
    return windows


async def _wait_for(client, headers, identity_id, status):
    for _ in range(200):
        run = (await client.get(f"/api/pipelines/reddit/manual/{identity_id}", headers=headers)).json()
        if run["status"] == status:
            return run
        await asyncio.sleep(0.01)
    raise AssertionError(f"run never reached {status}: {run['status']} {run.get('error')}")


async def test_a_dashboard_session_from_start_to_saved_account(client, auth_headers, probe, isolated_pool,
                                                               fake_browser):
    identity = await _identity(email="x@tuta.com", email_password="mailpw")
    await _proxy("own-api", owner=identity.id)

    resp = await client.post("/api/pipelines/reddit/manual", json={"identity_id": str(identity.id)},
                             headers=auth_headers)
    assert resp.status_code == 201
    run = await _wait_for(client, auth_headers, identity.id, "browser_open")
    assert run["proxy"]["exit_ip"] == "exit-own-api"
    assert run["email_password"] == "mailpw"
    assert run["browser_open"] and run["step_index"] == 2
    assert fake_browser[0].pages[0].visited == [manual.DEFAULT_URL]

    again = await client.post("/api/pipelines/reddit/manual", json={"identity_id": str(identity.id)},
                              headers=auth_headers)
    assert again.status_code == 409

    fake_browser[0].person_closes_window()
    run = await _wait_for(client, auth_headers, identity.id, "waiting_credentials")
    assert not run["browser_open"]

    resp = await client.post(f"/api/pipelines/reddit/manual/{identity.id}/credentials",
                             json={"username": "u/new_redditor", "password": "pw"}, headers=auth_headers)
    assert resp.status_code == 200 and resp.json()["status"] == "completed"
    bot = await manual.account_of(identity.id)
    assert (bot.name, bot.password) == ("new_redditor", "pw")

    listed = (await client.get("/api/pipelines/reddit/manual", headers=auth_headers)).json()
    assert any(r["identity_id"] == str(identity.id) for r in listed)
    assert (await client.delete(f"/api/pipelines/reddit/manual/{identity.id}", headers=auth_headers)).status_code == 204


async def test_credentials_saved_while_open_complete_when_the_dashboard_closes_it(
        client, auth_headers, probe, isolated_pool, fake_browser):
    identity = await _identity()
    await _proxy("own-api-2", owner=identity.id)
    await client.post("/api/pipelines/reddit/manual", json={"identity_id": str(identity.id)}, headers=auth_headers)
    await _wait_for(client, auth_headers, identity.id, "browser_open")

    resp = await client.post(f"/api/pipelines/reddit/manual/{identity.id}/credentials",
                             json={"username": "early", "password": "pw"}, headers=auth_headers)
    assert resp.json()["status"] == "browser_open" and resp.json()["account"]["username"] == "early"

    assert (await client.post(f"/api/pipelines/reddit/manual/{identity.id}/close-browser",
                              headers=auth_headers)).status_code == 200
    await _wait_for(client, auth_headers, identity.id, "completed")


async def test_discard_saves_nothing_and_a_failed_proxy_search_is_reported(
        client, auth_headers, probe, isolated_pool, fake_browser):
    identity = await _identity()
    await _proxy("own-api-3", owner=identity.id)
    await client.post("/api/pipelines/reddit/manual", json={"identity_id": str(identity.id)}, headers=auth_headers)
    await _wait_for(client, auth_headers, identity.id, "browser_open")
    resp = await client.post(f"/api/pipelines/reddit/manual/{identity.id}/discard", headers=auth_headers)
    assert resp.json()["status"] == "discarded"
    await asyncio.sleep(0.05)
    assert (await _wait_for(client, auth_headers, identity.id, "discarded"))["account"] is None
    assert await manual.account_of(identity.id) is None

    lonely = await _identity()
    await _proxy("dead-only")
    await client.post("/api/pipelines/reddit/manual", json={"identity_id": str(lonely.id)}, headers=auth_headers)
    failed = await _wait_for(client, auth_headers, lonely.id, "failed")
    assert "answered" in failed["error"] and not fake_browser[1:]



# --- choosing the proxy on the dashboard ---------------------------------------

async def test_only_proxies_in_the_personas_country_are_offered_when_there_are_any(isolated_pool):
    identity, other, third = await _identity(), await _identity(), await _identity()   # all in DE
    own_us = await _proxy("own-us", owner=identity.id, country="US")
    free_de = await _proxy("free-de", country="de")
    await _proxy("free-us", country="US")
    theirs_de = await _proxy("theirs-de", owner=other.id)
    reserved_de = await _proxy("reserved-de", owner=third.id)
    await _account(third, reserved_de)
    down_de = await _proxy("down-de", healthy=False)
    await _proxy("freelist-de", provider="free-proxy-list")

    offered = await manual.proxy_options(identity.id)

    assert offered["country"] == "DE" and offered["filtered_by_country"]
    by_id = {o["id"]: o for o in offered["options"]}
    assert set(by_id) == {str(free_de.id), str(theirs_de.id), str(down_de.id)}
    assert by_id[str(theirs_de.id)]["assigned_to"] == other.username
    assert by_id[str(down_de.id)]["healthy"] is False
    assert offered["available"] == 5 and offered["in_country"] == 3

    # Nothing usable in GB: everything usable is offered, own first.
    async with AsyncSessionLocal() as db:
        (await db.get(Identity, identity.id)).location = "GB"
        await db.commit()
    offered = await manual.proxy_options(identity.id)
    assert not offered["filtered_by_country"] and offered["available"] == 5
    assert offered["options"][0]["id"] == str(own_us.id) and offered["options"][0]["own"]


async def test_a_session_uses_the_proxy_picked_on_the_dashboard(client, auth_headers, probe, isolated_pool,
                                                                fake_browser):
    identity = await _identity()
    await _proxy("own-de", owner=identity.id)
    picked = await _proxy("picked-de")

    listed = (await client.get(f"/api/pipelines/reddit/manual/personas/{identity.id}/proxies",
                               headers=auth_headers)).json()
    assert str(picked.id) in [o["id"] for o in listed["options"]]

    await client.post("/api/pipelines/reddit/manual",
                      json={"identity_id": str(identity.id), "proxy_id": str(picked.id)}, headers=auth_headers)
    run = await _wait_for(client, auth_headers, identity.id, "browser_open")
    assert run["proxy"]["exit_ip"] == "exit-picked-de" and run["proxy"]["newly_claimed"]
    assert (await _reload(Proxy, picked.id)).assigned_bot_id == identity.id
    await client.post(f"/api/pipelines/reddit/manual/{identity.id}/discard", headers=auth_headers)


async def test_only_webshare_proxies_are_offered_or_used(probe, isolated_pool):
    identity = await _identity()
    free_list = await _proxy("freelist-de", provider="free-proxy-list")

    offered = await manual.proxy_options(identity.id)
    assert offered["available"] == 0 and offered["options"] == []
    with pytest.raises(manual.ManualSignupError, match="No unassigned Webshare proxy"):
        await manual.choose_proxy(identity, None)
    with pytest.raises(manual.ManualSignupError, match="only use webshare"):
        await manual.choose_proxy(identity, None, str(free_list.id))


async def test_a_start_page_that_does_not_load_leaves_the_browser_open(client, auth_headers, probe, isolated_pool,
                                                                     fake_browser):
    identity = await _identity()
    await _proxy("own-hang", owner=identity.id)
    await client.post("/api/pipelines/reddit/manual",
                      json={"identity_id": str(identity.id), "url": "https://google.com/hangs"}, headers=auth_headers)
    run = await _wait_for(client, auth_headers, identity.id, "browser_open")
    assert run["browser_open"] and run["error"] is None
    assert any("did not load" in w and "Google" in w for w in run["warnings"])
    await client.post(f"/api/pipelines/reddit/manual/{identity.id}/discard", headers=auth_headers)


def _check(signal, ok, critical=True):
    return {"signal": signal, "where": "worker", "expected": "persona", "actual": "real", "ok": ok,
            "critical": critical}


async def test_a_critical_persona_mismatch_stops_before_any_site_opens(client, auth_headers, probe,
                                                                       isolated_pool, fake_browser):
    identity = await _identity()
    await _proxy("own-leak", owner=identity.id)
    persona_checks.extend([_check("timezone", True), _check("webgl_renderer", False)])
    await client.post("/api/pipelines/reddit/manual", json={"identity_id": str(identity.id)}, headers=auth_headers)
    run = await _wait_for(client, auth_headers, identity.id, "failed")
    assert "webgl_renderer" in run["error"] and "before any site" in run["error"]
    assert fake_browser[0].pages[0].visited == []               # the start page was never opened
    assert run["persona_check"][1]["ok"] is False


async def test_a_geometry_oddity_only_warns(client, auth_headers, probe, isolated_pool, fake_browser):
    identity = await _identity()
    await _proxy("own-geo", owner=identity.id)
    persona_checks.append(_check("window_frame", False, critical=False))
    await client.post("/api/pipelines/reddit/manual", json={"identity_id": str(identity.id)}, headers=auth_headers)
    run = await _wait_for(client, auth_headers, identity.id, "browser_open")
    assert any("window_frame" in w for w in run["warnings"])
    await client.post(f"/api/pipelines/reddit/manual/{identity.id}/discard", headers=auth_headers)


async def test_an_account_keeps_its_machine_and_the_screen_fits_the_monitor(probe, isolated_pool, monkeypatch):
    identity = await _identity()
    await _proxy("own-fp", owner=identity.id)
    monkeypatch.setattr(manual, "host_screen", lambda: (1366, 768))
    chosen = await manual.choose_proxy(identity, None)
    fp = manual.fingerprint_of(identity, chosen)
    assert fp.physical_width <= 1366 and fp.physical_height <= 768

    bot = await manual.save_account(identity, None, chosen, fp, manual.profile_dir_of(identity), "keeper", "pw")
    assert bot.parameters["browser"]["fingerprint"]["webgl_renderer"] == fp.webgl_renderer

    # A bigger monitor later would allow another screen - the account keeps its own.
    monkeypatch.setattr(manual, "host_screen", lambda: (3840, 2160))
    again = manual.fingerprint_of(identity, chosen, await manual.account_of(identity.id))
    assert (again.screen_width, again.screen_height, again.webgl_renderer, again.canvas_seed) == \
        (fp.screen_width, fp.screen_height, fp.webgl_renderer, fp.canvas_seed)


def test_an_account_keeps_its_place_while_its_ip_stays_the_same():
    from types import SimpleNamespace
    proxy = manual.ChosenProxy(uuid.uuid4(), {}, "", False, "1.2.3.4", "US", "America/Denver", "", False)
    bot = SimpleNamespace(parameters={"browser": {
        "fingerprint": {"country_code": "US", "timezone": "America/Los_Angeles"},
        "proxy_exit": {"ip": "1.2.3.4"}}})

    pinned = manual.pin_place(proxy, bot)
    assert (pinned.timezone, pinned.place_source) == ("America/Los_Angeles", "pinned") and pinned.place_note

    moved = manual.pin_place(replace(proxy, exit_ip="5.6.7.8"), bot)           # a new IP is a new place
    assert moved.timezone == "America/Denver" and moved.place_source != "pinned"
    assert manual.pin_place(proxy, None) == proxy                             # no account yet
