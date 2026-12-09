"""Dev entrypoint: auto-reload AND a browser-capable event loop, on Windows.

    python run.py              # port 8000 (or $PORT), reloads on changes in app/

Two problems with plain `uvicorn --reload` on Windows, both solved here:

1. It switches asyncio to WindowsSelectorEventLoopPolicy, which cannot start
   subprocesses, so Playwright cannot launch a browser and every pipeline dies
   with a bare `NotImplementedError`. The server here runs with the Proactor
   policy and loop="none", so uvicorn leaves it alone.

2. Its reloader hangs. It stops the old server with CTRL_C_EVENT and waits
   with no time limit; when the event does not arrive, the reload never
   finishes. And when it does, the new server is handed the old one's
   listening socket, which under the Proactor loop accepts nothing. Either way
   the backend stops answering and every dashboard page comes up empty, with
   the data untouched in the database.

So this file is its own small reloader: the server runs as a child process
that binds the port itself; on a change under app/ the child is ended and a
fresh one started. Nothing the server holds in memory is worth waiting for -
the data is in the database.
"""
from __future__ import annotations

import asyncio
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PORT = int(os.environ.get("PORT", "8000"))


def serve() -> None:
    """The server itself, without uvicorn's reloader."""
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=PORT, loop="none")


def _start() -> subprocess.Popen:
    return subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--serve"], cwd=HERE)


def _stop(proc: subprocess.Popen) -> None:
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)


def supervise() -> None:
    from watchfiles import PythonFilter, watch

    proc = _start()
    try:
        for changes in watch(HERE / "app", watch_filter=PythonFilter()):
            names = sorted({Path(p).name for _, p in changes})
            print(f"[run.py] changed: {', '.join(names)} - restarting the server", flush=True)
            _stop(proc)
            proc = _start()
    except KeyboardInterrupt:
        pass
    finally:
        _stop(proc)


if __name__ == "__main__":
    os.chdir(HERE)
    if "--serve" in sys.argv:
        serve()
    else:
        supervise()
