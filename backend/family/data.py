"""What a connected parent sees. Every section checks the student's sharing choices first.

Nothing here reads tutor chats, lesson notes, bookmarks or individual answers; only totals and trends.
"""
from collections import defaultdict
from datetime import date, timedelta

from django.utils import timezone

from learning.content.games import GAMES
from learning.content.test_dates import preset_info
from learning.courses import Learner, course_pct, course_title
from learning.models import (
    Answer, Attempt, CardState, DailyActivity, Domain, GameRound, LessonProgress, PracticeSession, Section, Skill,
    SkillMastery,
)
from learning.progress import achievements_payload, domain_accuracy, milestones
from learning.services import attempt_display_score, exam_label, get_profile, streak_info

from .models import SHARE_LABELS, clean_share

DAY_LETTERS = "MTWTFSS"
GAME_NAMES = {g[0]: g[1] for g in GAMES}


# ---------- small helpers ----------


def initials(user):
    name = " ".join(p for p in (user.first_name, user.last_name) if p) or user.email
    return "".join(w[0] for w in name.split()[:2]).upper()


def hm(seconds):
    m = int(seconds) // 60
    return f"{m // 60}h {m % 60:02d}m" if m >= 60 else f"{m}m"


def monday(d):
    return d - timedelta(days=d.weekday())


def span_label(start, end):
    if start.month == end.month:
        return f"{start:%b} {start.day} – {end.day}"
    return f"{start:%b} {start.day} – {end:%b} {end.day}"


def month_end(start):
    nxt = date(start.year + (start.month == 12), start.month % 12 + 1, 1)
    return nxt - timedelta(days=1)


def seconds_by_day(student, start, end):
    return dict(DailyActivity.objects.filter(user=student, date__gte=start, date__lte=end).values_list("date", "seconds"))


def local_range(start, end):
    """Aware datetimes covering [start, end] local dates."""
    tz = timezone.get_current_timezone()
    from datetime import datetime, time

    return datetime.combine(start, time.min, tz), datetime.combine(end + timedelta(days=1), time.min, tz)


def period_stats(student, start, end):
    lo, hi = local_range(start, end)
    secs = seconds_by_day(student, start, end)
    answers = Answer.objects.filter(user=student, created_at__gte=lo, created_at__lt=hi)
    n = answers.count()
    right = answers.filter(correct=True).count()
    return {
        "seconds": sum(secs.values()),
        "days": sum(1 for s in secs.values() if s >= 60),
        "by_day": secs,
        "questions": n,
        "correct_pct": round(100 * right / n) if n else None,
        "lessons": LessonProgress.objects.filter(user=student, completed_at__gte=lo, completed_at__lt=hi).count(),
        "mastered": SkillMastery.objects.filter(user=student, level=3, mastered_at__gte=lo, mastered_at__lt=hi).count(),
    }


def weak_and_strong(student, exam, min_answers=3):
    from learning.courses import COMING_SOON_SECTIONS  # parents' reports leave coming-soon courses (Science) out

    rows = [dict(r, course=sec["name"]) for sec in domain_accuracy(student, exam) if sec["course"] not in COMING_SOON_SECTIONS
            for r in sec["rows"] if r["pct"] is not None and r["answered"] >= min_answers]
    rows.sort(key=lambda r: r["pct"])
    weak = [r for r in rows if r["pct"] < 70][:3]
    strong = [r for r in reversed(rows) if r["pct"] >= 70][:3]
    return weak, strong


def diagnostics(student, exam=None):
    qs = Attempt.objects.filter(user=student, kind=Attempt.Kind.DIAGNOSTIC, status=Attempt.Status.SUBMITTED)
    if exam:
        qs = qs.filter(exam=exam)
    return list(qs.order_by("submitted_at"))


def skill_totals(student, exam):
    ids = list(Skill.objects.filter(domain__section__exam=exam).values_list("id", flat=True))
    mastered = SkillMastery.objects.filter(user=student, skill_id__in=ids, level=3).count()
    return mastered, len(ids)


def weekly_goal_minutes(profile):
    return profile.daily_minutes * max(1, profile.study_days.count("1"))


def student_card(link):
    s = link.student
    profile = getattr(s, "profile", None)
    return {"id": link.id, "name": s.first_name or s.email, "full_name": " ".join(p for p in (s.first_name, s.last_name) if p) or s.email,
            "initials": initials(s), "grade": profile.grade if profile else ""}


def shared_list(link):
    share = clean_share(link.share)
    return {"on": [SHARE_LABELS[k] for k, v in share.items() if v], "off": [SHARE_LABELS[k] for k, v in share.items() if not v]}


def join_and(parts):
    parts = [p for p in parts if p]
    if len(parts) <= 1:
        return "".join(parts)
    return ", ".join(parts[:-1]) + " and " + parts[-1]


def plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


def wins(student, profile, start, end):
    lo, hi = local_range(start, end)
    out = []
    for g in achievements_payload(student, profile)["groups"]:
        for a in g["items"]:
            if a["earned"] and start.isoformat() <= a["earned"] <= end.isoformat():
                out.append({"icon": "award", "text": f"Earned “{a['name']}”"})
    for m in SkillMastery.objects.filter(user=student, level=3, mastered_at__gte=lo, mastered_at__lt=hi).select_related("skill")[:4]:
        out.append({"icon": "star", "text": f"Mastered {m.skill.name}"})
    best = {}
    for game, score, at in GameRound.objects.filter(user=student, created_at__lt=hi).order_by("created_at").values_list("game", "score", "created_at"):
        if at >= lo and game in best and score > best[game]:
            out.append({"icon": "trophy", "text": f"New high score in {GAME_NAMES.get(game, 'a game')}"})
        best[game] = max(best.get(game, 0), score)
    seen, uniq = set(), []
    for w in out:
        if w["text"] not in seen:
            seen.add(w["text"])
            uniq.append(w)
    return uniq[:6]


# ---------- Dashboard ----------


def overview(link):
    student = link.student
    profile = get_profile(student)
    share = clean_share(link.share)
    name = student.first_name or "Your student"
    today = timezone.localdate()
    start = monday(today)
    end = start + timedelta(days=6)
    stats = period_stats(student, start, end)
    elapsed = (today - start).days + 1
    exam = profile.primary_exam
    out = {"student": student_card(link), "share": share, "shared": shared_list(link),
           "week": {"label": span_label(start, end), "start": start.isoformat()}}

    # Headline
    parts = []
    if share["time"]:
        parts.append(f"studied {stats['days']} of {elapsed} day{'s' if elapsed != 1 else ''} so far this week")
    if share["progress"]:
        if stats["lessons"]:
            parts.append(f"finished {plural(stats['lessons'], 'lesson')}")
        if stats["questions"]:
            parts.append(f"answered {plural(stats['questions'], 'question')}")
    if not (share["time"] or share["progress"]):
        headline = f"{name} isn't sharing study activity right now."
    elif share["time"] and not stats["seconds"] and not stats["questions"]:
        headline = f"{name} hasn't studied yet this week."
    else:
        headline = f"{name} {join_and(parts)}." if parts else f"{name} hasn't finished a lesson or answered questions yet this week."
    out["headline"] = headline

    if share["time"]:
        st = streak_info(student, profile.daily_minutes)
        studied_ever = DailyActivity.objects.filter(user=student, seconds__gte=60).exists()
        past_study_days = sum(1 for i in range(today.weekday()) if profile.study_days[i] == "1")
        expected = past_study_days * profile.daily_minutes
        minutes = stats["seconds"] // 60
        if not studied_ever:
            status = {"tone": "new", "text": "Just getting started"}
        elif expected == 0:
            status = {"tone": "good" if minutes else "new", "text": "The week just started"}
        elif minutes >= expected:
            status = {"tone": "good", "text": "On pace this week"}
        elif minutes >= 0.6 * expected:
            status = {"tone": "warn", "text": "A little behind this week"}
        else:
            status = {"tone": "warn", "text": "Behind this week's study goal"}
        out["status"] = status
        days = []
        for i in range(7):
            d = start + timedelta(days=i)
            m = stats["by_day"].get(d, 0) // 60
            days.append({"l": DAY_LETTERS[i], "date": d.isoformat(), "minutes": None if d > today else m, "today": d == today,
                         "planned": profile.study_days[i] == "1"})
        goal = weekly_goal_minutes(profile)
        out["time"] = {"seconds": stats["seconds"], "label": hm(stats["seconds"]), "goal_minutes": goal, "goal_label": hm(goal * 60),
                       "days": days, "studied": stats["days"], "elapsed": elapsed, "streak": st["streak"], "daily_minutes": profile.daily_minutes}

    if share["tests"]:
        tries = diagnostics(student, exam) or diagnostics(student)
        if tries:
            ex = tries[-1].exam
            tries = [t for t in tries if t.exam == ex]
            lo, hi = (1, 36) if ex == "act" else (400, 1600)
            first, last = tries[0], tries[-1]
            out["score"] = {
                "exam_label": exam_label(ex), "scale": [lo, hi], "exam": ex,
                "first": {"low": first.results["low"], "high": first.results["high"], "mid": first.results["mid"], "score": attempt_display_score(first.results), "date": timezone.localtime(first.submitted_at).date().isoformat()},
                "latest": {"low": last.results["low"], "high": last.results["high"], "mid": last.results["mid"], "score": attempt_display_score(last.results), "date": timezone.localtime(last.submitted_at).date().isoformat()},
                "count": len(tries),
                "goal": profile.target_score if share["goals"] and profile.primary_exam == ex else None,
            }
        else:
            out["score"] = None

    day = profile.effective_test_date  # a preset's announced day wins over the stored one
    preset = preset_info(profile.test_preset)
    if share["goals"] and day and day >= today:
        out["test"] = {"exam_label": exam_label(exam), "date": day.isoformat(), "days": (day - today).days,
                       "target": profile.target_score}
    elif share["goals"] and not day and preset:
        # A preset with no announced day yet (Kentucky state ACT): show its label, never a day count.
        out["test"] = {"exam_label": exam_label(exam), "date": None, "days": None, "label": preset["label"],
                       "target": profile.target_score}

    if share["attention"]:
        weak, _ = weak_and_strong(student, exam)
        out["attention"] = [{"name": r["name"], "course": r["course"], "pct": r["pct"]} for r in weak[:2]]

    if share["progress"]:
        out["wins"] = wins(student, profile, start, end)

    tips = []
    if share["time"] and out["time"]["streak"] >= 3:
        tips.append({"icon": "party-popper", "title": "Celebrate the streak.",
                     "text": f"{name} has met the daily goal {out['time']['streak']} days in a row."})
    tips.append({"icon": "message-circle", "title": "Ask one question.",
                 "text": f"“What's one thing you learned this week?” Explaining it out loud helps it stick."})
    if share["attention"] and out.get("attention"):
        a = out["attention"][0]
        tips.append({"icon": "compass", "title": f"Check in about {a['name']}.",
                     "text": f"It's {name}'s lowest-accuracy area right now ({a['pct']}% on medium and hard questions)."})
    elif out.get("test") and out["test"]["date"]:
        t = out["test"]
        when = date.fromisoformat(t["date"])
        tips.append({"icon": "calendar", "title": "Mark test day.",
                     "text": f"The {t['exam_label']} is {when:%A}, {when:%B} {when.day}, {plural(t['days'], 'day')} away."})
    out["tips"] = tips[:3]
    return out


# ---------- Student page ----------


def detail(link):
    student = link.student
    profile = get_profile(student)
    share = clean_share(link.share)
    today = timezone.localdate()
    exam = profile.primary_exam
    joined = timezone.localtime(student.date_joined).date()
    card = student_card(link)
    meta = []
    if card["grade"]:
        meta.append(f"Grade {card['grade'].rstrip('thndrs') or card['grade']}")
    if share["goals"]:
        day = profile.effective_test_date
        preset = preset_info(profile.test_preset)
        if day and day >= today:
            meta.append(f"{exam_label(exam)} on {day:%B} {day.day}, {day.year}")
        elif not day and preset:
            meta.append(preset["label"])
        else:
            meta.append(f"Preparing for the {exam_label(exam)}")
        if profile.target_score:
            meta.append(f"target {profile.target_score}")
    meta.append(f"on Aptora since {joined:%b} {joined.day}")
    out = {"student": card, "share": share, "shared": shared_list(link), "meta": " · ".join(meta)}

    stats = []
    if share["time"]:
        total = sum(DailyActivity.objects.filter(user=student).values_list("seconds", flat=True))
        weeks = max(1, ((today - joined).days + 1) / 7)
        stats += [{"label": "Total study time", "value": hm(total)}, {"label": "Average per week", "value": hm(total / weeks)}]
    if share["progress"]:
        done = LessonProgress.objects.filter(user=student, completed_at__isnull=False).count()
        m, n = skill_totals(student, exam)
        stats += [{"label": "Lessons completed", "value": str(done)}, {"label": f"{exam_label(exam)} skills mastered", "value": f"{m} / {n}"}]
    out["stats"] = stats

    if share["time"]:
        start = monday(today) - timedelta(weeks=6)
        secs = seconds_by_day(student, start, today)
        weeks = []
        for w in range(7):
            ws = start + timedelta(weeks=w)
            total = sum(v for d, v in secs.items() if ws <= d <= ws + timedelta(days=6))
            weeks.append({"start": ws.isoformat(), "label": f"{ws:%b} {ws.day}", "minutes": total // 60, "current": w == 6})
        out["history"] = {"weeks": weeks, "goal_minutes": weekly_goal_minutes(profile)}

    if share["tests"]:
        rows = []
        for ex in ("sat", "act"):
            prev = None
            for a in diagnostics(student, ex):
                r = a.results
                shown = attempt_display_score(r) if ex == "act" else f"{r['low']}–{r['high']}"
                rows.append({"name": f"{exam_label(ex)} diagnostic", "date": timezone.localtime(a.submitted_at).date().isoformat(),
                             "range": str(shown) if shown is not None else f"{r['low']}–{r['high']}",
                             "change": (r["mid"] - prev) if prev is not None else None})
                prev = r["mid"]
        rows.sort(key=lambda r: r["date"], reverse=True)
        out["tests"] = rows

    weak, strong = weak_and_strong(student, exam)
    if share["progress"]:
        out["strengths"] = [{"name": r["name"], "pct": r["pct"]} for r in strong]
    if share["attention"]:
        out["areas"] = [{"name": r["name"], "pct": r["pct"]} for r in weak]

    if share["goals"]:
        ms = milestones(student, profile)
        start = monday(today)
        week_secs = sum(seconds_by_day(student, start, today).values())
        goal = weekly_goal_minutes(profile)
        out["goals"] = {"steps": ms["steps"], "test": ms["test"], "weekly": {"goal_label": hm(goal * 60), "pct": min(100, round(100 * week_secs / 60 / max(1, goal)))}}

    if share["progress"]:
        out["activity"] = activity(student)
    return out


def activity(student, limit=12):
    since = timezone.now() - timedelta(days=21)
    items = []
    for p in LessonProgress.objects.filter(user=student, updated_at__gte=since).select_related("lesson"):
        if p.completed_at and p.completed_at >= since:
            items.append((p.completed_at, "book-open", f"Finished a lesson · {p.lesson.title}"))
        elif not p.completed_at:
            items.append((p.updated_at, "book-open", f"Lesson in progress · {p.lesson.title}"))
    for s in PracticeSession.objects.filter(user=student, finished_at__gte=since):
        right = sum(1 for a in s.answers.values() if a.get("correct"))
        items.append((s.finished_at, "pencil-line", f"Practice · {s.title} · {right} of {len(s.question_ids)} correct"))
    for a in Attempt.objects.filter(user=student, kind=Attempt.Kind.DIAGNOSTIC, submitted_at__gte=since):
        items.append((a.submitted_at, "clipboard-check", f"Took the {exam_label(a.exam)} diagnostic"))
    cards = defaultdict(int)
    last = {}
    for at in CardState.objects.filter(user=student, reviewed_at__gte=since).values_list("reviewed_at", flat=True):
        d = timezone.localtime(at).date()
        cards[d] += 1
        last[d] = max(last.get(d, at), at)
    for d, n in cards.items():
        items.append((last[d], "layers", f"Flashcard review · {plural(n, 'card')}"))
    best = {}
    for game, score, at in GameRound.objects.filter(user=student).order_by("created_at").values_list("game", "score", "created_at"):
        if at >= since:
            pb = game in best and score > best[game]
            items.append((at, "gamepad-2", f"{GAME_NAMES.get(game, 'Game')} · {score:,} points" + (" · new personal best" if pb else "")))
        best[game] = max(best.get(game, 0), score)
    items.sort(key=lambda r: r[0], reverse=True)
    today = timezone.localdate()
    out = []
    for at, icon, text in items[:limit]:
        d = timezone.localtime(at).date()
        when = "Today" if d == today else "Yesterday" if d == today - timedelta(days=1) else (f"{d:%a}" if (today - d).days < 7 else f"{d:%b} {d.day}")
        out.append({"when": when, "icon": icon, "text": text})
    return out


# ---------- Reports ----------


def periods(student, kind, today=None):
    """Report periods from the student's first week or month on Aptora, newest first."""
    today = today or timezone.localdate()
    joined = timezone.localtime(student.date_joined).date()
    out = []
    if kind == "monthly":
        start = today.replace(day=1)
        while start >= joined.replace(day=1) and len(out) < 12:
            end = month_end(start)
            out.append({"key": start.isoformat(), "start": start, "end": end, "title": f"{start:%B %Y}",
                        "sub": "This month · in progress" if end >= today else "Full month"})
            start = (start - timedelta(days=1)).replace(day=1)
    else:
        start = monday(today)
        while start >= monday(joined) and len(out) < 12:
            end = start + timedelta(days=6)
            sub = "This week · in progress" if end >= today else "Last week" if start == monday(today) - timedelta(days=7) else "Full week"
            out.append({"key": start.isoformat(), "start": start, "end": end, "title": span_label(start, end), "sub": sub})
            start -= timedelta(days=7)
    return out


def report(link, kind, key=None, today=None):
    student = link.student
    profile = get_profile(student)
    share = clean_share(link.share)
    name = student.first_name or "Your student"
    today = today or timezone.localdate()
    items = periods(student, kind, today)
    listing = [{"key": p["key"], "title": p["title"], "sub": p["sub"]} for p in items]
    if not items:
        return {"kind": kind, "list": [], "report": None, "shared": shared_list(link)}
    cur = next((p for p in items if p["key"] == key), items[0])
    start, end = cur["start"], cur["end"]
    upto = min(end, today)
    length = (end - start).days + 1
    prev_end = start - timedelta(days=1)
    prev_start = prev_end.replace(day=1) if kind == "monthly" else start - timedelta(days=7)
    s = period_stats(student, start, upto)
    p = period_stats(student, prev_start, prev_end)
    word = "week" if kind == "weekly" else "month"
    exam = profile.primary_exam
    days_so_far = (upto - start).days + 1

    stats = []
    if share["time"]:
        delta = None
        if p["seconds"] and end < today:
            pct = round(100 * (s["seconds"] - p["seconds"]) / p["seconds"])
            delta = {"text": f"{'+' if pct >= 0 else '−'}{abs(pct)}% vs last {word}", "tone": "up" if pct >= 0 else "down"}
        stats.append({"k": "Study time", "v": hm(s["seconds"]), "d": delta})
        stats.append({"k": "Days studied", "v": f"{s['days']} / {days_so_far if end >= today else length}", "d": None})
    if share["progress"]:
        stats.append({"k": "Questions", "v": str(s["questions"]), "d": {"text": f"{s['correct_pct']}% correct", "tone": "neutral"} if s["questions"] else None})
        m, n = skill_totals(student, exam)
        stats.append({"k": "Skills mastered", "v": f"+{s['mastered']}", "d": {"text": f"{m} of {n} total", "tone": "neutral"}})
    if share["tests"] and kind == "monthly":
        lo, hi = local_range(start, end)
        tries = [a for a in diagnostics(student) if lo <= a.submitted_at < hi]
        if tries:
            r = tries[-1].results
            stats.append({"k": "Practice range", "v": f"{r['low']}–{r['high']}", "d": {"text": f"{exam_label(tries[-1].exam)} diagnostic", "tone": "neutral"}})

    # Summary, built only from shared facts.
    bits = []
    if share["time"]:
        if s["seconds"]:
            bits.append(f"{name} studied {hm(s['seconds'])} on {plural(s['days'], 'day')}" + (f" this {word} so far" if end >= today else f" this {word}") + ".")
        else:
            bits.append(f"{name} didn't log study time this {word}" + (" yet." if end >= today else "."))
        if p["seconds"] and end < today:
            bits.append("That's more than the " + word + " before." if s["seconds"] > p["seconds"] else "That's less than the " + word + " before." if s["seconds"] < p["seconds"] else "")
    if share["progress"]:
        doing = []
        if s["lessons"]:
            doing.append(f"finished {plural(s['lessons'], 'lesson')}")
        if s["questions"]:
            doing.append(f"answered {plural(s['questions'], 'question')} ({s['correct_pct']}% correct)")
        if s["mastered"]:
            doing.append(f"mastered {plural(s['mastered'], 'skill')}")
        if doing:
            bits.append(f"{'They' if share['time'] else name} {join_and(doing)}.")
    summary = " ".join(b for b in bits if b) or f"{name} isn't sharing study activity right now."

    subjects = []
    if share["progress"]:
        learner = Learner(student)
        from learning.courses import COMING_SOON_SECTIONS

        for sec in (Section.objects.filter(exam=exam).exclude(slug__in=COMING_SOON_SECTIONS)
                    .prefetch_related("domains__skills").order_by("order")):
            ids = [k.id for d in sec.domains.all() for k in d.skills.all()]
            subjects.append({"n": f"{course_title(sec)} course progress", "v": course_pct(learner, ids)})
        lo, hi = local_range(start, end)
        acc = defaultdict(lambda: [0, 0])
        for did, ok in (Answer.objects.filter(user=student, created_at__gte=lo, created_at__lt=hi)
                        .exclude(question__skill__domain__section__slug__in=COMING_SOON_SECTIONS)
                        .values_list("question__skill__domain_id", "correct")):
            acc[did][0] += ok
            acc[did][1] += 1
        top = sorted(((v[1], did, round(100 * v[0] / v[1])) for did, v in acc.items() if v[1] >= 3), reverse=True)[:2]
        names = dict(Domain.objects.filter(id__in=[t[1] for t in top]).values_list("id", "name"))
        for cnt, did, pct in top:
            subjects.append({"n": f"{names.get(did, 'Unit')} accuracy this {word} ({cnt} Qs)", "v": pct})

    days = None
    if share["time"]:
        goal = max(1, profile.daily_minutes)
        lvl = lambda m: 0 if m < 1 else 1 if m < goal / 2 else 2 if m < goal else 3  # noqa: E731
        if kind == "weekly":
            days = [{"l": DAY_LETTERS[i], "minutes": s["by_day"].get(start + timedelta(days=i), 0) // 60,
                     "level": lvl(s["by_day"].get(start + timedelta(days=i), 0) // 60) if start + timedelta(days=i) <= today else None} for i in range(7)]
        else:
            totals, counts = [0] * 7, [0] * 7
            d = start
            while d <= upto:
                totals[d.weekday()] += s["by_day"].get(d, 0) // 60
                counts[d.weekday()] += 1
                d += timedelta(days=1)
            days = [{"l": DAY_LETTERS[i], "minutes": round(totals[i] / counts[i]) if counts[i] else 0,
                     "level": lvl(totals[i] / counts[i]) if counts[i] else None} for i in range(7)]

    improve = None
    if share["attention"]:
        lo, hi = local_range(start, end)
        acc = defaultdict(lambda: [0, 0])
        from learning.courses import COMING_SOON_SECTIONS

        for did, ok in (Answer.objects.filter(user=student, created_at__gte=lo, created_at__lt=hi, question__difficulty__in=["medium", "hard"])
                        .exclude(question__skill__domain__section__slug__in=COMING_SOON_SECTIONS)
                        .values_list("question__skill__domain_id", "correct")):
            acc[did][0] += ok
            acc[did][1] += 1
        low = sorted((round(100 * v[0] / v[1]), did, v[1]) for did, v in acc.items() if v[1] >= 3)
        low = [x for x in low if x[0] < 70][:2]
        if low:
            names = dict(Domain.objects.filter(id__in=[x[1] for x in low]).values_list("id", "name"))
            improve = " ".join(f"{names.get(did)}: {pct}% correct on {n} medium and hard questions this {word}." for pct, did, n in low) + \
                " Aptora's recommended practice starts with the weakest skills."
        else:
            improve = f"No unit was below 70% this {word} on medium and hard questions (units need at least 3 answers to count)."

    return {
        "kind": kind, "list": listing, "shared": shared_list(link),
        "report": {"key": cur["key"], "title": f"Week of {start:%B} {start.day}" if kind == "weekly" else cur["title"],
                   "range": span_label(start, end) if kind == "weekly" else cur["title"], "in_progress": end >= today,
                   "stats": stats, "summary": summary, "subjects": subjects, "days": days, "improve": improve},
    }


def plain_report(link, kind, key=None, today=None):
    """Text version of a report for the email digests."""
    data = report(link, kind, key, today)
    r = data["report"]
    if not r:
        return ""
    lines = [r["title"], "", r["summary"], ""]
    for st in r["stats"]:
        lines.append(f"- {st['k']}: {st['v']}" + (f" ({st['d']['text']})" if st.get("d") else ""))
    if r["improve"]:
        lines += ["", "Areas for improvement", r["improve"]]
    return "\n".join(lines)
