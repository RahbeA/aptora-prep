"""Hooks other apps call when something a connected parent may care about happens."""
from accounts import prefs
from accounts.models import Notification
from accounts.notify import notify

from .emails import send_test_done
from .models import ParentLink


def test_completed(attempt):
    from learning.services import exam_label

    student = attempt.user
    r = attempt.results or {}
    for link in ParentLink.objects.filter(student=student, status=ParentLink.Status.ACTIVE,
                                          parent__is_active=True).select_related("parent"):
        if not link.shares("tests"):
            continue
        name = student.first_name or "Your student"
        notify(link.parent, f"test:{attempt.id}:{link.id}", Notification.Category.ACCOUNT, f"{name} finished a practice test",
               f"{exam_label(attempt.exam)} diagnostic · practice range {r.get('low')}–{r.get('high')}.",
               f"/parent/students?s={link.id}", "clipboard-check")
        if prefs.get(link.parent, "n_test_done"):
            send_test_done(link.parent, student, exam_label(attempt.exam), r.get("low"), r.get("high"))
