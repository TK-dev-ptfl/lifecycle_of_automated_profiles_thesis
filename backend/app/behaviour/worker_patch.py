"""Installs the fingerprint's page patch in every worker, before its code runs.

Playwright's add_init_script reaches documents (pages and iframes) but never
workers, so without this a page reports the persona's GPU while any worker it
starts - dedicated, shared or service - reports the real one. Checking that the
two agree is cheap, and the disagreement is exactly what FP-Inconsistent
looks for.

How: the browser is started with --remote-debugging-port=<free port> next to
Playwright's own pipe (launch_arg), and this module opens its own DevTools
connection to it. That connection auto-attaches (flattened, which browser-level
auto-attach requires and Playwright's CDPSession cannot address) to every
target with waitForDebuggerOnStart, so each new worker is paused before its
first line, the patch is evaluated in it, and it is released. Pages and
iframes are not patched here - add_init_script does that - they only get
auto-attach set so their own dedicated workers are caught the same way.

Works for persistent and throwaway profiles alike. The port listens on
127.0.0.1 only, and Chrome refuses DevTools websocket connections that carry a
web page's Origin, so a site cannot reach it.
"""
from __future__ import annotations

import asyncio
import itertools
import json
import socket
from typing import Callable, Optional

import httpx
import websockets

WORKER_TYPES = {"worker", "shared_worker", "service_worker"}
FRAME_TYPES = {"page", "iframe"}
_AUTO_ATTACH = {"autoAttach": True, "waitForDebuggerOnStart": True, "flatten": True}


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def launch_arg(port: int) -> str:
    return f"--remote-debugging-port={port}"


async def _endpoint(port: int, timeout_s: float = 10.0) -> str:
    url = f"http://127.0.0.1:{port}/json/version"
    async with httpx.AsyncClient(timeout=2.0, trust_env=False) as client:
        for _ in range(int(timeout_s * 10)):
            try:
                return (await client.get(url)).json()["webSocketDebuggerUrl"]
            except (httpx.HTTPError, KeyError, ValueError):
                await asyncio.sleep(0.1)
    raise RuntimeError(f"the browser did not open its DevTools port {port}")


class WorkerPatcher:
    def __init__(self, ws, patch: str, log: Callable[[str], None]):
        self._ws = ws
        self._patch = patch
        self._log = log
        self._ids = itertools.count(1)
        self.patched: list[str] = []
        self._reader: Optional[asyncio.Task] = None

    @classmethod
    async def install(cls, port: int, patch: str,
                      log: Callable[[str], None] = lambda _m: None) -> "WorkerPatcher":
        ws = await websockets.connect(await _endpoint(port), max_size=None, open_timeout=10)
        patcher = cls(ws, patch, log)
        patcher._reader = asyncio.create_task(patcher._read())
        await patcher._send(None, "Target.setAutoAttach", {
            **_AUTO_ATTACH,
            "filter": [{"type": "browser", "exclude": True}, {"type": "tab", "exclude": True}, {}],
        })
        return patcher

    async def _send(self, session: Optional[str], method: str, params: Optional[dict] = None) -> None:
        message = {"id": next(self._ids), "method": method, "params": params or {}}
        if session:
            message["sessionId"] = session
        try:
            await self._ws.send(json.dumps(message))
        except websockets.ConnectionClosed:
            pass

    async def _read(self) -> None:
        try:
            async for raw in self._ws:
                event = json.loads(raw)
                if event.get("method") == "Target.attachedToTarget":
                    await self._attached(event["params"])
        except websockets.ConnectionClosed:
            pass
        except Exception as exc:  # noqa: BLE001 - never take the session down
            self._log(f"worker patcher stopped: {type(exc).__name__}: {exc}")

    async def _attached(self, params: dict) -> None:
        session, kind = params["sessionId"], params["targetInfo"]["type"]
        if kind in WORKER_TYPES:
            # Sent before the release on the same session, so it runs first.
            await self._send(session, "Runtime.evaluate", {"expression": self._patch, "silent": True})
            self.patched.append(kind)
        elif kind in FRAME_TYPES:
            await self._send(session, "Target.setAutoAttach", _AUTO_ATTACH)
        if params.get("waitingForDebugger"):
            await self._send(session, "Runtime.runIfWaitingForDebugger")

    async def close(self) -> None:
        if self._reader:
            self._reader.cancel()
        try:
            await self._ws.close()
        except Exception:
            pass
