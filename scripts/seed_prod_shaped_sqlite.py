#!/usr/bin/env python3
"""Build a throwaway SQLite file shaped like production (`main`), for the Postgres cutover rehearsal.

Runs `main`'s code, not this branch's, so the schema and rows match what production holds today:
waitlist signups (with attribution and awkward text), Actillion (prompts, a calendar, a month of
real plays through the game engine, friends, snapshots), admin users and admin sessions.

    git worktree add --detach ../aptora-main origin/main
    backend/.venv/bin/python scripts/seed_prod_shaped_sqlite.py \
        --main-backend ../aptora-main/backend --out /tmp/prod-shaped.sqlite3

Local only. It refuses to write to an existing file.
"""
import argparse
import datetime as dt
import os
import random
import sys
from pathlib import Path


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--main-backend", required=True, help="backend/ folder of a checkout of origin/main")
    ap.add_argument("--out", required=True, help="new SQLite file to create")
    ap.add_argument("--signups", type=int, default=1500)
    ap.add_argument("--days", type=int, default=30, help="days of Actillion play history")
    ap.add_argument("--players-per-day", type=int, default=25)
    ap.add_argument("--today", default="2026-12-17", help="pretend 'today' (ET) for the history")
    return ap.parse_args()


ARGS = parse_args()
OUT = Path(ARGS.out).resolve()
if OUT.exists():
    sys.exit(f"{OUT} already exists. Pick a new path; this script never touches an existing database.")
if str(OUT).startswith("/data/"):
    sys.exit("Refusing to write under /data (the production volume path).")

BACKEND = Path(ARGS.main_backend).resolve()
os.environ.update({"DJANGO_DEBUG": "1", "SQLITE_PATH": str(OUT), "DJANGO_SETTINGS_MODULE": "config.settings"})
os.environ.pop("DATABASE_URL", None)
sys.path.insert(0, str(BACKEND))
os.chdir(BACKEND)

import django  # noqa: E402

django.setup()

from django.conf import settings  # noqa: E402
from django.contrib.auth import get_user_model  # noqa: E402
from django.contrib.sessions.backends.db import SessionStore  # noqa: E402
from django.core.management import call_command  # noqa: E402
from django.db import connection  # noqa: E402

if connection.vendor != "sqlite" or "actillion" not in settings.INSTALLED_APPS:
    sys.exit("--main-backend must be a checkout of production main (SQLite, waitlist + actillion).")

from actillion import daily, engine  # noqa: E402
from actillion.content import fill_calendar  # noqa: E402
from actillion.loader import FIXTURE, create_prompt  # noqa: E402
from actillion.models import Play, Player, Prompt  # noqa: E402
from waitlist.models import WaitlistSignup  # noqa: E402

rng = random.Random(20261228)
ET = daily.ET
TODAY = dt.date.fromisoformat(ARGS.today)

FIRST = ["Ava", "Liam", "Maya", "Noah", "Zoë", "José", "Chloé", "Mohammed", "Aaliyah", "Wei", "李娜", "Siobhán",
         "D'Andre", "Mary-Kate", "Ngozi", "Ana Lucía", "O'Neil", "Priya", "Ethan", "Sofía", "Kai", "Jordan 🎉"]
# Values a spreadsheet would read as a formula; the admin CSV export guards these.
TRICKY = ["=SUM(A1)", "+1 student", "-dash", "@handle", "  spaced  ", "x" * 80]
SOURCES = ["", "", "", "diagnostic_math", "diagnostic_english", "simulator_sat", "simulator_act", "actillion"]
UTM = [("", "", ""), ("tiktok", "organic", "ace-traps"), ("instagram", "reel", "a-or-b"), ("google", "cpc", "act-prep"),
       ("newsletter", "email", "dec-2026")]


def seed_users():
    User = get_user_model()
    owner = User.objects.create_superuser("rehearsal-owner", "owner@example.invalid", "Rehearsal-Only-Pw1!")
    staff = []
    for i in range(2):
        u = User.objects.create_user(f"staff{i}", f"staff{i}@example.invalid", "Rehearsal-Only-Pw1!", is_staff=True)
        staff.append(u)
    # A deleted account leaves a gap in user ids; the cutover must keep ids as they are.
    User.objects.create_user("deleted-later", "gone@example.invalid", "Rehearsal-Only-Pw1!").delete()
    staff.append(User.objects.create_user("staff2", "staff2@example.invalid", "Rehearsal-Only-Pw1!", is_staff=True))
    for u in [owner, *staff]:  # admin sessions exist in production; the cutover drops them on purpose
        s = SessionStore()
        s["_auth_user_id"] = str(u.pk)
        s.create()
    return owner


def seed_waitlist(n):
    start = dt.datetime(2026, 6, 1, tzinfo=dt.UTC)
    span = (dt.datetime.combine(TODAY, dt.time(12), tzinfo=dt.UTC) - start).total_seconds()
    rows = []
    for i in range(n):
        first = TRICKY[i % len(TRICKY)] if i % 97 == 0 else rng.choice(FIRST)
        src, med, camp = rng.choice(UTM)
        content = rng.choice(SOURCES)
        rows.append(WaitlistSignup(
            first_name=first[:80],
            email=f"signup{i:05d}@example.invalid",
            role=rng.choice(["", "student", "student", "student", "parent", "educator"]),
            signup_location=rng.choice(["", "hero", "footer", "actillion_results", "diagnostic_results"]),
            utm_source=src, utm_medium=med, utm_campaign=camp,
            referrer=rng.choice(["", "https://www.tiktok.com/", "https://www.google.com/", "android-app://com.x/" + "a" * 250]),
            referred_by_code=rng.choice(["", "", "", "ACE123", "maya-k"]),
            source_content=content,
            source_score=f"{rng.randint(0, 10)}/10" if content else "",
        ))
    WaitlistSignup.objects.bulk_create(rows, batch_size=500)
    # created_at is auto_now_add: spread it over the last six months, in id order like real traffic.
    stamps = sorted(start + dt.timedelta(seconds=rng.uniform(0, span)) for _ in range(n))
    for obj, when in zip(WaitlistSignup.objects.order_by("id"), stamps):
        WaitlistSignup.objects.filter(pk=obj.pk).update(created_at=when)


class Clock:
    """Moves actillion.daily.now() through past days so plays go through the real engine."""

    def __init__(self):
        self.t = None

    def __call__(self):
        self.t += dt.timedelta(milliseconds=rng.randint(400, 9000))
        return self.t


def play_day(day, players, clock):
    clock.t = dt.datetime.combine(day, dt.time(rng.randint(7, 10), rng.randint(0, 59)), tzinfo=ET)
    for player in players:
        play = daily.start_play(player)
        for n in range(1, daily.ROUNDS + 1):
            rnd, slot = daily.open_round(play, n)
            roll = rng.random()
            if roll < 0.08:
                daily.time_out(play, n)
                continue
            if roll < 0.2:
                daily.submit_answer(play, n, rng.choice(["idk", "banana", "999999", "x+"]))
            answers = list(slot.prompt.answers.all())
            weights = [max(a.prior, 0.01) for a in answers]
            pick = rng.choices(answers, weights=weights)[0] if answers else None
            raw = pick.canonical if pick else "1"
            res = daily.submit_answer(play, n, raw)
            if res.get("result") in ("reject", "fix"):
                daily.time_out(play, n)
        clock.t += dt.timedelta(minutes=rng.randint(1, 10))


def seed_actillion(days, per_day):
    import json

    for p in json.loads(FIXTURE.read_text())["prompts"]:
        if not Prompt.objects.filter(text=p["text"], section=p["section"]).exists():
            create_prompt(p, created_by="rehearsal")
    first = TODAY - dt.timedelta(days=days)
    fill_calendar(first, days + 21, log=lambda *a: None)  # the past month plus 21 days ahead, like prod

    clock = Clock()
    real_now = daily.now
    daily.now = clock
    pool = []
    try:
        for i in range(days):
            day = first + dt.timedelta(days=i)
            returning = rng.sample(pool, min(len(pool), per_day // 2))
            fresh = []
            for _ in range(per_day - len(returning)):
                player, _token = daily.create_player()
                if rng.random() < 0.4:
                    player.display_name = rng.choice(FIRST)
                    player.save(update_fields=["display_name"])
                fresh.append(player)
            pool.extend(fresh)
            play_day(day, returning + fresh, clock)
        for a in rng.sample(pool, min(len(pool), 40)):
            daily.befriend(a, rng.choice(pool).invite_code)
        # Today's puzzle goes live and yesterday is frozen, as the first request of the day does.
        clock.t = dt.datetime.combine(TODAY, dt.time(6), tzinfo=ET)
        daily.today_puzzle()
        play_day(TODAY, rng.sample(pool, min(len(pool), 10)), clock)
    finally:
        daily.now = real_now
    call_command("actillion_nightly", today=TODAY.isoformat(), verbosity=0)


def main():
    call_command("migrate", verbosity=0)
    seed_users()
    seed_waitlist(ARGS.signups)
    seed_actillion(ARGS.days, ARGS.players_per_day)
    print(f"Seeded {OUT}")
    with connection.cursor() as c:
        c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
        for (name,) in c.fetchall():
            c.execute(f'SELECT COUNT(*) FROM "{name}"')
            print(f"  {name:40s} {c.fetchone()[0]}")
    unfinished = Play.objects.filter(finished_at__isnull=True).count()
    print(f"  unfinished plays: {unfinished}; players: {Player.objects.count()}; engine rounds/day: {engine.ROUNDS if hasattr(engine, 'ROUNDS') else daily.ROUNDS}")


if __name__ == "__main__":
    main()
