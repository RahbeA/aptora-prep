"""Product analytics: our own Event table (no third-party trackers).

Server code records trusted events with `track()`:

    from analytics import track

    track("test_complete", request.user, {"exam": "act", "form": "ACT-PT1", "composite": 27})
    track("waitlist_join", None, {"role": "parent"})   # no account yet: user=None

- `name` must be in `analytics.events.SERVER_EVENTS` or `CLIENT_EVENTS`; anything else raises
  ValueError, so a typo fails loudly in tests instead of writing junk.
- `user` may be a User, an AnonymousUser or None. Role and signup source are filled in for you.
- `props` is a small flat dict (strings, numbers, booleans, lists of those). Keys that look like
  personal data (email, name, phone, ...) and email-like strings are dropped; strings are cut to
  200 characters; oversize props are dropped as a whole. Never pass names or emails.
- It never breaks the caller: a database error is logged and `None` is returned. It runs in its
  own savepoint, so a failure can't poison the caller's transaction; if the caller's transaction
  rolls back, the event goes with it (which is what you want for "X happened").
- Returns the saved Event (or None).

Browser events go through POST /api/events/ (see analytics/views.py and frontend/src/lib/analytics.ts).
"""


def track(name, user=None, props=None):
    from .tracking import track as _track

    return _track(name, user, props)
