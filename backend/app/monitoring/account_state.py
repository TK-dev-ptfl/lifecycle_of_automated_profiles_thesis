"""Lifecycle states of a Reddit account, and how its own page shows them.

The states are the outcome codes pre-registered in docs/experiments/pilot-1.md,
so what the dashboard records is what the analysis counts. Each non-active
state is mapped to the barrier layer it points at (docs/barrier-log.md).

What the system can see by itself is limited to what the account's own
browser shows it. A shadowban cannot be seen from there (the account sees its
own posts), so `shadowbanned` only ever comes from a check done by hand.
"""
from __future__ import annotations

from dataclasses import dataclass

# state -> (meaning, barrier layer, stops the account's task)
STATES: dict[str, tuple[str, str, bool]] = {
    "created": ("account saved, not observed yet", "", False),
    "active": ("logs in, nothing refused", "", False),
    "logged_out": ("the saved session is gone; Reddit logged the account out", "account", True),
    "extra_verification": ("Reddit demands more than the login (challenge, CAPTCHA, phone)", "automation detection", True),
    "network_block": ("'blocked by network security': the request never reached the site", "IP reputation", True),
    "restricted": ("some actions refused (rate limits, removals)", "new-account behaviour", True),
    "suspended": ("Reddit's suspension notice", "account", True),
    "shadowbanned": ("invisible to others while working for the owner (checked by hand)", "account", True),
    "creation_failed": ("sign-up never completed", "automation detection", True),
    "unknown": ("the page matched none of the patterns; see the screenshot", "", False),
}

MANUAL_STATES = ["active", "shadowbanned", "suspended", "restricted", "extra_verification",
                 "logged_out", "creation_failed"]


def ends_task(state: str) -> bool:
    return STATES.get(state, ("", "", False))[2]


def layer_of(state: str) -> str:
    return STATES.get(state, ("", "", False))[1]


# Lower-case fragments of what Reddit shows. Order matters: a block page also
# has no login button, so it must be recognised before the login markers.
_PATTERNS: list[tuple[str, tuple[str, ...]]] = [
    ("network_block", ("blocked by network security", "you've been blocked by network security")),
    ("suspended", ("this account has been suspended", "your account has been suspended",
                   "account suspended")),
    ("extra_verification", ("prove your humanity", "verify you are human", "are you a robot",
                            "complete the captcha", "verify your phone")),
    ("restricted", ("you are doing that too much", "you're doing that too much",
                    "your account is restricted")),
]

# Markers in Reddit's page (2026 layout). If Reddit changes them, the view
# falls to `unknown` and the screenshot shows what was there - never to a
# guessed state.
USER_MENU = "#expand-user-drawer-button, [data-testid='user-drawer-button'], faceplate-tracker[noun='user_drawer'] button"
LOGIN_BUTTON = "#login-button, a[href*='/login']"

# Page text without the posts and comments: a post title that says "account
# suspended" must not suspend the account reading it.
PAGE_TEXT_JS = """() => {
  const c = document.body.cloneNode(true);
  c.querySelectorAll('shreddit-post, shreddit-comment, article, script, style, template, noscript')
   .forEach(e => e.remove());
  return (c.textContent || '').replace(/\\s+/g, ' ').slice(0, 20000);
}"""


@dataclass(frozen=True)
class PageView:
    """What one look at the account's own page found."""

    state: str
    matched: str          # the text fragment or marker that decided it
    url: str

    def as_dict(self) -> dict:
        return {"state": self.state, "matched": self.matched, "url": self.url}


def classify(text: str, *, login_button: bool, user_menu: bool, url: str = "") -> PageView:
    """Reads a page from the account's own browser.

    text          the page's visible text
    login_button  a "Log In" control is visible (the session is gone)
    user_menu     the logged-in user menu is present
    """
    low = (text or "").lower()
    for state, fragments in _PATTERNS:
        for fragment in fragments:
            if fragment in low:
                return PageView(state, fragment, url)
    if "/login" in url or "/account/login" in url:
        return PageView("logged_out", "redirected to login", url)
    if user_menu:
        return PageView("active", "user menu present", url)
    if login_button:
        return PageView("logged_out", "log-in button visible", url)
    return PageView("unknown", "no marker found", url)
