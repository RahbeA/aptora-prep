"""Everything Aptora stores about one account, for the "Download my data" button."""
from django.utils import timezone

from . import prefs as prefs_mod
from .models import Notification


def _iso(v):
    return v.isoformat() if v else None


def _signup_source(user):
    from .attribution import FIELDS
    from .models import SignupSource

    src = SignupSource.objects.filter(user=user).first()
    return src and {**{f: getattr(src, f) for f in FIELDS}, "created_at": _iso(src.created_at)}


def export_data(user):
    from family.models import ParentLink
    from learning import models as m

    profile = getattr(user, "profile", None)
    out = {
        "exported_at": timezone.now().isoformat(),
        "account": {
            "first_name": user.first_name, "last_name": user.last_name, "email": user.email,
            "role": profile.role if profile else None, "grade": profile.grade if profile else "",
            "joined": _iso(user.date_joined), "settings": prefs_mod.effective(profile),
            "google_account": user.google_identity.email if hasattr(user, "google_identity") else None,
            "birth_month": profile.birth_month if profile else None, "birth_year": profile.birth_year if profile else None,
            "terms_accepted_at": _iso(profile.terms_accepted_at) if profile else None,
            "terms_version": profile.terms_version if profile else "",
            "founding_100": bool(profile and profile.founding_100),
            "parent_code": profile.parent_code if profile else None,
        },
        "signup_source": _signup_source(user),
        "notifications": [
            {"title": n.title, "body": n.body, "created_at": _iso(n.created_at), "read_at": _iso(n.read_at)}
            for n in Notification.objects.filter(user=user)
        ],
        "parent_connections": [
            {"parent": l.parent.email, "student": l.student.email if l.student else l.email, "status": l.status,
             "sharing": l.share, "created_at": _iso(l.created_at), "responded_at": _iso(l.responded_at)}
            for l in ParentLink.objects.filter(parent=user) | ParentLink.objects.filter(student=user)
        ],
    }
    if profile and profile.role == "parent":
        return out

    sp = m.StudyProfile.objects.filter(user=user).first()
    out["study_profile"] = sp and {
        "exam": sp.exam, "lead_exam": sp.lead_exam, "test_date": _iso(sp.test_date), "target_score": sp.target_score,
        "study_days": sp.study_days, "daily_minutes": sp.daily_minutes, "xp": sp.xp,
    }
    out["study_time"] = [{"date": _iso(d), "seconds": s} for d, s in m.DailyActivity.objects.filter(user=user).order_by("date").values_list("date", "seconds")]
    out["tests"] = [
        {"kind": a.kind, "exam": a.exam, "status": a.status, "answers": a.answers, "results": a.results,
         "started_at": _iso(a.started_at), "submitted_at": _iso(a.submitted_at)}
        for a in m.Attempt.objects.filter(user=user)
    ]
    out["answers"] = [
        {"question": a.question.slug, "choice": a.choice, "text": a.text, "correct": a.correct, "source": a.source, "at": _iso(a.created_at)}
        for a in m.Answer.objects.filter(user=user).select_related("question").order_by("created_at")
    ]
    out["skill_levels"] = [
        {"skill": r.skill.slug, "level": r.level, "mastered_at": _iso(r.mastered_at)}
        for r in m.SkillMastery.objects.filter(user=user).select_related("skill")
    ]
    out["lessons"] = [
        {"lesson": p.lesson.slug, "step": p.step, "completed_at": _iso(p.completed_at), "bookmarked": p.bookmarked,
         "notes": p.notes, "seconds": p.seconds}
        for p in m.LessonProgress.objects.filter(user=user).select_related("lesson")
    ]
    out["practice_sessions"] = [
        {"mode": p.mode, "title": p.title, "answers": p.answers, "flagged": p.flagged, "seconds": p.seconds,
         "started_at": _iso(p.started_at), "finished_at": _iso(p.finished_at)}
        for p in m.PracticeSession.objects.filter(user=user)
    ]
    out["mistakes"] = [
        {"question": r.question.slug, "times_missed": r.times_missed, "saved": r.saved, "cleared_at": _iso(r.cleared_at)}
        for r in m.ReviewItem.objects.filter(user=user).select_related("question")
    ]
    out["tutor_chats"] = [
        {"title": c.title, "created_at": _iso(c.created_at),
         "messages": [{"role": x.role, "text": x.text, "at": _iso(x.created_at)} for x in c.messages.order_by("created_at")]}
        for c in m.TutorConversation.objects.filter(user=user)
    ]
    out["personal_goals"] = [{"text": g.text, "done": g.done} for g in m.PersonalGoal.objects.filter(user=user)]
    out["achievements"] = [{"key": a.key, "earned_at": _iso(a.earned_at)} for a in m.Achievement.objects.filter(user=user)]
    out["flashcards"] = [
        {"card": c.card, "interval_days": c.interval, "due_on": _iso(c.due_on), "reps": c.reps, "lapses": c.lapses}
        for c in m.CardState.objects.filter(user=user)
    ]
    out["game_rounds"] = [
        {"game": g.game, "score": g.score, "correct": g.correct, "answered": g.answered, "at": _iso(g.created_at)}
        for g in m.GameRound.objects.filter(user=user)
    ]
    return out
