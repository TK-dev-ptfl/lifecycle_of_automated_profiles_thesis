"""Always-on (Webshare) proxies: never dropped, never retired, reserved only by
a Reddit account, removable once that account's proxy is down.

See proxy_service.ALWAYS_ON_PROVIDERS. Runs on the suite's temp database.
"""
from __future__ import annotations

import uuid

import pytest
from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models import Bot, Identity, Proxy
from app.models.proxy import ProxyType
from app.services import identity_service, proxy_service


@pytest.fixture
async def api(client, auth_headers):
    """The API on the same database the services use (conftest's `client`
    serves a separate in-memory one), with providers seeded as at boot."""
    from app.database import get_db
    from app.main import app

    async def same_db():
        async with AsyncSessionLocal() as db:
            yield db
            await db.commit()
    app.dependency_overrides[get_db] = same_db
    async with AsyncSessionLocal() as db:
        await proxy_service.seed_proxy_providers(db)
    yield client, auth_headers


async def _identity() -> Identity:
    async with AsyncSessionLocal() as db:
        identity = Identity(display_name="T", username=f"ao_{uuid.uuid4().hex[:8]}",
                            password_hash="x", location="DE", age=30)
        db.add(identity)
        await db.commit()
        return identity


async def _proxy(host, *, provider="webshare", owner=None, healthy=True, consumed=False) -> Proxy:
    from datetime import datetime, timezone
    async with AsyncSessionLocal() as db:
        proxy = Proxy(host=host, port=9000, provider=provider, type=ProxyType.residential, country="DE",
                      assigned_bot_id=owner, is_healthy=healthy,
                      consumed_at=datetime.now(timezone.utc) if consumed else None)
        db.add(proxy)
        await db.commit()
        return proxy


async def _bot_on(proxy, identity=None, name="acc") -> Bot:
    async with AsyncSessionLocal() as db:
        bot = Bot(id=uuid.UUID("a" + uuid.uuid4().hex[1:]), name=name, platform_id=uuid.uuid4(),
                  identity_id=identity.id if identity else None, proxy_id=proxy.id)
        db.add(bot)
        await db.commit()
        return bot


async def _get(model, id_):
    async with AsyncSessionLocal() as db:
        return await db.get(model, id_)


async def test_the_refresher_and_the_cleanup_never_drop_webshare(monkeypatch):
    ws_free = await _proxy(f"ws-free-{uuid.uuid4().hex[:6]}")
    ws_down = await _proxy(f"ws-down-{uuid.uuid4().hex[:6]}", healthy=False)
    scraped = await _proxy(f"scraped-{uuid.uuid4().hex[:6]}", provider="proxyscrape")

    async def fake_fetch(_db=None):
        return [{"host": "new-one", "port": 1, "protocol": "http", "type": "datacenter",
                 "country": "US", "provider": "proxyscrape"}]
    monkeypatch.setattr(proxy_service, "fetch_all_free_proxies", fake_fetch)

    async with AsyncSessionLocal() as db:
        await proxy_service.replace_free_proxy_pool(db)
    async with AsyncSessionLocal() as db:
        await proxy_service.cleanup_unhealthy_proxies(db)
        await db.commit()

    assert await _get(Proxy, ws_free.id) is not None          # same row, same id
    assert await _get(Proxy, ws_down.id) is not None          # down, kept, marked down
    assert await _get(Proxy, scraped.id) is None              # scraped pool still churns


async def test_webshare_cannot_be_switched_off(api):
    client, auth_headers = api
    resp = await client.patch("/api/proxies/providers/webshare", json={"is_enabled": False}, headers=auth_headers)
    assert resp.status_code == 409
    async with AsyncSessionLocal() as db:
        assert "webshare" not in await proxy_service.disabled_provider_keys(db)
    providers = (await client.get("/api/proxies/providers", headers=auth_headers)).json()
    webshare = next(p for p in providers if p["key"] == "webshare")
    assert webshare["is_enabled"] and webshare["always_on"]


async def test_reserved_means_tied_to_a_reddit_account_and_down_ones_can_be_removed(api):
    client, auth_headers = api
    identity = await _identity()
    assigned_only = await _proxy(f"assigned-{uuid.uuid4().hex[:6]}", owner=identity.id)
    reserved = await _proxy(f"reserved-{uuid.uuid4().hex[:6]}", owner=identity.id)
    bot = await _bot_on(reserved, identity, name="u_reserved")

    listed = {p["id"]: p for p in (await client.get("/api/proxies?provider=webshare", headers=auth_headers)).json()}
    assert listed[str(reserved.id)]["reserved_by"] == "u_reserved"
    assert listed[str(assigned_only.id)]["reserved_by"] is None

    # Assigned to a persona but no account: deletable.
    assert (await client.delete(f"/api/proxies/{assigned_only.id}", headers=auth_headers)).status_code == 204

    # Reserved and working: refused.
    resp = await client.delete(f"/api/proxies/{reserved.id}", headers=auth_headers)
    assert resp.status_code == 409 and "u_reserved" in resp.json()["detail"]

    # Reserved and down: removed anyway, the account untied.
    async with AsyncSessionLocal() as db:
        (await db.get(Proxy, reserved.id)).is_healthy = False
        await db.commit()
    assert (await client.delete(f"/api/proxies/{reserved.id}", headers=auth_headers)).status_code == 204
    assert await _get(Proxy, reserved.id) is None
    assert (await _get(Bot, bot.id)).proxy_id is None


async def test_boot_releases_webshare_left_retired_or_locked_to_deleted_identities():
    identity = await _identity()
    kept = await _proxy(f"kept-{uuid.uuid4().hex[:6]}", owner=identity.id, consumed=True)
    orphan = await _proxy(f"orphan-{uuid.uuid4().hex[:6]}", owner=uuid.uuid4(), consumed=True)
    scraped = await _proxy(f"scr-{uuid.uuid4().hex[:6]}", provider="proxyscrape", owner=uuid.uuid4(), consumed=True)

    async with AsyncSessionLocal() as db:
        await proxy_service.normalize_always_on_proxies(db)

    kept, orphan, scraped = [await _get(Proxy, p.id) for p in (kept, orphan, scraped)]
    assert kept.assigned_bot_id == identity.id and kept.consumed_at is None
    assert orphan.assigned_bot_id is None and orphan.consumed_at is None
    assert scraped.consumed_at is not None              # scraped ones keep the old rules


async def test_the_email_pipeline_assigns_webshare_without_retiring_it_and_skips_reserved_ones():
    identity = await _identity()
    ws = await _proxy(f"ws-claim-{uuid.uuid4().hex[:6]}", healthy=False)   # down still counts
    reserved = await _proxy(f"ws-res-{uuid.uuid4().hex[:6]}")
    await _bot_on(reserved, name="u_res")

    async with AsyncSessionLocal() as db:
        candidates = {c.id for c in await identity_service.list_free_proxy_candidates(db)}
        assert ws.id in candidates and reserved.id not in candidates
        assert await identity_service._claim_and_consume_free_proxy(db, ws.id, identity.id)
        assert not await identity_service._claim_and_consume_free_proxy(db, reserved.id, identity.id)

    row = await _get(Proxy, ws.id)
    assert row.assigned_bot_id == identity.id and row.consumed_at is None


async def test_a_fixed_webshare_proxy_goes_to_one_identity_at_a_time():
    a, b = await _identity(), await _identity()
    fixed = await _proxy(f"ws-excl-{uuid.uuid4().hex[:6]}")
    async with AsyncSessionLocal() as db:
        assert await identity_service._claim_and_consume_free_proxy(db, fixed.id, a.id)
        assert not await identity_service._claim_and_consume_free_proxy(db, fixed.id, b.id)
    row = await _get(Proxy, fixed.id)
    assert row.assigned_bot_id == a.id and row.consumed_at is None


async def test_the_refresher_follows_the_webshare_plan(monkeypatch):
    tag = uuid.uuid4().hex[:6]
    kept = await _proxy(f"ws-kept-{tag}")
    gone = await _proxy(f"ws-gone-{tag}")
    gone_reserved = await _proxy(f"ws-gone-res-{tag}")
    await _bot_on(gone_reserved, name="u_gone")
    async with AsyncSessionLocal() as db:
        (await db.get(Proxy, kept.id)).password = "old"
        await db.commit()

    async def plan(_db=None):
        return [{"host": kept.host, "port": kept.port, "username": "user", "password": "new", "protocol": "http",
                 "type": "residential", "country": "GB", "provider": "webshare", "is_rotating": False}]
    monkeypatch.setattr(proxy_service, "fetch_all_free_proxies", plan)
    async with AsyncSessionLocal() as db:
        result = await proxy_service.replace_free_proxy_pool(db)

    row = await _get(Proxy, kept.id)
    assert (row.password, row.country) == ("new", "GB")
    assert await _get(Proxy, gone.id) is None
    still = await _get(Proxy, gone_reserved.id)
    assert still is not None and still.is_healthy is False
    assert result["always_on_updated"] >= 1 and result["always_on_marked_down"] >= 1

    # Webshare unreachable: nothing about its proxies changes.
    async def nothing_from_webshare(_db=None):
        return [{"host": "x", "port": 1, "protocol": "http", "type": "datacenter", "country": "US",
                 "provider": "proxyscrape"}]
    monkeypatch.setattr(proxy_service, "fetch_all_free_proxies", nothing_from_webshare)
    async with AsyncSessionLocal() as db:
        await proxy_service.replace_free_proxy_pool(db)
    assert await _get(Proxy, kept.id) is not None and await _get(Proxy, gone_reserved.id) is not None
