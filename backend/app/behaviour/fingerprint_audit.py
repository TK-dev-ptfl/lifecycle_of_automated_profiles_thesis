"""Checks that a launched browser really presents a Fingerprint - measured from
inside the browser, the way a site would see it, not taken from our settings.

A site sees the machine through several doors, and checking that they agree is
cheap, so every value is read through each of them:

    page            the top document
    iframe          a same-origin child frame
    worker          a dedicated worker (blob URL)
    shared_worker   a shared worker (blob URL)
    headers         what the browser actually sent over the network
    webrtc          which addresses WebRTC would hand a page

The probe page is served by a Playwright route on a reserved domain (.invalid
can never resolve), so it is a secure https origin without any request leaving
the machine, and nothing about it reaches the proxy or the network.

audit() returns a list of checks: {"signal", "where", "expected", "actual",
"ok", "critical"}. Critical checks are the ones that expose the real machine,
place or automation (GPU, language, clock, WebRTC, webdriver...); the rest are
geometry that is only implausible, not identifying. A check that cannot be read
(an API missing in that context) is left out rather than failed.
"""
from __future__ import annotations

import json
from typing import Any, Optional

from app.behaviour.fingerprint import _TASKBAR_PX as TASKBAR_PX, Fingerprint

AUDIT_ORIGIN = "https://persona-check.invalid"

# Runs in the page, the iframe and both workers; returns plain JSON.
_COLLECT = r"""
async function collect() {
  const nav = self.navigator || {};
  const out = {
    ua: nav.userAgent, platform: nav.platform, language: nav.language,
    languages: nav.languages ? Array.from(nav.languages) : null,
    cores: nav.hardwareConcurrency, memory: nav.deviceMemory ?? null,
    webdriver: nav.webdriver ?? null,
    timezone: Intl.DateTimeFormat().resolvedOptions().timeZone,
    intl_locale: Intl.DateTimeFormat().resolvedOptions().locale,
    tz_offset: new Date(2026, 0, 15).getTimezoneOffset(),
  };
  try {
    const d = nav.userAgentData;
    if (d) {
      out.brands = d.brands.map(b => b.brand + '/' + b.version).sort().join(',');
      out.ua_platform = d.platform;
      const hi = await d.getHighEntropyValues(['platformVersion', 'architecture', 'uaFullVersion']);
      out.ua_full_version = hi.uaFullVersion;
    }
  } catch (e) {}
  try {
    const canvas = typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(1, 1) : document.createElement('canvas');
    const gl = canvas.getContext('webgl');
    const ext = gl && gl.getExtension('WEBGL_debug_renderer_info');
    if (ext) {
      out.webgl_vendor = gl.getParameter(ext.UNMASKED_VENDOR_WEBGL);
      out.webgl_renderer = gl.getParameter(ext.UNMASKED_RENDERER_WEBGL);
    }
  } catch (e) {}
  if (typeof screen !== 'undefined' && typeof window !== 'undefined') {
    Object.assign(out, {
      screen: screen.width + 'x' + screen.height,
      avail: screen.availWidth + 'x' + screen.availHeight,
      color_depth: screen.colorDepth, pixel_depth: screen.pixelDepth,
      dpr: window.devicePixelRatio,
      inner: innerWidth + 'x' + innerHeight, outer: outerWidth + 'x' + outerHeight,
    });
    try {
      const c = document.createElement('canvas'); c.width = 120; c.height = 30;
      const x = c.getContext('2d');
      x.textBaseline = 'top'; x.font = '14px Arial'; x.fillStyle = '#f60'; x.fillRect(0, 0, 60, 30);
      x.fillStyle = '#069'; x.fillText('persona check ✓', 2, 5);
      out.canvas_stable = c.toDataURL() === c.toDataURL();
    } catch (e) {}
  }
  return out;
}
"""

_PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><title>persona check</title></head><body>
<iframe id="f" srcdoc="<!doctype html><body></body>"></iframe>
<script>
__COLLECT__
const workerSrc = `${collect.toString()}
  const reply = (port) => collect().then(r => port.postMessage(r));`;
window.__audit = async () => {
  const result = { page: await collect() };
  const f = document.getElementById('f');
  if (!f.contentDocument || f.contentDocument.readyState !== 'complete') await new Promise(r => f.onload = r);
  result.iframe = await f.contentWindow.eval('(' + collect.toString() + ')()');
  const timeout = (ms) => new Promise(r => setTimeout(() => r(null), ms));
  try {
    const url = URL.createObjectURL(new Blob([workerSrc + 'reply(self);'], { type: 'text/javascript' }));
    const w = new Worker(url);
    result.worker = await Promise.race([new Promise(r => w.onmessage = e => r(e.data)), timeout(5000)]);
    w.terminate();
  } catch (e) { result.worker = null; }
  try {
    const url = URL.createObjectURL(new Blob([workerSrc + 'onconnect = e => reply(e.ports[0]);'], { type: 'text/javascript' }));
    const sw = new SharedWorker(url);
    result.shared_worker = await Promise.race([new Promise(r => sw.port.onmessage = e => r(e.data)), timeout(5000)]);
  } catch (e) { result.shared_worker = null; }
  try {
    const pc = new RTCPeerConnection({ iceServers: [{ urls: 'stun:stun.l.google.com:19302' }] });
    const ips = new Set();
    pc.createDataChannel('x');
    pc.onicecandidate = e => {
      const m = e.candidate && e.candidate.candidate.match(/ (\d+\.\d+\.\d+\.\d+|[0-9a-f:]+:[0-9a-f:]+|[\w-]+\.local) \d+ typ (\w+)/i);
      if (m) ips.add(m[2] + ' ' + m[1]);
    };
    await pc.setLocalDescription(await pc.createOffer());
    await timeout(2500);
    pc.close();
    result.webrtc = Array.from(ips);
  } catch (e) { result.webrtc = null; }
  return result;
};
</script></body></html>"""


def _page_html() -> str:
    return _PAGE.replace("__COLLECT__", _COLLECT)


async def collect(context) -> dict:
    """Opens the probe page in a new tab of `context`, reads every signal,
    closes the tab. Returns the raw readings plus the request headers."""
    headers: dict[str, str] = {}

    async def serve(route, request):
        if request.resource_type == "document" and not headers:
            headers.update({k.lower(): v for k, v in (await request.all_headers()).items()})
        await route.fulfill(status=200, content_type="text/html; charset=utf-8", body=_page_html())

    pattern = AUDIT_ORIGIN + "/**"
    await context.route(pattern, serve)
    page = await context.new_page()
    try:
        await page.goto(AUDIT_ORIGIN + "/", wait_until="load", timeout=20_000)
        readings = await page.evaluate("() => window.__audit()")
    finally:
        await page.close()
        await context.unroute(pattern, serve)
    readings["headers"] = headers
    return readings


def expected_for(fp: Fingerprint) -> dict[str, Any]:
    """What a site should read, given the fingerprint (bound to the real
    browser, so the user agent and version are the browser's own)."""
    w, h = fp.window_size
    return {
        "platform": {"Windows": "Win32", "macOS": "MacIntel", "Linux": "Linux x86_64"}[fp.os],
        "ua_platform": fp.os,
        "language": fp.language_tags[0],
        "languages": list(fp.language_tags),
        "timezone": fp.timezone,
        "intl_locale": fp.locale,
        "screen": f"{fp.screen_width}x{fp.screen_height}",
        "avail": f"{fp.screen_width}x{fp.screen_height - TASKBAR_PX[fp.os]}",
        "inner": f"{fp.viewport_width}x{fp.viewport_height}",
        "outer": f"{w}x{h}",
        "dpr": fp.pixel_ratio,
        "color_depth": fp.color_depth,
        "pixel_depth": fp.color_depth,
        "webgl_vendor": fp.webgl_vendor,
        "webgl_renderer": fp.webgl_renderer,
        "webdriver": False,
        "canvas_stable": True,
        # The persona's own count (capped at the host's), 0 = not set.
        "cores": fp.hardware_concurrency,
    }


def _accept_language(tags: list[str]) -> str:
    """Chrome's Accept-Language for a language list: q drops by 0.1 per entry."""
    parts = [tags[0]] + [f"{t};q={max(round(1 - 0.1 * i, 1), 0.1):g}" for i, t in enumerate(tags[1:], 1)]
    return ",".join(parts)


NON_CRITICAL = {"outer", "avail", "window_frame"}


def _check(signal, where, expected, actual, ok=None) -> dict:
    if ok is None:
        ok = expected == actual
    return {"signal": signal, "where": where, "expected": expected, "actual": actual, "ok": bool(ok),
            "critical": signal not in NON_CRITICAL}


def _size(value) -> Optional[tuple[int, int]]:
    try:
        w, h = str(value).split("x")
        return int(w), int(h)
    except (ValueError, AttributeError):
        return None


def judge(readings: dict, fp: Fingerprint, *, exit_ip: Optional[str] = None,
          exit_timezone: Optional[str] = None) -> list[dict]:
    """Compares readings with the fingerprint. Values that are the host's by
    design (cores, memory, the browser's own user agent) are checked for
    *agreement* across contexts instead of against a target."""
    exp = expected_for(fp)
    checks: list[dict] = []
    page = readings.get("page") or {}
    contexts = {k: readings.get(k) for k in ("page", "iframe", "worker", "shared_worker") if readings.get(k)}

    for where, r in contexts.items():
        for key in ("platform", "language", "languages", "timezone", "webgl_vendor",
                    "webgl_renderer", "webdriver", "ua_platform"):
            if key in r and r[key] is not None:
                checks.append(_check(key, where, exp[key], r[key]))
        if r.get("intl_locale"):
            # Chrome resolves Intl to the UI pack it ships: "en-GB" exists,
            # "pl-PL" and "de-DE" do not, so a real Polish Chrome says "pl".
            base = exp["intl_locale"].split("-")[0]
            checks.append(_check("intl_locale", where, f"{exp['intl_locale']} or {base}", r["intl_locale"],
                                 ok=r["intl_locale"] in (exp["intl_locale"], base)))
        for key in ("ua", "cores", "memory", "brands", "ua_full_version", "tz_offset"):
            if key in r and key in page and r[key] is not None:
                checks.append(_check(key, where, page[key], r[key]))
    if exp["cores"] and page.get("cores") is not None:
        checks.append(_check("cores", "page", exp["cores"], page["cores"]))
    for key in ("screen", "avail", "inner", "color_depth", "pixel_depth", "canvas_stable"):
        if key in page:
            checks.append(_check(key, "page", exp[key], page[key]))
    # The outer window is the real one, so it is judged for plausibility
    # rather than an exact size: a viewport never wider or taller than its own
    # window, and a frame of the size a desktop browser has around it.
    inner, outer = _size(page.get("inner")), _size(page.get("outer"))
    if inner and outer:
        dw, dh = outer[0] - inner[0], outer[1] - inner[1]
        checks.append(_check("window_frame", "page", "inner fits outer; frame 0-20 px wide, 60-200 px tall",
                             f"{page['inner']} in {page['outer']}", ok=0 <= dw <= 20 and 60 <= dh <= 200))
    if "dpr" in page:
        checks.append(_check("dpr", "page", exp["dpr"], page["dpr"], ok=page["dpr"] == exp["dpr"]))
    if "ua" in page:
        checks.append(_check("ua_not_headless", "page", "no 'Headless'", page["ua"], ok="Headless" not in page["ua"]))

    # Headers as seen at the interception layer. Accept-Language is added by
    # the network stack after that point, so it is checked only when visible.
    headers = readings.get("headers") or {}
    if headers.get("accept-language"):
        checks.append(_check("accept-language", "headers", _accept_language(exp["languages"]),
                             headers["accept-language"]))
    if headers.get("user-agent"):
        checks.append(_check("user-agent", "headers", page.get("ua"), headers["user-agent"]))

    if exit_timezone:
        checks.append(_check("timezone_matches_ip", "network", exit_timezone, page.get("timezone")))
    webrtc = readings.get("webrtc")
    # Without a proxy the visible address is the real one anyway: nothing to leak.
    if webrtc is not None and exit_ip:
        # With non-proxied UDP disabled no candidate should carry a public
        # address - only obfuscated host names (*.local), or the proxy's exit.
        leaks = [c for c in webrtc if not c.split(" ", 1)[1].endswith(".local")
                 and (exit_ip is None or c.split(" ", 1)[1] != exit_ip)]
        checks.append(_check("webrtc_no_leak", "network", [], leaks))
    return checks


async def audit(context, fp: Fingerprint, *, exit_ip: Optional[str] = None,
                exit_timezone: Optional[str] = None) -> list[dict]:
    return judge(await collect(context), fp, exit_ip=exit_ip, exit_timezone=exit_timezone)


def summary(checks: list[dict]) -> str:
    bad = [c for c in checks if not c["ok"]]
    if not bad:
        return f"all {len(checks)} checks match the persona"
    lines = [f"{len(bad)} of {len(checks)} checks differ from the persona:"]
    for c in bad:
        lines.append(f"  {c['signal']} ({c['where']}): expected {json.dumps(c['expected'])}, "
                     f"got {json.dumps(c['actual'])}")
    return "\n".join(lines)
