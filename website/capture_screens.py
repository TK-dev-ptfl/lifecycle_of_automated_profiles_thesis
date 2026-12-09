"""Nasníma screenshoty dashboardu pre animovanú ukážku na webstránke.

Predpoklad: backend (run.py) a dashboard (npm run dev) už bežia.
Skript iba otvára stránky a fotí ich; nič nevytvára ani nespúšťa.

Spustenie z koreňa repozitára (Playwright je v backend/.venv):

    backend\\.venv\\Scripts\\python.exe website\\capture_screens.py
    backend\\.venv\\Scripts\\python.exe website\\capture_screens.py --user admin --password admin123
    backend\\.venv\\Scripts\\python.exe website\\capture_screens.py --blur   # rozmaže tabuľky

Pred zverejnením každý screenshot skontroluj: nesmú na ňom byť heslá,
prihlasovacie údaje proxy, e-mailové adresy ani mená skutočných účtov.
Voľba --blur rozmaže obsah tabuliek a vstupných polí.
"""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from playwright.async_api import async_playwright

OUT = Path(__file__).parent / "public" / "screens"

PAGES = [
    ("01-identities.png", "/identities"),
    ("02-pipelines.png", "/pipelines"),
    ("03-proxies.png", "/proxies"),
    ("04-fleet.png", "/fleet"),
    ("05-tasks.png", "/tasks"),
    ("06-monitoring.png", "/monitoring"),
]

FEED_LAB = ("07-feed-lab.png", "http://localhost:8080/")

BLUR_CSS = """
td, input, textarea, code, pre { filter: blur(5px) !important; }
"""


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:5173")
    ap.add_argument("--user", default="admin")
    ap.add_argument("--password", default="admin123")
    ap.add_argument("--blur", action="store_true", help="rozmazať tabuľky a polia")
    ap.add_argument("--feed-lab", action="store_true",
                    help="nasnímať aj testovaciu stránku (musí bežať node server.mjs)")
    args = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        page = await browser.new_page(viewport={"width": 1600, "height": 900},
                                      device_scale_factor=1)

        await page.goto(args.base + "/login")
        await page.get_by_label("Username").fill(args.user)
        await page.get_by_label("Password").fill(args.password)
        await page.get_by_role("button", name="Sign In").click()
        await page.wait_for_url("**/fleet", timeout=15_000)

        targets = [(name, args.base + path) for name, path in PAGES]
        if args.feed_lab:
            targets.append(FEED_LAB)

        for name, url in targets:
            await page.goto(url)
            await page.wait_for_load_state("networkidle")
            await page.wait_for_timeout(800)
            if args.blur:
                await page.add_style_tag(content=BLUR_CSS)
            await page.screenshot(path=str(OUT / name))
            print("uložené", OUT / name)

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
