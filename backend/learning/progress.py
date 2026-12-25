"""Assessments, progress, goals, achievements, flashcards and games."""
import hashlib
from collections import defaultdict
from datetime import datetime, time, timedelta

from config.parsing import ascii_int
from django.db import transaction
from django.utils import timezone

from .content.games import DAILY_ROTATION, GAMES, MAX_POINTS_PER_ANSWER, SKILL_AREAS, SUBJECTS
from .courses import exam_label
from .services import attempt_display_score
from .models import (
    Achievement, Answer, Attempt, CardState, DailyActivity, Domain, Exam, FlashDeck, GameItem, GameRound, LessonProgress,
    PersonalGoal, PracticeSession, ReviewItem, Section, SkillMastery,
)
from .practice import answer_label, texts, tidy

SCALE = {"sat": (400, 1600), "act": (1, 36)}


def _diagnostics(user, exam=None):
    qs = Attempt.objects.filter(user=user, kind=Attempt.Kind.DIAGNOSTIC)
    return qs.filter(exam=exam) if exam else qs


def _day(dt):
    return timezone.localtime(dt).date().isoformat()


# ---------- Assessments ----------


def assessments(user, profile):
    from .services import diagnostic_overview

    primary = profile.primary_exam
    exams = [primary, Exam.ACT if primary == Exam.SAT else Exam.SAT]
    rows = []
    latest = {}
    for exam in exams:
        dx = _diagnostics(user, exam)
        done = list(dx.filter(status=Attempt.Status.SUBMITTED).order_by("submitted_at"))
        open_ = dx.filter(status=Attempt.Status.IN_PROGRESS).first()
        ov = diagnostic_overview(exam)
        length = f"{ov['minutes']} min · {ov['questions']} Qs"
        for i, a in enumerate(done):
            score = attempt_display_score(a.results)
            shown = str(score) if exam == Exam.ACT and score is not None else f"{a.results['low']}–{a.results['high']}"
            rows.append({"key": f"dx-{a.id}", "name": f"{exam_label(exam)} diagnostic" + (f" (take {i + 1})" if len(done) > 1 else ""),
                         "exam": exam_label(exam), "type": "Diagnostic", "length": length, "status": "done",
                         "result": f"{_day(a.submitted_at)}|{shown}", "to": f"/app/results/{a.id}"})
        if open_:
            to = "/app/act-diagnostic" if exam == Exam.ACT else f"/app/assessments/{open_.id}"
            paused = open_.current_module or f"Q {open_.current + 1}"
            rows.append({"key": f"dx-{open_.id}", "name": f"{exam_label(exam)} diagnostic", "exam": exam_label(exam), "type": "Diagnostic",
                         "length": length, "status": "progress", "result": f"Paused at {paused}", "to": to})
        elif not done:
            rows.append({"key": f"dx-new-{exam}", "name": f"{exam_label(exam)} diagnostic", "exam": exam_label(exam), "type": "Diagnostic",
                         "length": length, "status": "new", "result": "", "start": exam})
        if done:
            latest[exam] = done
    # Only tests that exist are listed: no "coming soon" rows.
    rows += _act_test_rows(user)
    rows += _sat_test_rows(user, profile)

    exam = primary if primary in latest else next(iter(latest), None)
    last = None
    if exam:
        tries = latest[exam]
        a = tries[-1]
        last = {"id": a.id, "exam": exam_label(exam), "date": _day(a.submitted_at), "low": a.results["low"], "high": a.results["high"],
                "score": attempt_display_score(a.results),
                "prev": {"low": tries[-2].results["low"], "high": tries[-2].results["high"], "score": attempt_display_score(tries[-2].results)} if len(tries) > 1 else None}
    open_any = _diagnostics(user).filter(status=Attempt.Status.IN_PROGRESS).first()
    if open_any:
        to = "/app/act-diagnostic" if open_any.exam == Exam.ACT else f"/app/assessments/{open_any.id}"
        nxt = {"title": f"Finish your {exam_label(open_any.exam)} diagnostic", "meta": "Your answers and time are saved.",
               "cta": "Resume", "to": to}
    elif primary not in latest:
        ov = diagnostic_overview(primary)
        nxt = {"title": f"{exam_label(primary)} diagnostic", "meta": f"{ov['questions']} questions · about {ov['minutes']} minutes. Find out where you stand.",
               "cta": "Start", "start": primary}
    else:
        when = timezone.localtime(latest[primary][-1].submitted_at).date()
        days = (timezone.localdate() - when).days
        nxt = {"title": f"Retake the {exam_label(primary)} diagnostic",
               "meta": f"Last taken {days} day{'s' if days != 1 else ''} ago. A retake shows how far you've come; it means the most after a few weeks of lessons and practice.",
               "cta": "Retake", "start": primary}
    return {"rows": rows, "latest": last, "next": nxt}


def _act_test_rows(user):
    """ACT practice tests on the forms: open and finished sittings, then a row to pick a new one."""
    from . import act_runner

    forms = act_runner.forms()
    if not forms:
        return []
    rows = []
    sittings = Attempt.objects.filter(user=user, exam=Exam.ACT, kind__in=act_runner.KINDS).select_related("practice_form").order_by("started_at")
    for a in sittings:
        r = a.results or {}
        only = r.get("only")
        name = f"ACT practice test {a.practice_form.code}" + (f" · {act_runner.SECTION_KEY.get(only, only).title()}" if only else "")
        typ = "Section test" if a.kind == Attempt.Kind.SECTION else "Full-length"
        if a.status == Attempt.Status.IN_PROGRESS:
            rows.append({"key": f"act-{a.id}", "name": name, "exam": "ACT", "type": typ, "length": "", "status": "progress",
                         "result": "Your answers and time are saved.", "to": f"/app/act-test/{a.id}", "cta": "Resume"})
        else:
            secs = r.get("sections") or []
            shown = r.get("composite") if r.get("composite") is not None else (secs[0]["scale"] if secs else "")
            rows.append({"key": f"act-{a.id}", "name": name, "exam": "ACT", "type": typ, "length": "", "status": "done",
                         "result": f"{_day(a.submitted_at)}|{shown}", "to": f"/app/act-test/{a.id}/results", "cta": "View results"})
    n = len(forms)
    full = sum(fs.time_minutes for fs in forms[0].form_sections.all() if fs.section.slug in act_runner.COMPOSITE_SECTIONS)
    rows.append({"key": "act-full-new", "name": f"ACT full-length practice tests ({n})", "exam": "ACT", "type": "Full-length",
                 "length": f"{full // 60} hr {full % 60} min" if full >= 60 else f"{full} min", "status": "new", "result": "",
                 "to": "/app/act-tests", "cta": "Choose a test"})
    times = sorted(fs.time_minutes for fs in forms[0].form_sections.all() if fs.section.slug in act_runner.COMPOSITE_SECTIONS)
    rows.append({"key": "act-section-new", "name": "ACT section tests: English, Math, Reading", "exam": "ACT", "type": "Section test",
                 "length": f"{times[0]} to {times[-1]} min" if times else "", "status": "new", "result": "", "to": "/app/act-tests", "cta": "Choose a section"})
    return rows



def _sat_test_rows(user, profile):
    """SAT practice tests: the student's sittings, then (for SAT, Both and Not sure students) rows to pick a new one."""
    from . import sat_runner

    rows = []
    sittings = Attempt.objects.filter(user=user, exam=Exam.SAT, kind__in=sat_runner.KINDS).select_related("practice_form").order_by("started_at")
    for a in sittings:
        r = a.results or {}
        only = r.get("only")
        name = f"SAT practice test {a.practice_form.code}" + (f" · {sat_runner.SECTION_NAME[sat_runner.SECTION_KEY[only]]}" if only in sat_runner.SECTION_KEY else "")
        typ = "Section test" if a.kind == Attempt.Kind.SECTION else "Full-length"
        if a.status == Attempt.Status.IN_PROGRESS:
            rows.append({"key": f"sat-{a.id}", "name": name, "exam": "SAT", "type": typ, "length": "", "status": "progress",
                         "result": "Your answers and time are saved.", "to": f"/app/sat-test/{a.id}", "cta": "Resume"})
        else:
            secs = r.get("sections") or []
            shown = r.get("total_score") if r.get("total_score") is not None else (secs[0]["scale"] if secs else "")
            rows.append({"key": f"sat-{a.id}", "name": name, "exam": "SAT", "type": typ, "length": "", "status": "done",
                         "result": f"{_day(a.submitted_at)}|{shown}", "to": f"/app/sat-test/{a.id}/results", "cta": "View results"})
    forms = sat_runner.forms()
    if not forms or profile.exam == profile.Goal.ACT:
        return rows
    sections = sat_runner._section_rows(forms[0], {m.id: m.questions.count() for fs in forms[0].form_sections.all() for m in fs.modules.all()})
    full = sum(s["minutes"] for s in sections)
    rows.append({"key": "sat-full-new", "name": f"SAT full-length practice tests ({len(forms)})", "exam": "SAT", "type": "Full-length",
                 "length": f"{full // 60} hr {full % 60} min" if full >= 60 else f"{full} min", "status": "new", "result": "",
                 "to": "/app/sat-tests", "cta": "Choose a test"})
    times = sorted(s["minutes"] for s in sections)
    rows.append({"key": "sat-section-new", "name": "SAT section tests: Reading and Writing, Math", "exam": "SAT", "type": "Section test",
                 "length": f"{times[0]} to {times[-1]} min" if times else "", "status": "new", "result": "", "to": "/app/sat-tests", "cta": "Choose a section"})
    return rows


# ---------- Progress ----------


def domain_accuracy(user, exam):
    """Accuracy on medium and hard questions per unit, plus skill counts."""
    stats = defaultdict(lambda: [0, 0])
    for did, ok in Answer.objects.filter(user=user, question__skill__domain__section__exam=exam, question__difficulty__in=["medium", "hard"]).values_list("question__skill__domain_id", "correct"):
        stats[did][1] += 1
        stats[did][0] += ok
    levels = dict(SkillMastery.objects.filter(user=user).values_list("skill_id", "level"))
    out = []
    for sec in Section.objects.filter(exam=exam).order_by("order"):
        rows = []
        for d in Domain.objects.filter(section=sec).prefetch_related("skills").order_by("order"):
            right, total = stats[d.id]
            skills = list(d.skills.all())
            rows.append({"slug": d.slug, "name": d.name, "weight": d.weight, "answered": total,
                         "pct": round(100 * right / total) if total >= 3 else None,
                         "skills": len(skills), "mastered": sum(1 for s in skills if levels.get(s.id) == 3)})
        out.append({"name": sec.name, "course": sec.slug, "rows": rows})
    return out


def heatmap(user, weeks=7):
    today = timezone.localdate()
    start = today - timedelta(days=today.weekday()) - timedelta(weeks=weeks - 1)
    mins = {d: s // 60 for d, s in DailyActivity.objects.filter(user=user, date__gte=start).values_list("date", "seconds")}
    out = []
    for w in range(weeks):
        monday = start + timedelta(weeks=w)
        out.append({"label": monday.isoformat(), "days": [
            {"date": (monday + timedelta(days=i)).isoformat(), "minutes": mins.get(monday + timedelta(days=i), 0) if monday + timedelta(days=i) <= today else None,
             "today": monday + timedelta(days=i) == today} for i in range(7)]})
    studied = sum(1 for d, m in mins.items() if m > 0)
    elapsed = (today - start).days + 1
    return out, studied, elapsed


def progress_payload(user, profile, exam):
    from .services import streak_info

    tries = list(_diagnostics(user, exam).filter(status=Attempt.Status.SUBMITTED).order_by("submitted_at"))
    goal = profile.target_score if profile.primary_exam == exam else None
    today = timezone.localdate()
    score = None
    if tries:
        first, last = tries[0].results, tries[-1].results
        score = {"low": last["low"], "high": last["high"], "now": last["mid"], "start": first["mid"], "start_date": _day(tries[0].submitted_at),
                 "score": attempt_display_score(last), "start_score": attempt_display_score(first),
                 "goal": goal, "scale": SCALE[exam], "count": len(tries),
                 "days_left": (profile.effective_test_date - today).days if profile.effective_test_date and profile.effective_test_date >= today and profile.primary_exam == exam else None}
    from .courses import COMING_SOON_SECTIONS

    sections = domain_accuracy(user, exam)
    for s in sections:
        s["coming_soon"] = s["course"] in COMING_SOON_SECTIONS
    live = [s for s in sections if not s["coming_soon"]]  # Science never becomes "Focus next" or "Not started"
    rated = [r for s in live for r in s["rows"] if r["pct"] is not None and r["answered"] >= 5]
    cards = []
    if rated:
        best = max(rated, key=lambda r: r["pct"])
        cards.append({"kind": "best", "title": f"{best['name']} · {best['pct']}%",
                      "desc": f"Your strongest area on medium and hard questions. {best['mastered']} of {best['skills']} skills mastered."})
        if len(rated) > 1:
            focus = min(rated, key=lambda r: (r["pct"], -(r["weight"] or 0)))
            cards.append({"kind": "focus", "title": f"{focus['name']} · {focus['pct']}%",
                          "desc": (f"It's about {focus['weight']}% of the section, so it's worth a lot of points." if (focus["weight"] or 0) >= 25
                                   else "Your lowest accuracy right now."), "course": next(s["course"] for s in live if focus in s["rows"])})
    untouched = [r["name"] for s in live for r in s["rows"] if r["answered"] == 0]
    if untouched and len(cards) < 3:
        cards.append({"kind": "new", "title": f"{len(untouched)} unit{'s' if len(untouched) != 1 else ''} not started", "desc": ", ".join(untouched[:3]) + ("…" if len(untouched) > 3 else "")})
    st = streak_info(user, profile.daily_minutes)
    weeks, studied, elapsed = heatmap(user)
    return {
        "exam": exam, "exam_label": exam_label(exam), "score": score, "sections": sections, "cards": cards,
        "streak": {"current": st["streak"], "best": st["best"], "studied": studied, "days": elapsed},
        "weeks": weeks, "goal_minutes": profile.daily_minutes,
        "tests": [{"id": a.id, "name": f"{exam_label(exam)} diagnostic", "date": _day(a.submitted_at), "low": a.results["low"], "high": a.results["high"],
                   "score": attempt_display_score(a.results),
                   "delta": (a.results["mid"] - tries[i - 1].results["mid"]) if i else None} for i, a in enumerate(tries)][::-1],
    }


# ---------- Goals ----------

WEEKLY = {"lessons": 3, "questions": 50, "cleared": 5}


def goals_payload(user, profile):
    from .services import streak_info, summary

    s = summary(user)
    today = timezone.localdate()
    monday = today - timedelta(days=today.weekday())
    goal = max(1, profile.daily_minutes) * 60
    rows = dict(DailyActivity.objects.filter(user=user, date__gte=today - timedelta(days=13)).values_list("date", "seconds"))
    last14 = [{"date": (today - timedelta(days=i)).isoformat(), "label": (today - timedelta(days=i)).strftime("%a")[0],
               "met": rows.get(today - timedelta(days=i), 0) >= goal, "today": i == 0} for i in range(13, -1, -1)]
    week_secs = sum(sec for d, sec in DailyActivity.objects.filter(user=user, date__gte=monday).values_list("date", "seconds"))
    planned = max(1, profile.study_days.count("1"))
    start = timezone.make_aware(datetime.combine(monday, time.min))
    weekly = [
        {"key": "minutes", "label": f"Study {round(profile.daily_minutes * planned / 60, 1):g} hours", "value": week_secs // 60, "target": profile.daily_minutes * planned, "unit": "min"},
        {"key": "lessons", "label": f"Complete {WEEKLY['lessons']} lessons", "value": LessonProgress.objects.filter(user=user, completed_at__gte=start).count(), "target": WEEKLY["lessons"]},
        {"key": "questions", "label": f"Answer {WEEKLY['questions']} questions", "value": Answer.objects.filter(user=user, created_at__gte=start).count(), "target": WEEKLY["questions"]},
        {"key": "cleared", "label": f"Clear {WEEKLY['cleared']} mistakes", "value": ReviewItem.objects.filter(user=user, cleared_at__gte=start).count(), "target": WEEKLY["cleared"]},
    ]
    st = streak_info(user, profile.daily_minutes)
    return {
        "goal_minutes": profile.daily_minutes, "today_minutes": s["today_minutes"],
        "streak": st["streak"], "best": st["best"], "days": last14,
        "weekly": weekly, "milestones": milestones(user, profile),
        "personal": [{"id": g.id, "text": g.text, "done": g.done} for g in PersonalGoal.objects.filter(user=user)],
    }


def milestones(user, profile):
    exam = profile.primary_exam
    tries = list(_diagnostics(user, exam).filter(status=Attempt.Status.SUBMITTED).order_by("submitted_at"))
    first_lesson = LessonProgress.objects.filter(user=user, completed_at__isnull=False).order_by("completed_at").first()
    skill_ids = list(Domain.objects.filter(section__exam=exam).values_list("skills__id", flat=True))
    familiar = SkillMastery.objects.filter(user=user, skill_id__in=skill_ids, level__gte=1).count()
    half = max(1, len(skill_ids) // 2)
    out = [
        {"title": "Take the diagnostic", "done": bool(tries), "date": _day(tries[0].submitted_at) if tries else None},
        {"title": "Finish your first lesson", "done": bool(first_lesson), "date": _day(first_lesson.completed_at) if first_lesson else None},
        {"title": f"Reach Familiar on {half} skills", "done": familiar >= half, "progress": f"{min(familiar, half)} of {half}"},
        {"title": "Retake the diagnostic", "done": len(tries) > 1, "date": _day(tries[1].submitted_at) if len(tries) > 1 else None},
    ]
    nxt = next((m for m in out if not m["done"]), None)
    if nxt:
        nxt["next"] = True
    today = timezone.localdate()
    test = None
    if profile.effective_test_date:
        test = {"title": f"{exam_label(exam)} test day" + (f" · target {profile.target_score}" if profile.target_score else ""),
                "date": profile.effective_test_date.isoformat(), "days": (profile.effective_test_date - today).days}
    return {"steps": out, "test": test}


# ---------- Achievements ----------


def _best_streak(user, profile):
    from .services import streak_info

    return streak_info(user, profile.daily_minutes)["best"]


def catalog(user, profile):
    """Every badge with its current progress. (current, total) or None for yes/no badges."""
    exam = profile.primary_exam
    levels = dict(SkillMastery.objects.filter(user=user).values_list("skill_id", "level"))
    groups = []
    mastery = []
    for d in Domain.objects.filter(section__exam=exam).prefetch_related("skills").order_by("section__order", "order"):
        ids = [s.id for s in d.skills.all()]
        if len(ids) >= 2:
            mastery.append((f"master-{d.slug}", f"{d.name}", f"Master every {d.name} skill", "award",
                            sum(1 for i in ids if levels.get(i) == 3), len(ids)))
    familiar = sum(1 for lv in levels.values() if lv >= 1)
    mastery = [("first-familiar", "First Steps", "Reach Familiar on any skill", "footprints", min(familiar, 1), 1),
               ("ten-familiar", "Ten Skills", "Reach Familiar on 10 skills", "layers", min(familiar, 10), 10)] + mastery
    groups.append(("Skill mastery", mastery))

    best = _best_streak(user, profile)
    groups.append(("Study streaks", [
        ("streak-3", "Three in a Row", "3-day streak", "flame", min(best, 3), 3),
        ("streak-7", "One Week", "7-day streak", "flame", min(best, 7), 7),
        ("streak-14", "Two Weeks", "14-day streak", "flame", min(best, 14), 14),
        ("streak-30", "Month Strong", "30-day streak", "flame", min(best, 30), 30),
    ]))

    daily = PracticeSession.objects.filter(user=user, mode="daily", finished_at__isnull=False).count()
    lessons = LessonProgress.objects.filter(user=user, completed_at__isnull=False).count()
    rounds = list(GameRound.objects.filter(user=user).order_by("created_at").values_list("game", "score"))
    pb, top = 0, {}
    for game, score in rounds:
        if game in top and score > top[game]:
            pb = 1
        top[game] = max(top.get(game, 0), score)
    groups.append(("Challenges", [
        ("daily-5", "Daily Five", "Answer today's question on 5 days", "zap", min(daily, 5), 5),
        ("lessons-5", "Five Lessons", "Complete 5 lessons", "book-open", min(lessons, 5), 5),
        ("personal-best", "Personal Best", "Beat your own high score in a game", "trophy", pb, 1),
        ("rounds-10", "Game On", "Play 10 game rounds", "gamepad-2", min(len(rounds), 10), 10),
    ]))

    tries = list(_diagnostics(user, exam).filter(status=Attempt.Status.SUBMITTED).order_by("submitted_at"))
    gain = (tries[-1].results["mid"] - tries[0].results["mid"]) if len(tries) > 1 else 0
    need = 2 if exam == Exam.ACT else 50
    cleared = ReviewItem.objects.filter(user=user, cleared_at__isnull=False).count()
    reached = bool(tries and profile.target_score and tries[-1].results["high"] >= profile.target_score)
    groups.append(("Milestones", [
        ("baseline", "Baseline", "Take your first diagnostic", "clipboard-check", min(len(tries), 1), 1),
        ("clean-slate", "Clean Slate", "Clear 10 mistakes", "rotate-ccw", min(cleared, 10), 10),
        ("gain", f"+{need} Club", f"Raise your diagnostic midpoint by {need}", "trending-up", max(0, min(gain, need)), need),
        ("goal", "Goal Reached", "Reach your target in a practice range", "target", int(reached), 1),
    ]))
    return groups


@transaction.atomic
def achievements_payload(user, profile):
    groups = catalog(user, profile)
    have = dict(Achievement.objects.filter(user=user).values_list("key", "earned_at"))
    new = [Achievement(user=user, key=k) for _, items in groups for k, *_, cur, total in items if cur >= total and k not in have]
    Achievement.objects.bulk_create(new, ignore_conflicts=True)
    have = dict(Achievement.objects.filter(user=user).values_list("key", "earned_at"))
    out = []
    for name, items in groups:
        rows = []
        for key, title, desc, icon, cur, total in items:
            earned = have.get(key)
            rows.append({"key": key, "name": title, "desc": desc, "icon": icon, "earned": _day(earned) if earned else None,
                         "current": cur, "total": total})
        out.append({"name": name, "items": rows})
    earned = [r for g in out for r in g["items"] if r["earned"]]
    latest = max(earned, key=lambda r: r["earned"]) if earned else None
    return {"groups": out, "earned": len(earned), "total": sum(len(g["items"]) for g in out), "latest": latest}


# ---------- Flashcards ----------

NEW_PER_DAY = 10
MAX_QUEUE = 40


def _intervals(state):
    i = state.interval if state else 0
    return {"good": 1 if i == 0 else max(i + 1, round(i * 2.5)), "easy": 4 if i == 0 else max(i + 2, round(i * 3.5))}


def all_cards(user):
    cards = []
    for d in FlashDeck.objects.prefetch_related("cards"):
        for c in d.cards.all():
            cards.append({"id": f"{d.slug}:{c.key}", "deck": d.slug, "deck_name": d.name, "front": c.front, "back": c.back, "example": c.example})
    items = (ReviewItem.objects.filter(user=user, times_missed__gt=0, cleared_at__isnull=True)
             .select_related("question__skill").order_by("-last_missed_at")[:50])
    for it in items:
        q = it.question
        passage, prompt, _ = texts(q)
        front = tidy(passage, 180) + "\n\n" + tidy(prompt, 160) if passage else tidy(prompt, 220)
        cards.append({"id": f"mistake:{q.id}", "deck": "mistakes", "deck_name": "From your mistakes", "front": front,
                      "back": answer_label(q), "example": q.explanation})
    return cards


def flashcards_payload(user, deck=None):
    today = timezone.localdate()
    cards = all_cards(user)
    states = {s.card: s for s in CardState.objects.filter(user=user)}
    new_today = CardState.objects.filter(user=user, created_at__date=today).count()
    new_left = max(0, NEW_PER_DAY - new_today)

    def status(c):
        s = states.get(c["id"])
        if not s:
            return "new"
        return "due" if s.due_on <= today else "later"

    decks = []
    from .courses import COMING_SOON_DECKS

    meta = {d.slug: {"name": d.name, "icon": d.icon, "meta": d.meta}
            for d in FlashDeck.objects.all() if d.slug not in COMING_SOON_DECKS or d.slug == deck}
    for slug in list(meta) + (["mistakes"] if any(c["deck"] == "mistakes" for c in cards) else []):
        dc = [c for c in cards if c["deck"] == slug]
        strong = sum(1 for c in dc if states.get(c["id"]) and states[c["id"]].interval >= 7)
        decks.append({"slug": slug, "name": meta[slug]["name"] if slug in meta else "From your mistakes",
                      "icon": meta[slug]["icon"] if slug in meta else "rotate-ccw",
                      "meta": meta[slug]["meta"] if slug in meta else "Questions you missed in practice",
                      "total": len(dc), "due": sum(1 for c in dc if status(c) == "due"), "new": sum(1 for c in dc if status(c) == "new"),
                      "pct": round(100 * strong / len(dc)) if dc else 0})
    pool = [c for c in cards if c["deck"] == deck] if deck else [c for c in cards if c["deck"] not in COMING_SOON_DECKS]
    due = [c for c in pool if status(c) == "due"]
    new = [c for c in pool if status(c) == "new"][:new_left]
    queue = (sorted(due, key=lambda c: states[c["id"]].due_on) + new)[:MAX_QUEUE]
    for c in queue:
        c["is_new"] = c["id"] not in states
        c["next"] = _intervals(states.get(c["id"]))
    buckets = {"long": 0, "reviewing": 0, "learning": 0, "new": 0}
    for c in cards:
        s = states.get(c["id"])
        buckets["new" if not s else "long" if s.interval >= 21 else "reviewing" if s.interval >= 7 else "learning"] += 1
    return {"queue": queue, "decks": decks, "strength": buckets, "deck": deck,
            "mistake_cards": sum(1 for c in cards if c["deck"] == "mistakes")}


def rate_card(user, card_id, rating, elapsed=0):
    from .services import record_study

    valid = {c["id"] for c in all_cards(user)}
    if card_id not in valid or rating not in ("again", "good", "easy"):
        return None
    today = timezone.localdate()
    s = CardState.objects.filter(user=user, card=card_id).first()
    nxt = _intervals(s)
    if not s:
        s = CardState(user=user, card=card_id, due_on=today)
    if rating == "again":
        if s.reps:
            s.lapses += 1
        s.interval = 0
        s.due_on = today
    else:
        s.interval = nxt[rating]
        s.due_on = today + timedelta(days=s.interval)
    s.reps += 1
    s.reviewed_at = timezone.now()
    s.save()
    record_study(user, elapsed)
    return {"interval": s.interval, "due_on": s.due_on.isoformat()}


# ---------- Games ----------


def game_meta(slug):
    g = next((g for g in GAMES if g[0] == slug), None)
    if not g:
        return None
    slug, name, cat, desc, skill, diff, icon = g
    return {"slug": slug, "name": name, "category": cat, "desc": desc, "skill": skill, "difficulty": diff, "icon": icon}


WEAK_SUBJECT_MIN_ANSWERS = 8  # graded answers in each subject before one is called the weaker


def _subject(slug, code):
    """A legacy unit's Section slug, or a course-map unit's section code (those units have no Section), as a subject."""
    key = (slug or code or "").lower()
    if not key or "sci" in key:
        return None
    return "math" if "math" in key else "english"


def weak_subject(user):
    """"math" or "english" (English, reading and writing): the subject with the lower accuracy across the
    student's graded answers, once both have enough of them. None when there isn't enough to compare, or a tie.

    Only answers from before today count, so the answer, and the daily challenge picked from it, can't change
    during the day: the reminder's link and the Games page name the same game until midnight."""
    from datetime import datetime, time

    from django.db.models import Count, Q

    midnight = timezone.make_aware(datetime.combine(timezone.localdate(), time.min))
    tally = {"math": [0, 0], "english": [0, 0]}
    rows = (Answer.objects.filter(user=user, created_at__lt=midnight, question__skill__domain__is_whole_test=False)
            .values_list("question__skill__domain__section__slug", "question__skill__domain__section_code")
            .annotate(n=Count("id"), right=Count("id", filter=Q(correct=True))))
    for slug, code, total, right in rows:
        subject = _subject(slug, code)
        if subject is None:  # Science, or a unit with neither a section nor a section code
            continue
        tally[subject][0] += right
        tally[subject][1] += total
    if any(t[1] < WEAK_SUBJECT_MIN_ANSWERS for t in tally.values()):
        return None
    math, english = (t[0] / t[1] for t in (tally["math"], tally["english"]))
    return None if math == english else "math" if math < english else "english"


def daily_game(user=None):
    """Today's daily challenge. The same for everyone by date; for a student with a weaker subject, the same
    date pick but among that subject's games."""
    n = int(hashlib.sha256(timezone.localdate().isoformat().encode()).hexdigest(), 16)
    weak = weak_subject(user) if user is not None else None
    pool = [s for s in DAILY_ROTATION if SUBJECTS.get(s) == weak] if weak else []
    pool = pool or DAILY_ROTATION
    return pool[n % len(pool)]


def games_payload(user):
    from .models import Skill

    skills = dict(Skill.objects.filter(slug__in=[g[4] for g in GAMES]).values_list("slug", "name"))
    rounds = list(GameRound.objects.filter(user=user))
    best = defaultdict(int)
    count = defaultdict(int)
    for r in rounds:
        best[r.game] = max(best[r.game], r.score)
        count[r.game] += 1
    games = []
    for g in GAMES:
        m = game_meta(g[0])
        m.update({"skill_name": SKILL_AREAS.get(g[0]) or skills.get(m["skill"], ""), "best": best.get(g[0]), "rounds": count.get(g[0], 0),
                  "subject": SUBJECTS.get(g[0])})
        games.append(m)
    names = {g[0]: g[1] for g in GAMES}
    recent = []
    running = defaultdict(int)
    flags = {}
    for r in sorted(rounds, key=lambda r: r.created_at):
        flags[r.id] = r.score > running[r.game] and r.score > 0
        running[r.game] = max(running[r.game], r.score)
    for r in rounds[:6]:
        recent.append({"game": names.get(r.game, r.game), "slug": r.game, "date": _day(r.created_at), "score": r.score,
                       "correct": r.correct, "answered": r.answered, "best": flags.get(r.id, False) and r.score == best[r.game]})
    weak = weak_subject(user)
    return {"games": games, "daily": daily_game(user), "focus": weak, "recent": recent}


def _round_seconds(slug, seconds, since=None):
    """Study seconds for a round, clamped per game, in pieces record_study accepts. Old clients send nothing: 60.

    `since` is the student's previous round. A round can't count more time than has passed since then, so posting
    rounds back to back can't fill the daily goal (which also opens Ace's Obby)."""
    from .content.games import GAME_MAX_SECONDS, MAX_ROUND_SECONDS, ROUND_SECONDS
    from .services import MAX_STUDY_INCREMENT

    try:
        given = None if seconds is None or isinstance(seconds, bool) else int(seconds)
    except (TypeError, ValueError):
        given = None
    total = ROUND_SECONDS if given is None else max(0, min(given, GAME_MAX_SECONDS.get(slug, MAX_ROUND_SECONDS)))
    if since is not None:
        total = min(total, max(0, int((timezone.now() - since).total_seconds())))
    out = []
    while total > 0:
        out.append(min(total, MAX_STUDY_INCREMENT))
        total -= out[-1]
    return out


def record_round(user, slug, data):
    from .services import get_profile, record_study

    if not game_meta(slug):
        return None
    # Client numbers: ASCII digits only; negatives, junk and huge values count as 0 or are capped.
    answered = min(ascii_int(data.get("answered")) or 0, 120)
    correct = min(ascii_int(data.get("correct")) or 0, answered)
    score = min(ascii_int(data.get("score")) or 0, correct * MAX_POINTS_PER_ANSWER)
    streak = min(ascii_int(data.get("best_streak")) or 0, correct)
    prev = max(GameRound.objects.filter(user=user, game=slug).values_list("score", flat=True), default=0)
    last_at = GameRound.objects.filter(user=user).values_list("created_at", flat=True).first()  # newest first
    rnd = GameRound.objects.create(user=user, game=slug, score=score, correct=correct, answered=answered, best_streak=streak,
                             daily=bool(data.get("daily")) and slug == daily_game(user))
    xp = min(correct, 30)
    if xp:
        p = get_profile(user)
        p.xp += xp
        p.save(update_fields=["xp"])
    if answered:
        for chunk in _round_seconds(slug, data.get("seconds"), last_at):
            record_study(user, chunk)
    if prev and score > prev:
        from accounts.models import Notification
        from accounts.notify import notify

        notify(user, f"best:{rnd.id}", Notification.Category.ACHIEVEMENT, "New personal best",
               f"You scored {score:,} in {game_meta(slug)['name']}. Your previous best was {prev:,}.", "/app/games", "trophy")
    return {"best": max(prev, score), "previous_best": prev, "is_best": score > prev and prev > 0, "first": prev == 0, "xp": xp}


def game_items(slug):
    """The bank for a game with fixed content, shaped for the frontend. Empty for generated games."""
    out = []
    for it in GameItem.objects.filter(game=slug):
        if it.ok is not None:
            out.append({"key": it.key, "text": it.text, "ok": it.ok, "why": it.why})
        else:
            out.append({"key": it.key, "text": it.text, "answer": it.answer, "wrong": it.wrong, "why": it.why})
    return out
