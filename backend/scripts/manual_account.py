"""Drive a browser by hand as one persona, then save the Reddit account it made.

    cd backend
    .venv/Scripts/python.exe scripts/manual_account.py            # pick from a list
    .venv/Scripts/python.exe scripts/manual_account.py --persona laura_schulz31
    .venv/Scripts/python.exe scripts/manual_account.py --list

The terminal version of Pipelines → Reddit → Manual Creation on the dashboard.
Both run app.pipelines.reddit.manual, which documents what is set up: the
persona's proxy (one account, one IP), its fingerprint in real Chrome or Edge,
and its persistent browser profile under backend/browser_profiles/.

When you close the window, the script asks for the Reddit username and
password you used and saves them to the fleet. Leave the username empty to
save nothing.
"""
from __future__ import annotations

import argparse
import asyncio
import getpass
import os
import sys
from pathlib import Path
from typing import Optional

BACKEND = Path(__file__).resolve().parents[1]
# The app's settings read .env and the SQLite path relative to the working
# directory, so the script behaves the same wherever it is started from.
os.chdir(BACKEND)
sys.path.insert(0, str(BACKEND))

from sqlalchemy import select  # noqa: E402

from app.database import AsyncSessionLocal  # noqa: E402
from app.models import Bot, Identity  # noqa: E402
from app.pipelines.reddit import manual  # noqa: E402


async def load_personas() -> list[tuple[Identity, Optional[Bot]]]:
    async with AsyncSessionLocal() as db:
        identities = (await db.execute(select(Identity).order_by(Identity.username))).scalars().all()
        bots = (await db.execute(select(Bot).where(Bot.identity_id.is_not(None)))).scalars().all()
    by_identity = {b.identity_id: b for b in bots}
    return [(i, by_identity.get(i.id)) for i in identities]


def print_personas(personas: list[tuple[Identity, Optional[Bot]]]) -> None:
    print(f"\n  #  {'username':<24}{'name':<20}{'loc':<5}{'age':<5}{'email':<34}reddit account")
    for n, (i, bot) in enumerate(personas, 1):
        account = bot.name if bot else "-"
        print(f"{n:>3}  {i.username:<24}{i.display_name[:19]:<20}{i.location:<5}{i.age:<5}"
              f"{(i.email or '- (no mailbox)')[:33]:<34}{account}")
    print()


async def pick_persona(wanted: Optional[str]) -> tuple[Identity, Optional[Bot]]:
    personas = await load_personas()
    if not personas:
        raise SystemExit("No identities in the database. Generate some on the Identities page first.")
    if wanted:
        for identity, bot in personas:
            if wanted in (identity.username, str(identity.id), identity.id.hex):
                return identity, bot
        raise SystemExit(f"No identity with username or id {wanted!r}. Run with --list to see them.")

    print_personas(personas)
    while True:
        answer = (await asyncio.to_thread(input, "Persona number or username: ")).strip()
        if answer.isdigit() and 1 <= int(answer) <= len(personas):
            return personas[int(answer) - 1]
        for identity, bot in personas:
            if answer == identity.username:
                return identity, bot
        print("  not in the list, try again")


async def main(args: argparse.Namespace) -> None:
    if args.list:
        print_personas(await load_personas())
        return

    identity, bot = await pick_persona(args.persona)
    print(f"\nPersona: {identity.display_name} (@{identity.username}), {identity.age}, {identity.location}")
    if identity.email:
        print(f"  mailbox:  {identity.email}   password: {identity.email_password or '-'}")
    else:
        print("  mailbox:  none - this identity's email pipeline never finished")
    if bot is not None:
        print(f"  reddit:   already has account u/{bot.name} - this session logs in as it")

    proxy = None
    if args.no_proxy:
        print("\n  ! --no-proxy: going out on THIS MACHINE's own IP.\n")
    else:
        proxy = manual.pin_place(
            await manual.choose_proxy(identity, bot, args.proxy_id, log=lambda m: print(f"  {m}")), bot)
        print(f"Proxy: {proxy.label}{'  [newly claimed for this persona]' if proxy.newly_claimed else ''}")
        print(f"  exits at {proxy.exit_ip}, {proxy.country_code}, {proxy.timezone} ({proxy.place_source}), {proxy.isp}")
        if proxy.place_note:
            print(f"  ! {proxy.place_note}")
        for warning in manual.proxy_warnings(identity, proxy):
            print(f"  ! {warning}")

    fp = manual.fingerprint_of(identity, proxy, bot)
    manual.check_same_browser(bot, fp)
    profile_dir = manual.profile_dir_of(identity)
    print(f"Machine: {fp.browser} on {fp.os}, screen {fp.screen_width}x{fp.screen_height} "
          f"@{fp.pixel_ratio:g}x, viewport {fp.viewport_width}x{fp.viewport_height}, "
          f"{fp.locale}, {fp.timezone}")
    print(f"  GPU {fp.webgl_renderer}")
    print(f"  profile {profile_dir.relative_to(BACKEND)}")

    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        context, fp = await manual.open_browser(pw, fp, proxy, profile_dir)
        try:
            if proxy is not None:
                print(f"Browser confirmed going out through {await manual.verify_exit(context, proxy.exit_ip)}.")
            checks = await manual.check_persona(context, fp, proxy)
            print("Persona check: " + manual.fingerprint_audit.summary(checks))
            if any(not c["ok"] and c["critical"] for c in checks):
                raise manual.ManualSignupError("The window does not present the persona; stopped before any site was opened.")
            page = context.pages[0] if context.pages else await context.new_page()
            note = await manual.open_start_page(page, args.url)
            if note:
                print(f"  ! {note}")
            print("\nThe browser is yours. Close the window when you are done.\n")
            await context.wait_for_event("close", timeout=0)
        finally:
            try:
                await context.close()
            except Exception:
                pass

    print("Browser closed.")
    default = bot.name if bot else ""
    prompt = f"Reddit username{f' [{default}]' if default else ''} (empty = save nothing): "
    username = (await asyncio.to_thread(input, prompt)).strip().removeprefix("u/") or default
    if not username:
        print("Nothing saved. The proxy (if newly claimed) stays with this persona for next time.")
        return
    password = await asyncio.to_thread(getpass.getpass, "Reddit password (hidden): ")
    if not password and bot is not None:
        password = bot.password or ""
    if not password:
        print("No password given; nothing saved.")
        return

    saved = await manual.save_account(identity, bot, proxy, fp, profile_dir, username, password)
    print(f"Saved u/{saved.name} to the fleet (bot {saved.id}), linked to @{identity.username}"
          f"{f' and proxy {proxy.exit_ip}' if proxy else ''}.")


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--persona", help="identity username or id (skips the menu)")
    parser.add_argument("--list", action="store_true", help="list personas and exit")
    parser.add_argument("--url", default=manual.DEFAULT_URL, help=f"page to open (default {manual.DEFAULT_URL})")
    parser.add_argument("--proxy-id", help="use this proxy (must be the persona's or still free)")
    parser.add_argument("--no-proxy", action="store_true", help="go out on this machine's own IP")
    return parser.parse_args(argv)


if __name__ == "__main__":
    try:
        asyncio.run(main(parse_args()))
    except manual.ManualSignupError as exc:
        raise SystemExit(str(exc))
    except KeyboardInterrupt:
        print("\nInterrupted; nothing saved.")
