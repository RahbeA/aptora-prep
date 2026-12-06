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
