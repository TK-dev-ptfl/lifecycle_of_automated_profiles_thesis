"""Reddit account creation by hand: the machine is set up, a person does the rest.

The automated pipeline (pipeline.py) drives the signup itself. This one only
prepares what a person cannot do convincingly by hand - and then gets out of
the way:

    select_proxy      auto    the persona's own proxy, else one claimed for good
    open_browser      auto    real Chrome/Edge with the persona's fingerprint and
                              persistent profile, exit IP confirmed from inside it
    sign_up_by_hand   manual  the person signs up (or logs in) in that window,
                              then closes it
    save_account      manual  the person enters the username and password they
                              used; they become a Bot row in the fleet

Started from the dashboard (Pipelines → Reddit → Manual Creation, through
routers/reddit_manual.py) or from the terminal (scripts/manual_account.py).

Rules it keeps:

- **One account, one IP** (thesis 2.4.2), Webshare only. A proxy is reserved
  only while a Reddit account is tied to it; assigning one to a persona is a
  preference, not a lock (see proxy_service.ALWAYS_ON_PROVIDERS). The
  persona's own proxy is preferred, so it keeps coming back from the same
  address. No proxy, no browser: going out on the backend machine's own IP is
  never a fallback.
- **The same machine every time.** The fingerprint is fingerprint_for(identity
  id); language and clock follow the proxy's exit, as in behaviour runs.
- **The same browser profile every time**, under backend/browser_profiles/
  <identity>/ (gitignored), so cookies and the Reddit login survive. An account
  that logs in from a brand-new browser every session is itself a signal.
"""
from __future__ import annotations

import asyncio
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Optional
from uuid import UUID

from sqlalchemy import select, update as sa_update

from dataclasses import replace

from app.behaviour import fingerprint_audit, worker_patch
from app.behaviour.fingerprint import (
    IGNORE_DEFAULT_ARGS, Fingerprint, context_options, fingerprint_for, host_screen, launch_args,
)
from app.constants import REDDIT_PLATFORM_NAME
from app.database import AsyncSessionLocal
from app.models import Bot, Email, Identity, Proxy
from app.models.bot import BotState, BotStatus, CommunicationMode
from app.models.identity import IdentityStatus
from app.schemas.bot import BotCreate
from app.services import bot_service, ip_geo, proxy_service
from app.services.run_proxy_service import PROBE_BATCH, _probe, playwright_config, rank

BACKEND = Path(__file__).resolve().parents[3]
PROFILES_DIR = BACKEND / "browser_profiles"
DEFAULT_URL = "https://www.reddit.com/"
# How many free candidates to probe before giving up. ip-api allows 45 lookups
# a minute; this stays well inside it.
MAX_FREE_PROBED = 30
# A window left open and forgotten is closed after this long.
MAX_SESSION_S = 3 * 60 * 60

STEPS = [
    {"name": "select_proxy", "manual": False},
    {"name": "open_browser", "manual": False},
    {"name": "sign_up_by_hand", "manual": True},
    {"name": "save_account", "manual": True},
]

Log = Callable[[str], None]


class ManualSignupError(Exception):
    """A reason to stop that the person can act on; shown as is."""


# --- proxy -------------------------------------------------------------------

@dataclass(frozen=True)
class ChosenProxy:
    proxy_id: UUID
    playwright: dict
    label: str
    newly_claimed: bool
    exit_ip: str
    country_code: str
    timezone: str
    isp: str
    hosting: bool
    # maxmind | ip-api | pinned (the account's own, kept while its IP is the same)
    place_source: str = "ip-api"
    place_note: Optional[str] = None

    def summary(self) -> dict:
        return {"label": self.label, "newly_claimed": self.newly_claimed, "exit_ip": self.exit_ip,
                "country": self.country_code, "timezone": self.timezone, "isp": self.isp,
                "hosting": self.hosting, "place_source": self.place_source}


def _chosen(proxy: Proxy, geo: dict, newly_claimed: bool) -> ChosenProxy:
    """The probe's result, placed by MaxMind when its database is installed
    (what sites use), else by ip-api (see services.ip_geo)."""
    exit_ip = geo.get("query", "")
    place, note = ip_geo.locate(exit_ip, geo)
    return ChosenProxy(
        proxy_id=proxy.id, playwright=playwright_config(proxy),
        label=f"{proxy.provider} {proxy.host}:{proxy.port} ({proxy.type.value})",
        newly_claimed=newly_claimed, exit_ip=exit_ip,
        country_code=place.country_code, timezone=place.timezone,
        isp=geo.get("isp", ""), hosting=bool(geo.get("hosting")),
        place_source=place.source, place_note=note,
    )


def pin_place(proxy: ChosenProxy, bot: Optional[Bot]) -> ChosenProxy:
    """An account keeps the country and clock it was made with for as long as
    it goes out through the same IP: a lookup service changing its mind
    (Denver one day, Los Angeles the next) must not move the persona. A new IP
    is a new place, looked up afresh."""
    saved = ((bot.parameters or {}).get("browser") or {}) if bot else {}
    stored, exit_ = saved.get("fingerprint") or {}, saved.get("proxy_exit") or {}
    if exit_.get("ip") != proxy.exit_ip or not stored.get("timezone") or not stored.get("country_code"):
        return proxy
    if (stored["country_code"], stored["timezone"]) == (proxy.country_code, proxy.timezone):
        return replace(proxy, place_source="pinned")
    note = (f"lookup now says {proxy.country_code} {proxy.timezone} for {proxy.exit_ip}; "
            f"kept the account's {stored['country_code']} {stored['timezone']}")
    return replace(proxy, country_code=stored["country_code"], timezone=stored["timezone"],
                   place_source="pinned", place_note=note)


# Accounts only ever go out through always-on providers: the paid, static
# Webshare IPs (proxy_service.ALWAYS_ON_PROVIDERS). Free-list proxies are too
# short-lived and too often flagged to carry an account Reddit is meant to
# see again and again.
PROVIDERS = proxy_service.ALWAYS_ON_PROVIDERS


def _usable(rows) -> list[Proxy]:
    return [p for p in rows if proxy_service.is_always_on(p)]


async def _record_health(proxy_id: UUID, healthy: bool) -> None:
    """Keeps the Proxies page's up/down in step with what the probe saw."""
    async with AsyncSessionLocal() as db:
        await db.execute(sa_update(Proxy).where(Proxy.id == proxy_id)
                         .values(is_healthy=healthy, last_checked=datetime.now(timezone.utc)))
        await db.commit()


async def _assign(proxy: Proxy, identity_id: UUID) -> bool:
    """Assigns a proxy to this persona, taking it from whichever persona had
    it - assignment is a preference, not a lock. Never consumes it. Refused
    only when a Reddit account of another persona is tied to it, which is the
    one thing that reserves a proxy."""
    async with AsyncSessionLocal() as db:
        reserved = (await proxy_service.account_reservations(db)).get(proxy.id)
        if reserved is not None:
            bot = await db.get(Bot, reserved[0])
            if bot is None or bot.identity_id != identity_id:
                return False
        # Only if nobody moved it meanwhile: same atomic guard as a claim.
        unchanged = (Proxy.assigned_bot_id.is_(None) if proxy.assigned_bot_id is None
                     else Proxy.assigned_bot_id == proxy.assigned_bot_id)
        result = await db.execute(
            sa_update(Proxy).where(Proxy.id == proxy.id, unchanged).values(assigned_bot_id=identity_id)
        )
        await db.commit()
    return result.rowcount == 1


async def _first_alive(candidates: list[Proxy], log: Log) -> Optional[tuple[Proxy, dict]]:
    """The first candidate (in the given order) whose geo lookup answers."""
    for start in range(0, len(candidates), PROBE_BATCH):
        batch = candidates[start:start + PROBE_BATCH]
        results = await asyncio.gather(*(asyncio.to_thread(_probe, p) for p in batch))
        for proxy, geo in zip(batch, results):
            await _record_health(proxy.id, geo is not None)
            if geo is not None:
                return proxy, geo
            log(f"{proxy.provider} {proxy.host}:{proxy.port} did not answer - marked down")
    return None


async def _pool(db, identity_id: UUID, bot: Optional[Bot]):
    """(own, unassigned, others') usable proxies for this persona; anything a
    Reddit account of another persona is tied to is left out."""
    reservations = await proxy_service.account_reservations(db)
    account_owner = {}
    for proxy_id, (bot_id, _name) in reservations.items():
        owner = await db.get(Bot, bot_id)
        account_owner[proxy_id] = owner.identity_id if owner else None
    rows = _usable((await db.execute(select(Proxy))).scalars().all())
    mine = lambda p: p.assigned_bot_id == identity_id or (bot is not None and p.id == bot.proxy_id)  # noqa: E731
    usable = [p for p in rows if p.id not in reservations or account_owner.get(p.id) == identity_id]
    own = [p for p in usable if mine(p)]
    unassigned = [p for p in usable if not mine(p) and p.assigned_bot_id is None]
    others = [p for p in usable if not mine(p) and p.assigned_bot_id is not None]
    return own, unassigned, others


async def choose_proxy(identity: Identity, bot: Optional[Bot], forced_id: Optional[str] = None,
                       log: Log = lambda _m: None) -> ChosenProxy:
    """The persona's proxy for this session.

    A proxy is *reserved* only while a Reddit account is tied to it (the
    account's proxy_id). Assignment to a persona is a preference. So:
      - forced_id (picked on the dashboard): any always-on proxy no other
        persona's account is tied to; it is then assigned to this persona;
      - automatic: the account's proxy, then the persona's other proxies, then
        unassigned ones - never one assigned to another persona.
    Health is not a filter: every candidate is probed, and the result is
    recorded, so a proxy that was down earlier gets its chance again.
    """
    key = str(identity.id)
    async with AsyncSessionLocal() as db:
        own, unassigned, others = await _pool(db, identity.id, bot)
        if forced_id:
            everything = {str(p.id): p for p in (await db.execute(select(Proxy))).scalars()}
            everything.update({p.id.hex: p for p in everything.values()})
            proxy = everything.get(forced_id)
            if proxy is None:
                raise ManualSignupError(f"No proxy with id {forced_id}")
            if not proxy_service.is_always_on(proxy):
                raise ManualSignupError(
                    f"Accounts only use {', '.join(PROVIDERS)} proxies; this one is {proxy.provider}.")
            if proxy not in own + unassigned + others:
                raise ManualSignupError("That proxy is reserved by another persona's Reddit account.")

    if forced_id:
        log(f"testing the picked proxy {proxy.host}:{proxy.port}")
        found = await _first_alive([proxy], log)
        if found is None:
            raise ManualSignupError("The proxy you picked did not answer (marked down).")
        mine = proxy in own
        if not mine and not await _assign(proxy, identity.id):
            raise ManualSignupError("That proxy was reserved by another account a moment ago.")
        if proxy in others:
            log(f"took {proxy.host}:{proxy.port} over from another persona (it had no Reddit account on it)")
        return _chosen(proxy, found[1], newly_claimed=not mine)

    own = rank(own, key)
    if bot is not None and bot.proxy_id is not None:
        # The account's proxy goes first: it is the IP Reddit knows it by.
        own.sort(key=lambda p: p.id != bot.proxy_id)
    if own:
        log(f"testing {len(own)} proxy(ies) this persona already has")
        found = await _first_alive(own, log)
        if found:
            return _chosen(found[0], found[1], newly_claimed=False)
        if bot is not None:
            log("! the account's own proxy is down; moving an existing account to a new IP is a "
                "change Reddit can see, still better than this machine's IP")

    candidates = rank(unassigned, key)[:MAX_FREE_PROBED]
    if not candidates:
        raise ManualSignupError("No unassigned Webshare proxy left. Pick one in the proxy list "
                                "(one assigned to another persona can be taken over), or add proxies.")
    log(f"testing up to {len(candidates)} unassigned Webshare proxies")
    remaining = candidates
    while remaining:
        found = await _first_alive(remaining, log)
        if found is None:
            break
        proxy, geo = found
        if await _assign(proxy, identity.id):
            return _chosen(proxy, geo, newly_claimed=True)
        remaining = remaining[remaining.index(proxy) + 1:]
    raise ManualSignupError(f"None of the {len(candidates)} unassigned Webshare proxies answered.")


MAX_PROXY_OPTIONS = 50


def _option(p: Proxy, kind: str, account_proxy: bool, assigned_to: Optional[str]) -> dict:
    return {
        "id": str(p.id), "label": f"{p.provider} {p.host}:{p.port}", "provider": p.provider,
        "type": p.type.value, "protocol": p.protocol.value, "country": (p.country or "").upper(),
        "city": p.city, "healthy": p.is_healthy, "own": kind == "own", "account_proxy": account_proxy,
        # Assigned to another persona, with no Reddit account on it: picking
        # it moves it here.
        "assigned_to": assigned_to,
        "last_checked": p.last_checked.isoformat() if p.last_checked else None,
    }


async def proxy_options(identity_id: UUID) -> dict:
    """The Webshare proxies a person may pick for this persona: its own, the
    unassigned ones, and ones assigned to other personas that no Reddit
    account is tied to. Never one another persona's account is tied to. When
    any are in the persona's country, only those are offered; otherwise all
    are, and the dashboard says so. Down ones are listed too, marked."""
    async with AsyncSessionLocal() as db:
        identity = await db.get(Identity, identity_id)
        if identity is None:
            raise ManualSignupError("Identity not found.")
        bot = (await db.execute(select(Bot).where(Bot.identity_id == identity_id))).scalars().first()
        own, unassigned, others = await _pool(db, identity_id, bot)
        names = {i.id: i.username for i in (await db.execute(select(Identity))).scalars()}

    key = str(identity_id)
    account_proxy_id = bot.proxy_id if bot is not None else None
    ranked = ([(p, "own") for p in rank(own, key)]
              + [(p, "free") for p in rank(unassigned, key)]
              + [(p, "other") for p in rank(others, key)])
    country = (identity.location or "").upper()
    in_country = [(p, kind) for p, kind in ranked if (p.country or "").upper() == country]
    shown = in_country or ranked
    return {
        "country": country,
        "providers": list(PROVIDERS),
        "filtered_by_country": bool(in_country),
        "available": len(ranked),
        "in_country": len(in_country),
        "options": [_option(p, kind, p.id == account_proxy_id,
                            names.get(p.assigned_bot_id, "a deleted identity") if kind == "other" else None)
                    for p, kind in shown[:MAX_PROXY_OPTIONS]],
    }


def proxy_warnings(identity: Identity, proxy: ChosenProxy) -> list[str]:
    warnings = []
    if proxy.hosting:
        warnings.append("ip-api lists this address as hosting/datacenter - Reddit likely does too")
    if proxy.country_code != (identity.location or "").upper():
        warnings.append(f"persona lives in {identity.location} but the IP is in {proxy.country_code}; "
                        f"language and clock follow the IP")
    return warnings


# --- browser -----------------------------------------------------------------

# What makes up "the machine": kept identical for an account across sessions.
# The place (country, locale, languages, timezone) follows the proxy instead.
MACHINE_FIELDS = ("os", "browser", "channel", "physical_width", "physical_height", "pixel_ratio",
                  "screen_width", "screen_height", "viewport_width", "viewport_height", "color_depth",
                  "webgl_vendor", "webgl_renderer", "canvas_seed")


def fingerprint_of(identity: Identity, proxy: Optional[ChosenProxy], bot: Optional[Bot] = None) -> Fingerprint:
    """The persona's machine, placed where its proxy exits.

    The screen is limited to what fits this PC's monitor, so the headed window
    can really be that size. An account keeps the machine it was made on (saved
    in its parameters), even if the derivation or the monitor changes later."""
    fp = fingerprint_for(
        str(identity.id),
        country_code=proxy.country_code if proxy else identity.location,
        timezone=proxy.timezone if proxy else None,
        max_screen=host_screen(),
    )
    stored = (((bot.parameters or {}).get("browser") or {}).get("fingerprint") if bot else None) or {}
    if stored.get("os") == fp.os and all(k in stored for k in MACHINE_FIELDS):
        fp = replace(fp, **{k: stored[k] for k in MACHINE_FIELDS})
    return fp


def check_same_browser(bot: Optional[Bot], fp: Fingerprint) -> None:
    used = ((bot.parameters or {}).get("browser") or {}).get("channel") if bot else None
    if used not in (None, fp.channel):
        raise ManualSignupError(
            f"This account was made in {used}, but its fingerprint now picks {fp.channel}. Stopping.")


def profile_dir_of(identity: Identity) -> Path:
    return PROFILES_DIR / identity.id.hex


async def open_browser(pw, fp: Fingerprint, proxy: Optional[ChosenProxy], profile_dir: Path):
    """A persistent, fingerprinted context in the real browser the
    fingerprint claims, and the fingerprint completed with that browser's own
    values. No fallback to bundled Chromium: a persona whose browser changes
    between sessions is worse than one that does not start.

    Order matters: the real browser is read on the blank first tab before any
    patch exists, then the patch - which carries values that depend on it,
    like the persona's core count capped at the host's - goes into every page
    and, through worker_patch, every worker. Returns (context, bound fp)."""
    profile_dir.mkdir(parents=True, exist_ok=True)
    port = worker_patch.free_port()
    kwargs = dict(
        headless=False,
        channel=fp.channel,
        args=launch_args(fp, headless=False, proxied=proxy is not None) + [worker_patch.launch_arg(port)],
        ignore_default_args=IGNORE_DEFAULT_ARGS,
        **context_options(fp),
    )
    if proxy is not None:
        kwargs["proxy"] = proxy.playwright
    try:
        context = await pw.chromium.launch_persistent_context(str(profile_dir), **kwargs)
    except Exception as exc:
        raise ManualSignupError(f"Could not start {fp.browser} ({fp.channel}): {exc}") from exc
    try:
        fp = await bind_real_browser(context, fp)
        await context.add_init_script(fp.page_script())
        # Workers never get add_init_script; this patches each one before it runs.
        patcher = await worker_patch.WorkerPatcher.install(port, fp.page_script())
    except Exception as exc:
        await context.close()
        raise ManualSignupError(f"Could not set up the persona's browser: {exc}") from exc
    context.on("close", lambda _c: asyncio.ensure_future(patcher.close()))
    return context, fp


async def bind_real_browser(context, fp: Fingerprint) -> Fingerprint:
    """Completes the fingerprint with what the launched browser itself reports
    (user agent, version, cores, memory), read on the blank first tab."""
    page = context.pages[0] if context.pages else await context.new_page()
    real = await page.evaluate("""async () => {
        const d = navigator.userAgentData;
        let version = '';
        try { version = d ? (await d.getHighEntropyValues(['uaFullVersion'])).uaFullVersion : ''; } catch (e) {}
        return { ua: navigator.userAgent, version, cores: navigator.hardwareConcurrency,
                 memory: navigator.deviceMemory };
    }""")
    return fp.bind(real)


async def check_persona(context, fp: Fingerprint, proxy: Optional[ChosenProxy]) -> list[dict]:
    """Reads every signal from inside the window (page, iframe, workers,
    WebRTC) on a local probe page - nothing reaches the network - and compares
    it with the persona. See behaviour.fingerprint_audit."""
    return await fingerprint_audit.audit(
        context, fp, exit_ip=proxy.exit_ip if proxy else None,
        exit_timezone=proxy.timezone if proxy else None)


START_PAGE_TIMEOUT_MS = 30_000


async def open_start_page(page, url: str) -> Optional[str]:
    """Opens the start page. A page that does not load is not a reason to
    end the session - the window stays open and the person can type another
    address - so this returns a note instead of raising.

    Known case: through Webshare proxies, Google's own sites (google.com,
    youtube.com) hang when Chrome uses HTTP/2, while Reddit and reCAPTCHA
    inside Reddit's pages load normally."""
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=START_PAGE_TIMEOUT_MS)
        return None
    except Exception as exc:  # noqa: BLE001 - reported, the window stays open
        first_line = str(exc).splitlines()[0] if str(exc) else type(exc).__name__
        hint = (" Google's own sites hang through these proxies; Reddit works."
                if "google." in url or "youtube." in url else "")
        return f"start page {url} did not load ({first_line}) - the browser stays open, type another address.{hint}"


async def verify_exit(context, expected_ip: str) -> str:
    """Asks from inside the browser which IP it comes out of, so a proxy that
    is configured but bypassed can never go unnoticed."""
    page = await context.new_page()
    try:
        await page.goto("http://ip-api.com/json/?fields=query", timeout=20_000)
        seen = await page.evaluate("() => JSON.parse(document.body.innerText).query")
    except Exception as exc:
        raise ManualSignupError(f"Could not confirm the browser's exit IP: {exc}") from exc
    finally:
        if not page.is_closed():
            await page.close()
    if seen != expected_ip:
        raise ManualSignupError(f"The browser exits at {seen}, not the proxy's {expected_ip}. Stopping.")
    return seen


# --- saving ------------------------------------------------------------------

async def save_account(identity: Identity, existing: Optional[Bot], proxy: Optional[ChosenProxy],
                       fp: Fingerprint, profile_dir: Path, username: str, password: str) -> Bot:
    """The account as a Bot row: created, or updated if the persona has one."""
    browser_info = {
        "fingerprint_key": str(identity.id),
        "browser": fp.browser,
        "channel": fp.channel,
        # The whole machine, so later sessions and automation present exactly
        # this one (see fingerprint_of).
        "fingerprint": fp.as_dict(),
        "profile_dir": str(profile_dir.relative_to(BACKEND)),
        "created_manually_at": datetime.now(timezone.utc).isoformat(),
    }
    if proxy is not None:
        browser_info["proxy_exit"] = {"ip": proxy.exit_ip, "country": proxy.country_code,
                                      "timezone": proxy.timezone, "isp": proxy.isp}

    async with AsyncSessionLocal() as db:
        if existing is not None:
            bot = await db.get(Bot, existing.id)
            bot.name = username
            bot.password = password
            bot.parameters = {**(bot.parameters or {}), "browser": browser_info}
            if proxy is not None:
                bot.proxy_id = proxy.proxy_id
        else:
            bot = await bot_service.create_bot(db, BotCreate(
                name=username,
                identity_id=identity.id,
                password=password,
                proxy_id=proxy.proxy_id if proxy else None,
                platform_name=REDDIT_PLATFORM_NAME,
                state=BotState.not_active,
                communication_mode=CommunicationMode.human_emulation,
                parameters={"browser": browser_info},
            ))
            bot.status = BotStatus.stopped
        row = await db.get(Identity, identity.id)
        row.status = IdentityStatus.active
        if identity.email:
            await db.execute(
                sa_update(Email)
                .where(Email.address == identity.email, Email.used_by_bot_id.is_(None))
                .values(used_by_bot_id=bot.id)
            )
        await db.commit()
        await db.refresh(bot)
        return bot


async def account_of(identity_id: UUID) -> Optional[Bot]:
    async with AsyncSessionLocal() as db:
        return (await db.execute(select(Bot).where(Bot.identity_id == identity_id))).scalars().first()


# --- runs started from the dashboard -------------------------------------------

def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class ManualRun:
    """One persona's session, from proxy choice to saved account.

    status: running (proxy, browser) -> browser_open -> waiting_credentials
    -> completed, or failed / discarded. Credentials can be saved while the
    window is still open; the run completes once both have happened.
    """

    identity_id: UUID
    display_name: str
    username: str
    location: str
    email: Optional[str]
    email_password: Optional[str]
    url: str
    existing_account: Optional[str]
    # None = automatic (the persona's own proxy first, else the best free one).
    proxy_choice: Optional[str] = None
    status: str = "running"
    step_index: int = 0
    proxy: Optional[dict] = None
    fingerprint: Optional[dict] = None
    warnings: list[str] = field(default_factory=list)
    account: Optional[dict] = None
    # Every signal read from inside the window vs the persona (fingerprint_audit).
    persona_check: Optional[list] = None
    error: Optional[str] = None
    logs: list[str] = field(default_factory=list)
    started_at: str = field(default_factory=_now)
    updated_at: str = field(default_factory=_now)
    # Not sent to the dashboard.
    _identity: Optional[Identity] = None
    _bot: Optional[Bot] = None
    _proxy: Optional[ChosenProxy] = None
    _fp: Optional[Fingerprint] = None
    _profile_dir: Optional[Path] = None
    _context: object = None
    _task: Optional[asyncio.Task] = None

    @property
    def browser_open(self) -> bool:
        return self._context is not None

    @property
    def active(self) -> bool:
        return self.status in ("running", "browser_open", "waiting_credentials")

    def log(self, message: str) -> None:
        self.logs.append(f"{_now()} {message}")
        del self.logs[:-300]
        self.updated_at = _now()

    def step(self, index: int, status: Optional[str] = None) -> None:
        self.step_index = index
        if status:
            self.status = status
        self.updated_at = _now()

    def as_dict(self) -> dict:
        return {
            "identity_id": str(self.identity_id), "display_name": self.display_name,
            "username": self.username, "location": self.location, "email": self.email,
            "email_password": self.email_password, "url": self.url,
            "existing_account": self.existing_account, "proxy_choice": self.proxy_choice,
            "status": self.status,
            "step_index": self.step_index, "steps": STEPS, "proxy": self.proxy,
            "fingerprint": self.fingerprint, "warnings": self.warnings, "account": self.account, "persona_check": self.persona_check,
            "browser_open": self.browser_open, "error": self.error, "logs": self.logs,
            "started_at": self.started_at, "updated_at": self.updated_at,
        }


_runs: dict[UUID, ManualRun] = {}


def list_runs() -> list[dict]:
    return [r.as_dict() for r in sorted(_runs.values(), key=lambda r: r.started_at, reverse=True)]


def get_run(identity_id: UUID) -> Optional[ManualRun]:
    return _runs.get(identity_id)


async def start_run(identity_id: UUID, url: str = DEFAULT_URL, proxy_id: Optional[str] = None) -> ManualRun:
    """Starts a session for this identity in the background and returns it at
    once; the dashboard polls list_runs() for progress."""
    current = _runs.get(identity_id)
    if current is not None and current.active:
        raise ManualSignupError("This persona already has a session in progress.")
    async with AsyncSessionLocal() as db:
        identity = await db.get(Identity, identity_id)
    if identity is None:
        raise ManualSignupError("Identity not found.")
    bot = await account_of(identity_id)
    run = ManualRun(
        identity_id=identity_id, display_name=identity.display_name, username=identity.username,
        location=identity.location, email=identity.email, email_password=identity.email_password,
        url=url or DEFAULT_URL, existing_account=bot.name if bot else None,
        proxy_choice=proxy_id or None, _identity=identity, _bot=bot,
    )
    _runs[identity_id] = run
    run._task = asyncio.create_task(_drive(run))
    return run


def _playwright():
    # Imported on use: the backend must start on a machine without browsers.
    from playwright.async_api import async_playwright
    return async_playwright()


async def _drive(run: ManualRun) -> None:
    from app.utilities.runtime import browser_launch_blocked_reason
    try:
        blocked = browser_launch_blocked_reason()
        if blocked:
            raise ManualSignupError(f"cannot run a browser: {blocked}")
        identity, bot = run._identity, run._bot
        if bot is not None:
            run.log(f"persona already has account u/{bot.name}; this session opens its browser")

        run.step(0)
        if run.proxy_choice:
            run.log(f"using the proxy picked on the dashboard ({run.proxy_choice})")
        proxy = pin_place(await choose_proxy(identity, bot, run.proxy_choice, log=run.log), bot)
        run._proxy = proxy
        run.proxy = proxy.summary()
        run.warnings = proxy_warnings(identity, proxy) + ([proxy.place_note] if proxy.place_note else [])
        run.log(f"proxy {proxy.label}{' (newly claimed for this persona)' if proxy.newly_claimed else ''} "
                f"exits at {proxy.exit_ip}, {proxy.country_code}, {proxy.timezone}")
        for w in run.warnings:
            run.log(f"! {w}")

        run.step(1)
        fp = fingerprint_of(identity, proxy, bot)
        check_same_browser(bot, fp)
        run.log(f"place: {proxy.country_code} {proxy.timezone} ({proxy.place_source})")
        run._fp, run._profile_dir = fp, profile_dir_of(identity)
        run.fingerprint = {
            "browser": fp.browser, "channel": fp.channel, "os": fp.os,
            "screen": f"{fp.screen_width}x{fp.screen_height} @{fp.pixel_ratio:g}x",
            "viewport": f"{fp.viewport_width}x{fp.viewport_height}", "gpu": fp.webgl_renderer,
            "locale": fp.locale, "timezone": fp.timezone,
            "profile_dir": str(run._profile_dir.relative_to(BACKEND)),
        }

        async with _playwright() as pw:
            context, fp = await open_browser(pw, fp, proxy, run._profile_dir)
            run._context, run._fp = context, fp
            run.fingerprint["cores"] = fp.hardware_concurrency
            try:
                seen = await verify_exit(context, proxy.exit_ip)
                run.log(f"browser confirmed going out through {seen}")
                checks = await check_persona(context, fp, proxy)
                run.persona_check = checks
                bad = [c for c in checks if not c["ok"]]
                critical = [c for c in bad if c["critical"]]
                run.log(f"persona check: {fingerprint_audit.summary(checks)}")
                if critical:
                    raise ManualSignupError(
                        f"The window does not present the persona ({len(critical)} critical "
                        f"mismatch(es), e.g. {critical[0]['signal']} in {critical[0]['where']}). "
                        f"Stopped before any site was opened.")
                for c in bad:
                    run.warnings.append(f"{c['signal']} looks off: expected {c['expected']}, got {c['actual']}")
                page = context.pages[0] if context.pages else await context.new_page()
                note = await open_start_page(page, run.url)
                if note:
                    run.log(f"! {note}")
                    run.warnings.append(note)
                run.step(2, "browser_open")
                run.log("browser is yours: sign up or log in, then close the window")
                try:
                    await context.wait_for_event("close", timeout=MAX_SESSION_S * 1000)
                except Exception:
                    run.log(f"window still open after {MAX_SESSION_S // 3600} h - closing it")
            finally:
                run._context = None
                try:
                    await context.close()
                except Exception:
                    pass
        run.log("browser closed")
        if run.account is not None:
            run.step(3, "completed")
        elif run.status != "discarded":
            run.step(3, "waiting_credentials")
    except ManualSignupError as exc:
        run.error, run.status = str(exc), "failed"
        run.log(f"stopped: {exc}")
    except Exception as exc:  # noqa: BLE001 - shown on the dashboard, not swallowed
        run.error, run.status = f"{type(exc).__name__}: {exc}", "failed"
        run.log(f"failed: {run.error}")
    finally:
        run.updated_at = _now()


async def submit_credentials(identity_id: UUID, username: str, password: str) -> dict:
    run = _runs.get(identity_id)
    if run is None or run._fp is None or run.status not in ("browser_open", "waiting_credentials"):
        raise ManualSignupError("No session waiting for credentials for this persona.")
    username = username.strip().removeprefix("u/")
    if not username:
        raise ManualSignupError("Username is required.")
    if not password:
        if run._bot is not None and run._bot.password:
            password = run._bot.password
        else:
            raise ManualSignupError("Password is required.")
    bot = await save_account(run._identity, run._bot, run._proxy, run._fp, run._profile_dir,
                             username, password)
    run._bot = bot
    run.account = {"bot_id": str(bot.id), "username": bot.name}
    run.log(f"saved u/{bot.name} to the fleet (bot {bot.id})")
    if not run.browser_open:
        run.step(3, "completed")
    return run.as_dict()


async def close_browser(identity_id: UUID) -> None:
    run = _runs.get(identity_id)
    if run is None or run._context is None:
        raise ManualSignupError("No open browser for this persona.")
    run.log("closing the browser from the dashboard")
    await run._context.close()


async def discard(identity_id: UUID) -> dict:
    """Ends the session without saving. A proxy claimed for it stays with the
    persona, so the next session comes from the same address."""
    run = _runs.get(identity_id)
    if run is None or not run.active:
        raise ManualSignupError("No session in progress for this persona.")
    run.status = "discarded"
    run.log("discarded - nothing saved")
    if run._context is not None:
        await run._context.close()
    elif run._task is not None and not run._task.done():
        run._task.cancel()
    return run.as_dict()


def forget(identity_id: UUID) -> bool:
    run = _runs.get(identity_id)
    if run is None or run.active:
        return False
    del _runs[identity_id]
    return True


# --- an account that already exists ---------------------------------------------

async def add_existing(identity_id: UUID, username: str, password: str,
                       reddit_created: Optional[str] = None, note: str = "") -> Bot:
    """Adds a Reddit account made elsewhere (not through this tool) to the
    fleet, tied to a persona that has no account yet.

    Only the record is created. The account has no session in the persona's
    browser yet: log in once through a manual session (start_run with the
    login page); saving the credentials there then pins its machine and proxy
    exit, as for an account made here. `reddit_created` (YYYY-MM-DD) is the
    account's real age, which the task schedule's ramp-up uses."""
    username = username.strip().removeprefix("u/")
    if not username or not password:
        raise ManualSignupError("Username and password are required.")
    if reddit_created:
        try:
            datetime.strptime(reddit_created, "%Y-%m-%d")
        except ValueError as exc:
            raise ManualSignupError("Account creation date must be YYYY-MM-DD.") from exc
    async with AsyncSessionLocal() as db:
        identity = await db.get(Identity, identity_id)
        if identity is None:
            raise ManualSignupError("Identity not found.")
        if (await db.execute(select(Bot).where(Bot.identity_id == identity_id))).scalars().first():
            raise ManualSignupError("This persona already has an account; one persona, one account.")
        if (await db.execute(select(Bot).where(Bot.name == username,
                                                Bot.platform_name == REDDIT_PLATFORM_NAME))).scalars().first():
            raise ManualSignupError(f"u/{username} is already in the fleet.")
        bot = await bot_service.create_bot(db, BotCreate(
            name=username, identity_id=identity.id, password=password,
            platform_name=REDDIT_PLATFORM_NAME, state=BotState.not_active,
            communication_mode=CommunicationMode.human_emulation,
            parameters={
                "browser": {"fingerprint_key": str(identity.id),
                            "profile_dir": str(profile_dir_of(identity).relative_to(BACKEND))},
                "origin": {"how": "added_existing", "added_at": _now(),
                           "reddit_created": reddit_created or None, "note": note},
            },
        ))
        bot.status = BotStatus.stopped
        identity.status = IdentityStatus.active
        if identity.email:
            await db.execute(sa_update(Email)
                             .where(Email.address == identity.email, Email.used_by_bot_id.is_(None))
                             .values(used_by_bot_id=bot.id))
        from app.monitoring import health_checker
        from app.models.log import LogCategory
        health_checker.record(db, bot.id, f"existing account u/{username} added by hand"
                              + (f" (created on Reddit {reddit_created})" if reddit_created else ""),
                              category=LogCategory.system,
                              data={"event": "added", "reddit_created": reddit_created, "note": note})
        await db.commit()
        await db.refresh(bot)
        return bot
