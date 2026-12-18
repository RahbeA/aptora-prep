"""The event allowlist. Add a name here (with a one-line meaning) before calling track() with it.

SERVER_EVENTS are only ever written by server code through `analytics.track()`; the public
endpoint refuses them, so a browser can't fake a checkout or a finished test.
CLIENT_EVENTS may be posted by the browser to POST /api/events/.
"""

SERVER_EVENTS = {
    "test_complete": "A full-length or section test was submitted",
    "diagnostic_complete": "A diagnostic was submitted",
    "lesson_complete": "A lesson was finished",
    "waitlist_join": "Someone joined the waitlist",
    "signup_complete": "An account was created",
    "paywall_view": "The upgrade / paywall screen was shown",
    "checkout_complete": "A Stripe checkout succeeded",
    "game_played": "A game round was finished",
    "daily_goal_hit": "A student reached their daily goal",
}

CLIENT_EVENTS = {
    "landing_view": "A marketing page was viewed (anonymous allowed)",
    "onboarding_step": "A step of in-app onboarding was completed",
}

# Client events a signed-out visitor may send. Everything else needs a session.
ANONYMOUS_CLIENT_EVENTS = {"landing_view"}

ALL_EVENTS = {**SERVER_EVENTS, **CLIENT_EVENTS}
