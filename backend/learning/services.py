"""Scoring, mastery, study time and the student summary. Views stay thin; the rules live here."""
from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from .models import Answer, Attempt, DailyActivity, Exam, Question, Section, Skill, SkillMastery, StudyProfile
from .courses import course_info

WEIGHT = {"easy": 1, "medium": 2, "hard": 3}
XP_PER_CORRECT = 2
XP_PER_LEVEL = 400
MAX_STUDY_INCREMENT = 300  # seconds credited per save, so a tab left open can't inflate study time


def get_profile(user):
    profile, _ = StudyProfile.objects.get_or_create(user=user)
    return profile


# ---------- Study time ----------


def record_study(user, seconds):
    seconds = max(0, min(int(seconds or 0), MAX_STUDY_INCREMENT))
    if not seconds:
        return
    day, _ = DailyActivity.objects.get_or_create(user=user, date=timezone.localdate())
    DailyActivity.objects.filter(pk=day.pk).update(seconds=day.seconds + seconds)
    from knowledge.goals import check_daily_goal

    check_daily_goal(user)  # .update() sends no signal: record daily_goal_hit here, the moment the goal is met


def record_timed_study(user, started_at, limit_seconds, answers, timed_out):
    """Study time for one closed ACT module or section, credited once, when it closes.

    The server owns these clocks, so the time is the clock's own: from Start to the close, never past the time
    limit. A section that ran out of time may have been left open (closed only when the student came back), so
    it counts up to the latest `Answer.updated_at` in it instead (an answer saved, changed or resent, or a graph
    saved), or `created_at` on rows from before that column. Called inside the close's lock, after the guard that
    makes a repeated or racing close a no-op, so it is credited once per close whatever was resubmitted before.
    """
    if started_at is None:
        return 0
    end = min(timezone.now(), started_at + timedelta(seconds=max(0, int(limit_seconds or 0))))
    if timed_out:
        from django.db.models import Max
        from django.db.models.functions import Coalesce

        # The last save: updated_at moves when an answer is changed; rows from before it existed have only created_at.
        last = answers.aggregate(last=Max(Coalesce("updated_at", "created_at")))["last"]
        end = min(end, last) if last else started_at
    total = max(0, int((end - started_at).total_seconds()))
    left = total
    while left > 0:  # in pieces record_study accepts
        record_study(user, min(left, MAX_STUDY_INCREMENT))
        left -= MAX_STUDY_INCREMENT
    return total


def streak_info(user, goal_minutes):
    """Consecutive days the daily goal was met, ending today (or yesterday if today isn't done yet)."""
    today = timezone.localdate()
    goal = max(1, goal_minutes) * 60
    rows = dict(
        DailyActivity.objects.filter(user=user, date__gte=today - timedelta(days=400)).values_list("date", "seconds")
    )
    met = lambda d: rows.get(d, 0) >= goal  # noqa: E731
    day = today if met(today) else today - timedelta(days=1)
    streak = 0
    while met(day):
        streak += 1
        day -= timedelta(days=1)
    week = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        week.append({"date": d.isoformat(), "day": "Today" if i == 0 else d.strftime("%a")[0], "met": met(d), "today": i == 0})
    best, run = 0, 0
    for i in range(400, -1, -1):
        run = run + 1 if met(today - timedelta(days=i)) else 0
        best = max(best, run)
    return {"streak": streak, "best": best, "today_seconds": rows.get(today, 0), "week": week}


# ---------- Diagnostic ----------


def start_diagnostic(user, exam=None):
    """Resume the open diagnostic, or start one for `exam` (default: the student's primary exam)."""
    profile = get_profile(user)
    exam = exam if exam in (Exam.SAT, Exam.ACT) else profile.primary_exam
    if exam == Exam.ACT:
        from learning.act_dx import start as start_act

        attempt, _ = start_act(user)
        return attempt
    open_attempt = Attempt.objects.filter(
        user=user, kind=Attempt.Kind.DIAGNOSTIC, exam=exam, status=Attempt.Status.IN_PROGRESS
    ).first()
    if open_attempt:
        return open_attempt
    from learning import sat_dx

    return sat_dx.start(user)


def diagnostic_overview(exam):
    if exam == Exam.ACT:
        from learning.act_dx import diagnostic_overview_act

        return diagnostic_overview_act()
    from learning.sat_dx import overview

    return overview()


def _round10(x):
    return int(round(x / 10.0)) * 10


def _section_score(exam, weighted_pct, route=""):
    if exam == Exam.ACT:
        return max(1, min(36, round(1 + 35 * weighted_pct)))
    # Adaptive SAT: the easier second module caps the section near 600; the harder one starts near 400.
    if route == "easy":
        return max(200, min(600, _round10(200 + 400 * weighted_pct)))
    if route == "hard":
        return max(400, min(800, _round10(400 + 400 * weighted_pct)))
    return max(200, min(800, _round10(200 + 600 * weighted_pct)))


def sat_route(attempt, section_id):
    if attempt.exam != Exam.SAT or not attempt.served_modules:
        return ""
    from learning.sat_dx import route_of

    return route_of(attempt, section_id)


def score_range(exam, section_scores):
    """Practice score range from section scores. A short diagnostic gives a wide range on purpose."""
    if exam == Exam.ACT:
        mid = round(sum(section_scores) / len(section_scores)) if section_scores else 1
        return max(1, mid - 2), min(36, mid + 2), mid
    mid = sum(section_scores)
    return max(400, _round10(mid - 60)), min(1600, _round10(mid + 60)), mid


@transaction.atomic
def grade(attempt):
    """Score a diagnostic sitting, update mastery and XP, and store the results. Returns the results dict.
    Locks the sitting: a second (or concurrent) call returns the stored results without grading again."""
    if attempt.kind != Attempt.Kind.DIAGNOSTIC:
        raise ValueError("grade() is for diagnostics; practice tests are graded by act_runner.")
    locked = Attempt.objects.select_for_update().get(pk=attempt.pk)
    if locked.status == Attempt.Status.SUBMITTED:
        attempt.refresh_from_db()
        return locked.results
    attempt = locked
    questions = {q.id: q for q in Question.objects.filter(id__in=attempt.question_ids).select_related("skill__domain__section")}
    ordered = [questions[i] for i in attempt.question_ids if i in questions]
    answers = {int(k): v for k, v in (attempt.answers or {}).items()}

    sections, skills = {}, {}
    correct_total = 0
    log = []
    from .practice import is_correct

    for q in ordered:
        dom, sk = q.skill.domain, q.skill
        info = course_info(dom)
        given = answers.get(q.id)
        if q.is_spr:
            text = given if isinstance(given, str) else ""
            ok = bool(text) and is_correct(q, text=text)
            log.append(Answer(user=attempt.user, question=q, attempt=attempt, choice=None, text=text[:40], correct=ok,
                              source=Answer.Source.DIAGNOSTIC))
        else:
            choice = given if isinstance(given, int) else None
            ok = choice is not None and choice == q.answer
            log.append(Answer(user=attempt.user, question=q, attempt=attempt, choice=choice, correct=ok,
                              source=Answer.Source.DIAGNOSTIC))
        correct_total += ok
        sid = dom.section_id or 0
        s = sections.setdefault(sid, {"id": sid, "name": info["name"], "order": info["order"], "w": 0, "wc": 0, "domains": {}})
        s["w"] += WEIGHT[q.difficulty]
        s["wc"] += WEIGHT[q.difficulty] * ok
        d = s["domains"].setdefault(dom.id, {"name": dom.name, "order": dom.order, "correct": 0, "total": 0})
        d["total"] += 1
        d["correct"] += ok
        k = skills.setdefault(sk.id, {"slug": sk.slug, "name": sk.name, "correct": 0, "total": 0, "not_easy": 0})
        k["total"] += 1
        k["correct"] += ok
        k["not_easy"] += q.difficulty != "easy"

    section_rows = []
    for s in sorted(sections.values(), key=lambda s: s["order"]):
        pct = s["wc"] / s["w"] if s["w"] else 0
        route = sat_route(attempt, s["id"])
        score = _section_score(attempt.exam, pct, route)
        section_rows.append({
            "name": s["name"], "score": score, **({"route": route} if route else {}),
            "domains": [{"name": d["name"], "correct": d["correct"], "total": d["total"]} for d in sorted(s["domains"].values(), key=lambda d: d["order"])],
        })
    low, high, mid = score_range(attempt.exam, [s["score"] for s in section_rows])

    # Mastery: a diagnostic can only make a skill Familiar (all its questions right at medium or harder).
    moved = 0
    for sk_id, k in skills.items():
        m, _ = SkillMastery.objects.get_or_create(user=attempt.user, skill_id=sk_id)
        m.attempted += k["total"]
        m.correct += k["correct"]
        earned = 1 if k["correct"] == k["total"] and k["not_easy"] else 0
        if earned > m.level:
            m.level = earned
            moved += 1
        m.save()

    Answer.objects.bulk_create(log)
    from .mastery import update_mastery
    from .practice import update_review

    for a in log:
        if not a.correct:
            update_review(attempt.user, a.question, False, a.choice, a.text)

    update_mastery(attempt.user, list(skills))

    profile = get_profile(attempt.user)
    profile.xp += XP_PER_CORRECT * correct_total
    profile.save(update_fields=["xp"])

    strengths = sorted([k for k in skills.values() if k["correct"] == k["total"]], key=lambda k: -k["total"])
    needs = sorted([k for k in skills.values() if k["correct"] < k["total"]], key=lambda k: k["correct"] / k["total"])
    results = {
        "low": low, "high": high, "mid": mid,
        "correct": correct_total, "total": len(ordered),
        "seconds_used": (attempt.results or {}).get("seconds_before", 0) + attempt.time_limit - attempt.time_left,
        "skills_moved": moved,
        "sections": section_rows,
        "strengths": [{"name": k["name"], "correct": k["correct"], "total": k["total"]} for k in strengths[:4]],
        "needs_work": [{"slug": k["slug"], "name": k["name"], "correct": k["correct"], "total": k["total"]} for k in needs[:4]],
    }
    attempt.results = results
    attempt.status = Attempt.Status.SUBMITTED
    attempt.submitted_at = timezone.now()
    attempt.save()
    from family.events import test_completed

    from .hooks import attempt_graded

    transaction.on_commit(lambda: test_completed(attempt))
    attempt_graded(attempt, "diagnostic_complete", {"exam": attempt.exam, "low": results["low"], "high": results["high"]})
    return results


# ---------- Summary (nav + dashboard) ----------


def exam_label(exam):
    return dict(Exam.choices).get(exam, exam.upper())


def plan_for(user, profile, latest):
    """Today's plan: the next lesson, practice on a weak skill, and review of missed diagnostic questions."""
    from .courses import up_next, weak_slugs

    if not latest:
        return []
    weak = weak_slugs(user, latest.exam)
    lesson, resume = up_next(user, list(Section.objects.filter(exam=latest.exam)), weak_slugs=weak)
    items = []
    if lesson:
        section = getattr(lesson.chapter, "course", None) or lesson.chapter.domain.section
        items.append({
            "kind": "lesson", "title": f"{'Finish' if resume else 'Lesson'}: {lesson.title}",
            "meta": f"{(section.title or section.name) if section else course_info(lesson.chapter.domain)['title']} · {lesson.chapter.name} · about {lesson.minutes} min",
            "to": f"/app/lessons/{lesson.slug}",
        })
    taught = {s.slug for s in lesson.skills.all()} if lesson else set()
    from .courses import COMING_SOON_SECTIONS

    by_slug = {s.slug: s for s in Skill.objects.filter(slug__in=weak).exclude(domain__section__slug__in=COMING_SOON_SECTIONS)}
    practice = next((by_slug[w] for w in weak if w in by_slug and w not in taught), None)
    if practice:
        items.append({"kind": "practice", "title": f"Practice: {practice.name}", "meta": "One of your weakest skills · 10 min",
                      "to": f"/app/practice?skill={practice.slug}"})
    missed = latest.results["total"] - latest.results["correct"]
    if missed:
        items.append({"kind": "review", "title": f"Review {missed} missed diagnostic question{'s' if missed != 1 else ''}", "meta": "With explanations · 5 min", "to": f"/app/results/{latest.id}#missed"})
    return items


def _unread(user):
    from accounts.notify import unread_count

    from .notify import refresh

    try:
        refresh(user)
    except Exception:  # the feed is a nicety; never let it break the summary
        import logging

        logging.getLogger(__name__).exception("Notification refresh failed")
    return unread_count(user)


def _dx_progress(attempt):
    """How far an unfinished diagnostic is, for the dashboard card."""
    if attempt.exam == Exam.ACT:
        # The ACT runs in timed sections; count the four scored ones (Science is optional).
        done = len([m for m in (attempt.served_modules or []) if m != "S"])
        return {"done": min(done, 4), "total": 4, "unit": "sections", "time_left": None}
    total = len(attempt.question_ids or [])
    if attempt.served_modules or attempt.current_module:
        from learning.sat_dx import _form_for, total_questions

        total = total_questions(_form_for(attempt))
    return {
        "done": len(attempt.answers or {}),
        "total": total,
        "unit": "questions",
        "time_left": attempt.time_left,
    }


def summary(user):
    profile = get_profile(user)
    st = streak_info(user, profile.daily_minutes)
    today = timezone.localdate()
    diagnostics = Attempt.objects.filter(user=user, kind=Attempt.Kind.DIAGNOSTIC, exam=profile.primary_exam)
    latest = diagnostics.filter(status=Attempt.Status.SUBMITTED).first()
    open_dx = diagnostics.filter(status=Attempt.Status.IN_PROGRESS).first()

    exam = latest.exam if latest else profile.primary_exam
    skill_ids = list(Skill.objects.filter(domain__section__exam=exam).values_list("id", flat=True))
    levels = list(SkillMastery.objects.filter(user=user, skill_id__in=skill_ids).values_list("level", flat=True))
    total = len(skill_ids) or 1
    mastered = sum(1 for l in levels if l == 3)
    learning = sum(1 for l in levels if 0 < l < 3)

    test_date = profile.effective_test_date
    days_left = (test_date - today).days if test_date and test_date >= today else None
    level = profile.xp // XP_PER_LEVEL + 1
    return {
        "onboarded": profile.onboarded,
        "exam": profile.exam,
        "exam_label": exam_label(exam),
        "lead_exam": profile.lead_exam,
        "test_date": test_date.isoformat() if test_date else None,
        "days_left": days_left,
        "target_score": profile.target_score,
        "goal_minutes": profile.daily_minutes,
        "today_minutes": st["today_seconds"] // 60,
        "streak": st["streak"],
        "best_streak": st["best"],
        "week": st["week"],
        "xp": profile.xp,
        "level": level,
        "level_floor": (level - 1) * XP_PER_LEVEL,
        "level_ceiling": level * XP_PER_LEVEL,
        "diagnostic": (
            {
                "status": "submitted",
                "id": latest.id,
                "exam": latest.exam,
                "low": latest.results["low"],
                "high": latest.results["high"],
                "score": attempt_display_score(latest.results),
            } if latest
            else {"status": "in_progress", "id": open_dx.id, "exam": open_dx.exam, **_dx_progress(open_dx)} if open_dx
            else {"status": "none"}
        ),
        "path": {"label": f"{exam_label(exam)} path", "mastered_pct": round(100 * mastered / total), "learning_pct": round(100 * learning / total), "skills": len(skill_ids)},
        "plan": plan_for(user, profile, latest),
        "unread": _unread(user),
    }


def results_payload(attempt):
    """Results plus every missed question with its explanation, and the history chart."""
    if attempt.exam == Exam.ACT and (attempt.results or {}).get("scorer_version"):
        from learning.act_dx import results_payload as act_results

        return act_results(attempt)
    r = attempt.results
    questions = {q.id: q for q in Question.objects.filter(id__in=attempt.question_ids).select_related("skill")}
    answers = {int(k): v for k, v in (attempt.answers or {}).items()}
    from .models import TrapCode
    from .practice import _number, is_correct

    traps = dict(TrapCode.objects.values_list("code", "description"))
    missed = []
    for n, qid in enumerate(attempt.question_ids, start=1):
        q = questions.get(qid)
        if not q:
            continue
        given = answers.get(qid)
        if q.is_spr:
            text = given if isinstance(given, str) else ""
            if text and is_correct(q, text=text):
                continue
            tag = next((t for k, t in (q.distractors or {}).items()
                        if text and (_number(k) is not None and _number(k) == _number(text) or k.strip() == text.strip())), None)
            missed.append({
                "n": n, "skill": q.skill.name, "passage": q.passage, "table": q.table, "prompt": q.prompt,
                "choices": [], "answer": None, "yours": None, "spr": True, "answer_text": q.spr_answers[0],
                "yours_text": text or None, "trap": traps.get(tag), "explanation": q.explanation,
            })
            continue
        choice = given if isinstance(given, int) else None
        if choice != q.answer:
            tag = (q.distractors or {}).get(str(choice)) if choice is not None else None
            missed.append({
                "n": n, "skill": q.skill.name, "passage": q.passage, "table": q.table, "prompt": q.prompt,
                "choices": q.choices, "answer": q.answer, "yours": choice, "trap": traps.get(tag),
                "explanation": q.explanation,
            })
    history = [
        {"id": a.id, "date": timezone.localtime(a.submitted_at).date().isoformat(), "mid": a.results["mid"], "label": "Diagnostic"}
        for a in Attempt.objects.filter(user=attempt.user, kind=attempt.kind, exam=attempt.exam, status=Attempt.Status.SUBMITTED).order_by("submitted_at")
    ]
    profile = get_profile(attempt.user)
    target = profile.target_score if profile.primary_exam == attempt.exam else None
    return {
        "id": attempt.id, "kind": attempt.kind, "exam": attempt.exam, "exam_label": exam_label(attempt.exam),
        "date": timezone.localtime(attempt.submitted_at).date().isoformat(), **r, "missed": missed, "history": history,
        "goal": target, "test_date": profile.effective_test_date.isoformat() if profile.effective_test_date else None,
        "plan": plan_for(attempt.user, profile, attempt),
    }


def runner_payload(attempt):
    """What the test screen needs. Never includes answers or explanations.
    An adaptive SAT sitting only shows the open module; earlier modules are locked."""
    from learning import sat_dx

    adaptive = attempt.status == Attempt.Status.IN_PROGRESS and sat_dx.is_sat_dx(attempt) and attempt.current_module
    ids = sat_dx.current_ids(attempt) if adaptive else attempt.question_ids
    questions = {q.id: q for q in Question.objects.filter(id__in=ids).select_related("skill__domain__section")}
    items = []
    for qid in ids:
        q = questions.get(qid)
        if q:
            items.append({
                "id": q.id, "section": course_info(q.skill.domain)["name"], "passage": q.passage, "table": q.table,
                "prompt": q.prompt, "choices": q.choices, "math": course_info(q.skill.domain)["math"],
                "spr": q.is_spr, **({"passage_ref": sat_dx.passage_ref(q.id)} if adaptive and q.passage else {}),
            })
    shown = {str(i) for i in ids}
    return {
        "module": sat_dx.module_payload(attempt) if adaptive else None,
        "id": attempt.id, "kind": attempt.kind, "exam": attempt.exam, "exam_label": exam_label(attempt.exam),
        "status": attempt.status, "questions": items,
        "answers": {k: v for k, v in (attempt.answers or {}).items() if k in shown},
        "marked": [m for m in attempt.marked if str(m) in shown],
        "current": attempt.current, "time_limit": attempt.time_limit,
        # An adaptive module's time left comes from the server's clock (sat_dx), so a reload resumes it exactly.
        "time_left": sat_dx.remaining_seconds(attempt) if adaptive else attempt.time_left,
        **({"tools": sat_dx.tools_payload(attempt), "graphs": sat_dx.graphs_payload(attempt),
            "extended_time": attempt.extended_time} if adaptive else {}),
    }


def act_composite_score(english, math, reading):
    """Average of English, Math and Reading; .5 rounds up."""
    avg = (int(english) + int(math) + int(reading)) / 3
    return int(avg + 0.5)


def attempt_display_score(results):
    """Student-facing composite: ACT diagnostic estimate, else stored midpoint."""
    if not results:
        return None
    comp = results.get("composite") if isinstance(results.get("composite"), dict) else None
    if comp and comp.get("estimate") is not None:
        return comp["estimate"]
    return results.get("mid")

