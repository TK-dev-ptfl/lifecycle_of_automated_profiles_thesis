"""The persona check (behaviour.fingerprint_audit), the worker patch, and the
fingerprint's fit to a real monitor.

judge() is tested on hand-made readings. The last test launches a real browser
(headless, no network: the probe page is served locally) to prove the worker
patch closes the GPU leak; it is skipped where Chrome is not installed.
"""
from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from app.behaviour import fingerprint_audit as A
from app.behaviour.fingerprint import _SCREENS, fingerprint_for, launch_args


def _readings(fp, **overrides):
    w, h = fp.window_size
    ctx = {
        "ua": "Mozilla/5.0 Chrome/155.0.0.0", "platform": "Win32", "language": fp.language_tags[0],
        "languages": list(fp.language_tags), "cores": 12, "memory": 8, "webdriver": False,
        "timezone": fp.timezone, "intl_locale": fp.locale, "tz_offset": 0, "ua_platform": "Windows",
        "webgl_vendor": fp.webgl_vendor, "webgl_renderer": fp.webgl_renderer,
    }
    page = {**ctx, "screen": f"{fp.screen_width}x{fp.screen_height}",
            "avail": f"{fp.screen_width}x{fp.screen_height - 48}", "color_depth": 24, "pixel_depth": 24,
            "dpr": fp.pixel_ratio, "inner": f"{fp.viewport_width}x{fp.viewport_height}",
            "outer": f"{fp.viewport_width + 16}x{fp.viewport_height + 120}", "canvas_stable": True}
    readings = {"page": page, "iframe": dict(ctx), "worker": {**ctx, "webdriver": None},
                "shared_worker": {**ctx, "webdriver": None}, "webrtc": ["host abc.local"], "headers": {}}
    for path, value in overrides.items():
        where, key = path.split(".")
        readings[where][key] = value
    return readings


FP = fingerprint_for("audit-persona", country_code="GB", os_name="Windows")


def test_a_coherent_window_passes_every_check():
    checks = A.judge(_readings(FP), FP, exit_ip="1.2.3.4", exit_timezone=FP.timezone)
    assert checks and all(c["ok"] for c in checks), A.summary(checks)


@pytest.mark.parametrize("path, value, signal", [
    ("worker.webgl_renderer", "ANGLE (AMD, real GPU)", "webgl_renderer"),
    ("shared_worker.timezone", "Europe/Bratislava", "timezone"),
    ("page.languages", ["sk-SK", "sk"], "languages"),
    ("page.webdriver", True, "webdriver"),
    ("page.dpr", 1.0000000149011612, "dpr"),
    ("worker.cores", 4, "cores"),
])
def test_each_leak_is_a_critical_mismatch(path, value, signal):
    checks = A.judge(_readings(FP, **{path: value}), FP)
    bad = [c for c in checks if not c["ok"]]
    assert [c["signal"] for c in bad] == [signal] and bad[0]["critical"]


def test_a_webrtc_address_other_than_the_proxy_is_a_leak():
    readings = _readings(FP)
    readings["webrtc"] = ["srflx 84.10.20.30", "host abc.local", "srflx 1.2.3.4"]
    leak = next(c for c in A.judge(readings, FP, exit_ip="1.2.3.4") if c["signal"] == "webrtc_no_leak")
    assert not leak["ok"] and leak["actual"] == ["srflx 84.10.20.30"]


def test_a_viewport_wider_than_its_window_is_flagged_but_not_critical():
    checks = A.judge(_readings(FP, **{"page.outer": "1200x700"}), FP)
    frame = next(c for c in checks if c["signal"] == "window_frame")
    assert not frame["ok"] and not frame["critical"]


def test_the_ip_clock_must_match_the_browser_clock():
    checks = A.judge(_readings(FP), FP, exit_timezone="America/New_York")
    assert [c["signal"] for c in checks if not c["ok"]] == ["timezone_matches_ip"]


def test_chromes_base_language_locale_is_accepted():
    pl = fingerprint_for("audit-persona", country_code="PL", os_name="Windows")
    checks = A.judge(_readings(pl, **{"page.intl_locale": "pl"}), pl)
    assert all(c["ok"] for c in checks)


def test_the_screen_always_fits_the_monitor_and_only_the_screen_changes():
    for i in range(60):
        free = fingerprint_for(f"p-{i}", os_name="Windows")
        fitted = fingerprint_for(f"p-{i}", os_name="Windows", max_screen=(1920, 1080))
        assert fitted.physical_width <= 1920 and fitted.physical_height <= 1080
        assert (fitted.webgl_renderer, fitted.canvas_seed, fitted.browser) == \
            (free.webgl_renderer, free.canvas_seed, free.browser)
    tiny = fingerprint_for("p-0", os_name="Windows", max_screen=(800, 600))
    smallest = min(_SCREENS["Windows"], key=lambda s: s[0] * s[1])
    assert (tiny.physical_width, tiny.physical_height) == smallest[:2]


def test_a_headed_window_forces_the_personas_pixel_ratio():
    args = launch_args(FP, headless=False)
    assert f"--force-device-scale-factor={FP.pixel_ratio:g}" in args
    assert not any(a.startswith("--force-device-scale-factor") for a in launch_args(FP, headless=True))


async def test_workers_report_the_personas_gpu_in_a_real_browser():
    pytest.importorskip("playwright")
    from playwright.async_api import async_playwright
    from app.behaviour import worker_patch

    profile = Path(tempfile.mkdtemp())
    port = worker_patch.free_port()
    async with async_playwright() as pw:
        try:
            context = await pw.chromium.launch_persistent_context(
                str(profile), headless=True, channel="chrome", args=[worker_patch.launch_arg(port)])
        except Exception as exc:
            pytest.skip(f"Chrome not available: {exc}")
        try:
            fp = FP.bind({"ua": "x", "version": "1", "cores": 64, "memory": 8})   # cores_draw caps it
            await context.add_init_script(fp.page_script())
            patcher = await worker_patch.WorkerPatcher.install(port, fp.page_script())
            readings = await A.collect(context)
            for where in ("page", "iframe", "worker", "shared_worker"):
                assert readings[where]["webgl_renderer"] == fp.webgl_renderer, where
                assert readings[where]["cores"] == fp.hardware_concurrency == fp.cores_draw, where
            assert {"worker", "shared_worker"} <= set(patcher.patched)
            await patcher.close()
        finally:
            await context.close()


def test_every_viewport_is_a_whole_number_of_physical_pixels():
    for i in range(200):
        fp = fingerprint_for(f"vp-{i}", os_name="Windows")
        assert (fp.viewport_width * fp.pixel_ratio) % 1 == 0
        assert (fp.viewport_height * fp.pixel_ratio) % 1 == 0


# --- per-persona cores ------------------------------------------------------------

def test_cores_are_the_personas_capped_at_the_host_and_change_no_other_draw():
    drawn = {fingerprint_for(f"c-{i}").cores_draw for i in range(80)}
    assert drawn <= {4, 6, 8, 12, 16} and len(drawn) >= 4
    fp = fingerprint_for("c-1")
    assert fp.bind({"cores": 64}).hardware_concurrency == fp.cores_draw
    assert fp.bind({"cores": 2}).hardware_concurrency == 2                 # never above the real CPU
    assert '"cores": 0' in fp.page_script()                                 # unbound: left alone
    assert f'"cores": {fp.cores_draw}' in fp.bind({"cores": 64}).page_script()


def test_the_page_must_report_the_personas_cores():
    fp = FP.bind({"ua": "x", "cores": 64, "memory": 8})
    readings = _readings(fp, **{"page.cores": 64})
    bad = [c for c in A.judge(readings, fp) if not c["ok"]]
    assert ("cores", "page") in {(c["signal"], c["where"]) for c in bad}


# --- location ---------------------------------------------------------------------

def test_maxmind_wins_and_disagreement_is_reported(monkeypatch):
    from app.services import ip_geo
    monkeypatch.setattr(ip_geo, "maxmind", lambda ip: ip_geo.Place("US", "America/Los_Angeles", "LA", "maxmind"))
    place, note = ip_geo.locate("1.2.3.4", {"countryCode": "us", "timezone": "America/Denver"})
    assert (place.timezone, place.source) == ("America/Los_Angeles", "maxmind") and "disagree" in note

    monkeypatch.setattr(ip_geo, "maxmind", lambda ip: None)
    place, note = ip_geo.locate("1.2.3.4", {"countryCode": "us", "timezone": "America/Denver"})
    assert (place.country_code, place.timezone, place.source, note) == ("US", "America/Denver", "ip-api", None)


def test_without_the_database_maxmind_answers_nothing(monkeypatch, tmp_path):
    from app.services import ip_geo
    monkeypatch.setenv("GEOIP_DB", str(tmp_path / "missing.mmdb"))
    assert ip_geo.maxmind("8.8.8.8") is None
