"""Numbers for the Analytics page, computed from the live tables."""
from collections import Counter, defaultdict
from datetime import date, datetime, time, timedelta

from config.parsing import ascii_int
from django.contrib.auth import get_user_model
from django.db.models import Count, Q, Sum
from django.utils import timezone

from accounts.models import Profile
from family.models import DigestLog, ParentLink
from learning.content.games import GAMES
from learning.models import Answer, Attempt, CardState, DailyActivity, GameRound, LessonProgress, SkillMastery, StudyProfile

User = get_user_model()
LEVELS = ["Not started", "Familiar", "Proficient", "Mastered"]


def aware(d):
    return timezone.make_aware(datetime.combine(d, time.min))


def students(exam="", grade=""):
    qs = Profile.objects.filter(role="student", user__is_active=True)
    if grade:
        qs = qs.filter(grade=grade)
    ids = set(qs.values_list("user_id", flat=True))
    if exam in ("sat", "act"):
        ids &= set(StudyProfile.objects.filter(exam__in=[exam, "both"]).values_list("user_id", flat=True))
    return ids


MAX_DAYS = 3660  # at most ten years, for ?days= and for an explicit from/to alike
FIRST_DAY, LAST_DAY = date(2000, 1, 1), date(2100, 12, 31)  # leaves room for the previous window and end + 1 day


class BadRange(ValueError):
    """A from/to date outside FIRST_DAY..LAST_DAY: the view answers 400."""


def window(params):
    """(start, end). Unreadable dates fall back to the last 30 days; readable ones out of range raise BadRange."""
    today = timezone.localdate()
    try:
        end = date.fromisoformat(params.get("to")) if params.get("to") else today
        days = ascii_int(params.get("days"), signed=True)  # 0 and negatives clamp to 1; anything unreadable is 30
        days = 30 if days is None else min(max(days, 1), MAX_DAYS)
        start = date.fromisoformat(params.get("from")) if params.get("from") else end - timedelta(days=days - 1)
    except (ValueError, OverflowError):
        if any(_readable(params.get(k)) for k in ("from", "to")):
            raise BadRange(f"Dates must be between {FIRST_DAY} and {LAST_DAY}.") from None
        end, start = today, today - timedelta(days=29)
    if not (FIRST_DAY <= start <= LAST_DAY and FIRST_DAY <= end <= LAST_DAY):
        raise BadRange(f"Dates must be between {FIRST_DAY} and {LAST_DAY}.")
    start = max(min(start, end), end - timedelta(days=MAX_DAYS - 1))
    return start, end


def _readable(value):
    try:
        return bool(value) and bool(date.fromisoformat(value))
    except (TypeError, ValueError):
        return False


def kpis(ids, start, end):
    lo, hi = aware(start), aware(end + timedelta(days=1))
    days = (end - start).days + 1
    act = DailyActivity.objects.filter(user_id__in=ids, seconds__gte=60)
    in_range = act.filter(date__gte=start, date__lte=end)
    per_day = Counter(in_range.values_list("date", flat=True))
    return {
        "signups_students": User.objects.filter(id__in=ids, date_joined__gte=lo, date_joined__lt=hi).count(),
        "signups_parents": Profile.objects.filter(role="parent", user__date_joined__gte=lo, user__date_joined__lt=hi).count(),
        "dau": round(sum(per_day.values()) / days, 1),
        "wau": act.filter(date__gt=end - timedelta(days=7), date__lte=end).values("user_id").distinct().count(),
        "mau": act.filter(date__gt=end - timedelta(days=30), date__lte=end).values("user_id").distinct().count(),
        "minutes": (DailyActivity.objects.filter(user_id__in=ids, date__gte=start, date__lte=end).aggregate(s=Sum("seconds"))["s"] or 0) // 60,
        "questions": Answer.objects.filter(user_id__in=ids, created_at__gte=lo, created_at__lt=hi).count(),
        "lessons": LessonProgress.objects.filter(user_id__in=ids, completed_at__gte=lo, completed_at__lt=hi).count(),
        "diagnostics": Attempt.objects.filter(user_id__in=ids, status="submitted", submitted_at__gte=lo, submitted_at__lt=hi).count(),
    }


def payload(params):
    start, end = window(params)
    ids = students(params.get("exam", ""), params.get("grade", ""))
    days = (end - start).days + 1
    prev_end = start - timedelta(days=1)
    prev_start = prev_end - timedelta(days=days - 1)
    lo, hi = aware(start), aware(end + timedelta(days=1))
    cur, prev = kpis(ids, start, end), kpis(ids, prev_start, prev_end)

    # Daily series
    joins = Counter(timezone.localtime(d).date() for d in User.objects.filter(id__in=ids, date_joined__gte=lo, date_joined__lt=hi).values_list("date_joined", flat=True))
    active = Counter(DailyActivity.objects.filter(user_id__in=ids, seconds__gte=60, date__gte=start, date__lte=end).values_list("date", flat=True))
    series = [{"date": (start + timedelta(days=i)).isoformat(), "signups": joins.get(start + timedelta(days=i), 0),
               "active": active.get(start + timedelta(days=i), 0)} for i in range(days)]

    # Activation funnel for students who joined in the window
    cohort = list(User.objects.filter(id__in=ids, date_joined__gte=lo, date_joined__lt=hi).values_list("id", "date_joined"))
    cid = [c[0] for c in cohort]
    verified = set(Profile.objects.filter(user_id__in=cid, email_verified=True).values_list("user_id", flat=True))
    onboarded = set(StudyProfile.objects.filter(user_id__in=cid, onboarded=True).values_list("user_id", flat=True))
    diag = set(Attempt.objects.filter(user_id__in=cid, status="submitted").values_list("user_id", flat=True))
    lesson = set(LessonProgress.objects.filter(user_id__in=cid, completed_at__isnull=False).values_list("user_id", flat=True))
    acts = defaultdict(set)
    for uid, d in DailyActivity.objects.filter(user_id__in=cid, seconds__gte=60).values_list("user_id", "date"):
        acts[uid].add(d)
    week2 = {uid for uid, joined in cohort
             if any(timezone.localtime(joined).date() + timedelta(days=7) <= d < timezone.localtime(joined).date() + timedelta(days=14) for d in acts[uid])}
    eligible = sum(1 for _, j in cohort if timezone.localtime(j).date() + timedelta(days=14) <= timezone.localdate())
    funnel = [
        {"step": "Signed up", "n": len(cid)}, {"step": "Email verified", "n": len(verified)}, {"step": "Onboarded", "n": len(onboarded)},
        {"step": "Took diagnostic", "n": len(diag)}, {"step": "Finished a lesson", "n": len(lesson)},
        {"step": "Active in week 2", "n": len(week2), "note": f"{eligible} of {len(cid)} joined 14+ days ago" if eligible < len(cid) else ""},
    ]

    # Weekly retention cohorts (last 8 join weeks up to the window end)
    monday = end - timedelta(days=end.weekday())
    all_act = defaultdict(set)
    for uid, d in DailyActivity.objects.filter(user_id__in=ids, seconds__gte=60, date__gte=monday - timedelta(weeks=8)).values_list("user_id", "date"):
        all_act[uid].add(d)
    cohorts = []
    for w in range(7, -1, -1):
        ws = monday - timedelta(weeks=w)
        members = list(User.objects.filter(id__in=ids, date_joined__gte=aware(ws), date_joined__lt=aware(ws + timedelta(days=7))).values_list("id", flat=True))
        weeks = []
        for k in range(0, w + 1):
            a, b = ws + timedelta(weeks=k), ws + timedelta(weeks=k + 1)
            n = sum(1 for m in members if any(a <= d < b for d in all_act[m]))
            weeks.append(round(100 * n / len(members)) if members else None)
        cohorts.append({"week": ws.isoformat(), "size": len(members), "weeks": weeks})

    # When questions get answered (local weekday x hour)
    heat = [[0] * 24 for _ in range(7)]
    for at in Answer.objects.filter(user_id__in=ids, created_at__gte=lo, created_at__lt=hi).values_list("created_at", flat=True)[:100000]:
        t = timezone.localtime(at)
        heat[t.weekday()][t.hour] += 1

    # Accuracy by skill and the most-missed questions
    skills = []
    for r in (Answer.objects.filter(user_id__in=ids, created_at__gte=lo, created_at__lt=hi)
              .values("question__skill_id", "question__skill__name", "question__skill__slug", "question__skill__domain__section__exam")
              .annotate(n=Count("id"), right=Count("id", filter=Q(correct=True)))):
        skills.append({"id": r["question__skill_id"], "name": r["question__skill__name"], "slug": r["question__skill__slug"],
                       "exam": r["question__skill__domain__section__exam"], "n": r["n"], "pct": round(100 * r["right"] / r["n"])})
    skills.sort(key=lambda s: s["pct"])
    missed = []
    for r in (Answer.objects.filter(user_id__in=ids, created_at__gte=lo, created_at__lt=hi)
              .values("question_id", "question__slug", "question__prompt", "question__skill__name")
              .annotate(n=Count("id"), wrong=Count("id", filter=Q(correct=False))).filter(n__gte=5)):
        rate = round(100 * r["wrong"] / r["n"])
        if rate >= 60:
            missed.append({"id": r["question_id"], "slug": r["question__slug"], "prompt": " ".join(r["question__prompt"].split())[:120],
                           "skill": r["question__skill__name"], "n": r["n"], "miss": rate})
    missed.sort(key=lambda m: -m["miss"])

    levels = Counter(SkillMastery.objects.filter(user_id__in=ids).values_list("level", flat=True))
    names = {g[0]: g[1] for g in GAMES}
    games = [{"slug": r["game"], "name": names.get(r["game"], r["game"]), "n": r["n"]}
             for r in GameRound.objects.filter(user_id__in=ids, created_at__gte=lo, created_at__lt=hi).values("game").annotate(n=Count("id")).order_by("-n")]
    now = timezone.now()
    links = Counter()
    for l in ParentLink.objects.filter(created_at__gte=lo, created_at__lt=hi):
        links["expired" if l.status == "pending" and now >= l.expires_at else l.status] += 1
    digests = Counter()
    for kind in DigestLog.objects.filter(sent_at__gte=lo, sent_at__lt=hi).values_list("kind", flat=True):
        digests[kind.split(":")[0]] += 1

    return {
        "range": {"from": start.isoformat(), "to": end.isoformat(), "days": days, "prev_from": prev_start.isoformat(), "prev_to": prev_end.isoformat()},
        "students": len(ids), "kpis": cur, "prev": prev, "series": series, "funnel": funnel, "cohorts": cohorts, "heat": heat,
        "skills": skills, "missed": missed[:8],
        "mastery": [{"level": LEVELS[i], "n": levels.get(i, 0)} for i in range(4)],
        "games": games, "cards": CardState.objects.filter(user_id__in=ids, reviewed_at__gte=lo, reviewed_at__lt=hi).count(),
        "links": [{"status": k, "n": links.get(k, 0)} for k in ("pending", "active", "declined", "expired", "cancelled", "ended")],
        "digests": [{"kind": k, "n": v} for k, v in sorted(digests.items())],
    }
