"""Figures for U1: how people and our attempts move between the same two points.

    .venv/Scripts/python.exe -m research.human_behaviour.figures

Writes to research/human_behaviour/results/figures/:
  u1_drahy.(svg|png|pdf)   40 movements per generator, each rotated and scaled
                           so it runs from (0,0) to (1,0); the dashed line is
                           the straight path. Shows how much each one bows.
  u1_vrchol.(svg|png|pdf)  distribution of the speed-peak position for each of
                           our attempts against people's: where in the movement
                           the hand is fastest.

Same data and seed as the U1 test: SapiMouse users 101-120, and every generator
draws its movement between the start and end point of a human one. Every number
shown is one of the classifier's own features (resampled to 16 ms), so the
medians match the U1 table.
"""
from __future__ import annotations

import asyncio
import math
import random
import statistics
from pathlib import Path

from app.behaviour.evaluation.mouse_features import FEATURE_NAMES, features
from research.human_behaviour.baselines.pointing import generate
from research.human_behaviour.data import sapimouse

OUT = Path(__file__).resolve().parent / "results" / "figures"
SEED = 20261204
N = 1500          # strokes per generator, as in the full U1 run
N_PATHS = 40      # movements drawn per small multiple
MIN_DIST = 150.0  # px; very short strokes say little about the shape
BINS = 20

# name, label, colour (validated: dataviz validate_palette.js, light surface)
SERIES = [
    ("human", "Človek (SapiMouse)", "#4d4d4d"),
    ("ours_v0_bezier", "Pokus 0: Bézierova krivka", "#257de0"),
    ("ours_v1_minjerk", "Pokus 1: minimálne trhnutie", "#f47230"),
    ("ours_v2_siglog", "Pokus 2: sigma-lognormálny", "#00b894"),
]
TEXT, TEXT2, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
FONT = "font-family='Segoe UI, Helvetica, Arial, sans-serif'"


def collect() -> tuple[dict[str, list], dict[str, list]]:
    """Strokes and their feature vectors per generator, paired as in U1."""
    rng = random.Random(SEED)
    human = sapimouse.held_out_strokes()
    rng.shuffle(human)
    strokes: dict[str, list] = {name: [] for name, _, _ in SERIES}
    feats: dict[str, list] = {name: [] for name, _, _ in SERIES}
    for _, stroke in human[:N]:
        v = features(stroke)
        if v is None:
            continue
        strokes["human"].append(stroke)
        feats["human"].append(v)
        start, end = (stroke[0][1], stroke[0][2]), (stroke[-1][1], stroke[-1][2])
        for name, _, _ in SERIES[1:]:
            s = generate(name, start, end, rng)
            g = features(s)
            if g is None:
                continue
            strokes[name].append(s)
            feats[name].append(g)
    return strokes, feats


def column(feats, name: str) -> list[float]:
    i = FEATURE_NAMES.index(name)
    return [v[i] for v in feats]


def normalise(stroke) -> list[tuple[float, float]]:
    x0, y0 = stroke[0][1], stroke[0][2]
    x1, y1 = stroke[-1][1], stroke[-1][2]
    d = math.hypot(x1 - x0, y1 - y0)
    a = -math.atan2(y1 - y0, x1 - x0)
    ca, sa = math.cos(a), math.sin(a)
    return [(((x - x0) * ca - (y - y0) * sa) / d, ((x - x0) * sa + (y - y0) * ca) / d)
            for _, x, y in stroke]


def fmt(x: float, nd: int = 2) -> str:
    return f"{x:.{nd}f}".replace(".", ",")


def svg_open(w: int, h: int) -> list[str]:
    return [f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}' {FONT}>",
            f"<rect width='{w}' height='{h}' fill='#ffffff'/>"]


def svg_paths(strokes, feats) -> str:
    W, H = 1100, 330
    cols, pad, top = 4, 24, 70
    cw = (W - pad * (cols + 1)) / cols
    ch = H - top - 30
    ymax = 0.35
    parts = svg_open(W, H)
    for c, (name, label, colour) in enumerate(SERIES):
        x0 = pad + c * (cw + pad)
        sx = lambda u: x0 + 10 + u * (cw - 20)
        sy = lambda v: top + ch / 2 - v / ymax * (ch / 2)
        straight = statistics.median(column(feats[name], "straightness"))
        parts.append(f"<text x='{x0}' y='26' font-size='15' font-weight='600' fill='{TEXT}'>{label}</text>")
        parts.append(f"<text x='{x0}' y='48' font-size='13' fill='{TEXT2}'>priamosť (medián) {fmt(straight)}</text>")
        parts.append(f"<clipPath id='clip{c}'><rect x='{x0}' y='{top}' width='{cw}' height='{ch}'/></clipPath>")
        parts.append(f"<rect x='{x0}' y='{top}' width='{cw}' height='{ch}' fill='none' stroke='{GRID}'/>")
        parts.append(f"<line x1='{sx(0)}' y1='{sy(0)}' x2='{sx(1)}' y2='{sy(0)}' stroke='{TEXT2}' "
                     f"stroke-width='1' stroke-dasharray='4 4'/>")
        parts.append(f"<g clip-path='url(#clip{c})'>")
        drawn = 0
        for s in strokes[name]:
            if math.hypot(s[-1][1] - s[0][1], s[-1][2] - s[0][2]) < MIN_DIST:
                continue
            pts = " ".join(f"{sx(u):.1f},{sy(v):.1f}" for u, v in normalise(s))
            parts.append(f"<polyline points='{pts}' fill='none' stroke='{colour}' stroke-width='1.2' "
                         f"stroke-opacity='0.45' stroke-linejoin='round'/>")
            drawn += 1
            if drawn >= N_PATHS:
                break
        parts.append("</g>")
        parts.append(f"<circle cx='{sx(0)}' cy='{sy(0)}' r='4' fill='{TEXT}'/>")
        parts.append(f"<circle cx='{sx(1)}' cy='{sy(0)}' r='4' fill='{TEXT}'/>")
    parts.append(f"<text x='{pad}' y='{H - 8}' font-size='12' fill='{TEXT2}'>Každý panel: {N_PATHS} pohybov "
                 "otočených a zmenšených tak, aby viedli zo začiatku (vľavo) do cieľa (vpravo). "
                 "Prerušovaná čiara = priama dráha.</text>")
    parts.append("</svg>")
    return "\n".join(parts)


def shares(values: list[float]) -> list[float]:
    counts = [0] * BINS
    for v in values:
        counts[min(BINS - 1, max(0, int(v * BINS)))] += 1
    return [c / len(values) for c in counts]


def svg_peak(feats) -> str:
    W, H = 1100, 360
    cols, pad, top, bottom = 3, 30, 78, 64
    cw = (W - pad * (cols + 1)) / cols
    ch = H - top - bottom
    human = column(feats["human"], "peak_position")
    hs = shares(human)
    all_shares = [hs] + [shares(column(feats[n], "peak_position")) for n, _, _ in SERIES[1:]]
    ymax = math.ceil(max(max(s) for s in all_shares) * 10) / 10
    parts = svg_open(W, H)
    for c, (name, label, colour) in enumerate(SERIES[1:]):
        x0 = pad + c * (cw + pad)
        sx = lambda u: x0 + u * cw
        sy = lambda v: top + ch - v / ymax * ch
        vals = column(feats[name], "peak_position")
        parts.append(f"<text x='{x0}' y='26' font-size='15' font-weight='600' fill='{TEXT}'>{label}</text>")
        parts.append(f"<text x='{x0}' y='48' font-size='13' fill='{TEXT2}'>medián {fmt(statistics.median(vals))}"
                     f" · ľudia {fmt(statistics.median(human))}</text>")
        for k in range(0, int(round(ymax * 10)) + 1):
            v = k / 10
            parts.append(f"<line x1='{x0}' y1='{sy(v)}' x2='{x0 + cw}' y2='{sy(v)}' stroke='{GRID}'/>")
            if c == 0:
                parts.append(f"<text x='{x0 - 6}' y='{sy(v) + 4}' font-size='11' fill='{TEXT2}' "
                             f"text-anchor='end'>{int(v * 100)} %</text>")
        bw = cw / BINS
        for i, s in enumerate(shares(vals)):
            if s <= 0:
                continue
            parts.append(f"<rect x='{sx(i / BINS) + 1:.1f}' y='{sy(s):.1f}' width='{bw - 2:.1f}' "
                         f"height='{sy(0) - sy(s):.1f}' rx='2' fill='{colour}'/>")
        step = []
        for i, s in enumerate(hs):
            step += [f"{sx(i / BINS):.1f},{sy(s):.1f}", f"{sx((i + 1) / BINS):.1f},{sy(s):.1f}"]
        parts.append(f"<polyline points='{' '.join(step)}' fill='none' stroke='#ffffff' stroke-width='4'/>")
        parts.append(f"<polyline points='{' '.join(step)}' fill='none' stroke='{SERIES[0][2]}' stroke-width='2'/>")
        parts.append(f"<line x1='{x0}' y1='{sy(0)}' x2='{x0 + cw}' y2='{sy(0)}' stroke='{TEXT2}'/>")
        for u in (0, 0.5, 1):
            parts.append(f"<text x='{sx(u)}' y='{sy(0) + 18}' font-size='11' fill='{TEXT2}' "
                         f"text-anchor='middle'>{fmt(u, 1)}</text>")
    parts.append(f"<text x='{W / 2}' y='{H - 26}' font-size='13' fill='{TEXT}' text-anchor='middle'>"
                 "poloha vrcholu rýchlosti (podiel trvania pohybu)</text>")
    lx = pad
    parts.append(f"<line x1='{lx}' y1='{H - 8}' x2='{lx + 22}' y2='{H - 8}' stroke='{SERIES[0][2]}' stroke-width='2'/>")
    parts.append(f"<text x='{lx + 28}' y='{H - 4}' font-size='12' fill='{TEXT2}'>človek (SapiMouse 101–120)"
                 f" · stĺpce = pokus · {len(human)} pohybov na generátor</text>")
    parts.append("</svg>")
    return "\n".join(parts)


async def render(name: str, svg: str) -> None:
    from playwright.async_api import async_playwright
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
    w = int(svg.split("width='")[1].split("'")[0])
    h = int(svg.split("height='")[1].split("'")[0])
    html = f"<html><body style='margin:0'>{svg}</body></html>"
    async with async_playwright() as p:
        try:
            browser = await p.chromium.launch()
        except Exception:
            browser = await p.chromium.launch(channel="chrome")
        page = await browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        await page.set_content(html)
        await page.locator("svg").screenshot(path=str(OUT / f"{name}.png"))
        await page.pdf(path=str(OUT / f"{name}.pdf"), width=f"{w}px", height=f"{h}px",
                       print_background=True, page_ranges="1")
        await browser.close()


def main() -> None:
    if not sapimouse.available():
        raise SystemExit("SapiMouse not found - see bot_model/README.md")
    OUT.mkdir(parents=True, exist_ok=True)
    strokes, feats = collect()
    asyncio.run(render("u1_drahy", svg_paths(strokes, feats)))
    asyncio.run(render("u1_vrchol", svg_peak(feats)))
    print("written to", OUT)


if __name__ == "__main__":
    main()
