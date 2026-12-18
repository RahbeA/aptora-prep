"""Official national test dates offered during onboarding. Past dates are hidden automatically.

Check and update every summer when the next testing year is announced:
  SAT: https://satsuite.collegeboard.org/sat/dates-deadlines   (2026-27 checked Nov 30, 2026)
  ACT: https://www.act.org/content/act/en/products-and-services/the-act/registration/test-dates.html
       (2026-27 dates as published by several prep sites on Nov 30, 2026; confirm on act.org)
"""
from datetime import date

TEST_DATES = {
    "sat": [
        date(2026, 12, 5), date(2027, 3, 6), date(2027, 5, 1), date(2027, 6, 5),
        # Anticipated 2027-28 (College Board, not yet final)
        date(2027, 8, 28), date(2027, 9, 18), date(2027, 10, 2), date(2027, 11, 6), date(2027, 12, 4),
    ],
    "act": [date(2026, 12, 12), date(2027, 2, 27), date(2027, 4, 10), date(2027, 6, 12), date(2027, 7, 10)],
}


def upcoming(exam, today, limit=6):
    return [d for d in TEST_DATES.get(exam, []) if d >= today][:limit]


def is_national(exam, day):
    """True if `day` is one of the listed national dates for `exam` ("act" or "sat")."""
    return day in TEST_DATES.get(exam, [])


# Test-date presets that aren't a single national date. Keep the Kentucky date here and only here:
# when the exact day is announced, set "date" and everything that shows the preset switches to it:
# the label, the dashboard countdown, and the test date of every student who already chose the preset
# (StudyProfile.effective_test_date). Until then nothing may show a day count for it, only the month.
PRESETS = {
    "ky_state_2027": {
        "exam": "act",
        "name": "Kentucky state ACT",
        "month": "2027-03",
        "date": None,  # e.g. date(2027, 3, 9) once confirmed
    },
}

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def preset_label(p):
    """"Kentucky state ACT, March 2027 (TBC)" until the day is set, then "Kentucky state ACT, March 9, 2027".
    Short enough for the select at 375px; the note under it explains TBC."""
    if p["date"]:
        d = p["date"]
        return f"{p['name']}, {MONTHS[d.month - 1]} {d.day}, {d.year}"
    y, m = (int(x) for x in p["month"].split("-"))
    return f"{p['name']}, {MONTHS[m - 1]} {y} (TBC)"


def preset_date(key):
    """The preset's announced day, or None (also for a key that isn't a preset)."""
    p = PRESETS.get(key)
    return p["date"] if p else None


def preset_info(key):
    """The preset as JSON for the app: label, month ("YYYY-MM") and the exact date if known (ISO or None)."""
    p = PRESETS.get(key)
    if not p:
        return None
    return {"key": key, "exam": p["exam"], "label": preset_label(p), "month": p["month"],
            "date": p["date"].isoformat() if p["date"] else None}
