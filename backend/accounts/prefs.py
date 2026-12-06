"""Per-user settings stored in Profile.prefs. Unknown keys are ignored; missing keys use the defaults."""

ACE_COLORS = ("blue", "teal", "violet", "coral", "gold", "green", "navy")
ACE_ACCESSORIES = ("none", "cap", "headphones", "glasses")
STUDY_TIMES = ("after_school", "evening", "morning")

# key: (default, allowed values or bool)
STUDENT = {
    "hints": (True, bool),
    "timer": (True, bool),
    "explain": (True, bool),
    "sound": (False, bool),
    "study_time": ("after_school", STUDY_TIMES),
    "n_reminder": (True, bool),
    "n_streak": (True, bool),
    "n_weekly": (False, bool),
    "n_challenges": (True, bool),
    "large_text": (False, bool),
    "reduce_motion": (False, bool),
    "dyslexia": (False, bool),
    "extended_time": (False, bool),
    "ace_color": ("blue", ACE_COLORS),
    "ace_accessory": ("none", ACE_ACCESSORIES),
}

PARENT = {
    "n_weekly": (True, bool),
    "n_monthly": (False, bool),
    "n_streak_broken": (False, bool),
    "n_test_done": (True, bool),
    "large_text": (False, bool),
    "reduce_motion": (False, bool),
}


def schema(role):
    return PARENT if role == "parent" else STUDENT


def effective(profile):
    """Stored prefs merged over the defaults for the profile's role."""
    if profile is None:
        return {k: d for k, (d, _) in STUDENT.items()}
    stored = profile.prefs or {}
    return {k: stored.get(k, d) for k, (d, _) in schema(profile.role).items()}


def clean(role, data):
    """Validated subset of `data`. Raises ValueError naming the first bad key."""
    out = {}
    for key, value in (data or {}).items():
        spec = schema(role).get(key)
        if not spec:
            continue
        _, allowed = spec
        if allowed is bool:
            if not isinstance(value, bool):
                raise ValueError(key)
        elif value not in allowed:
            raise ValueError(key)
        out[key] = value
    return out


def get(user, key):
    profile = getattr(user, "profile", None)
    return effective(profile).get(key, schema(profile.role if profile else "student").get(key, (None,))[0])
