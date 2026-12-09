"""passive_browse: read the home feed and leave. The warm-up algorithm.

Nothing is voted, commented, posted or joined: the account only reads, which
is what a new account does first and what touches no one else's content.
Reading is the literature-calibrated behaviour model (app.behaviour:
ReadFeed with the persona's derived profile - pointing, wheel scrolling,
reading dwell, drift within a session; docs/behaviour/FEATURES.md).

The session runs until its planned length is up or the feed stops yielding
new posts, whichever comes first.
"""
from __future__ import annotations

import asyncio
import time

from app.behaviour.adapters.playwright_env import PlaywrightEnvironment
from app.behaviour.environment import Target
from app.behaviour.executor import Actor
from app.behaviour.goals import Dwell, FeedSchema, ReadFeed, Wander

KEY = "passive_browse"
LABEL = "Passive browsing (warm-up)"
TASK_TYPE = "warmup"
# The account's own, visible browser (Tasks page: "Classical Browser").
METHOD = "classical_browser"
PLATFORM = "reddit"
DESCRIPTION = ("Reads the home feed in the account's own browser with the human-behaviour model. "
               "No votes, comments, posts or joins.")
DEFAULT_PAYLOAD = {"start_url": "https://www.reddit.com/"}

# Reddit's home feed (2026 layout). If Reddit changes it, the session reads
# nothing and says so, rather than failing silently.
REDDIT_FEED = FeedSchema(
    item=Target("shreddit-post", "a post in the home feed"),
    fields={"title": "[slot='title']", "body": "[slot='text-body']"},
)


async def act(page, profile, length_s: float, payload: dict, log) -> dict:
    actor = Actor(env=PlaywrightEnvironment(page), profile=profile, log=log)
    started = time.monotonic()
    out: dict = {}
    try:
        await asyncio.wait_for(actor.pursue([
            Dwell(reason="taking in the page"),
            Wander(reason="settling in"),
            ReadFeed(REDDIT_FEED, want=10_000),
        ]), timeout=length_s)
        out["ended"] = "feed stopped yielding posts"
    except asyncio.TimeoutError:
        out["ended"] = "planned length reached"
    out["elapsed_s"] = round(time.monotonic() - started, 1)
    out["items_read"] = actor.items_read
    if actor.items_read == 0:
        log("! no posts were read: the feed selectors found nothing")
    return out
