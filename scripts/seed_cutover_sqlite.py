#!/usr/bin/env python3
"""Fill a SQLite file with one row of each kind the cutover must preserve. Local only."""
import os
import sys
from pathlib import Path

os.environ.setdefault("DJANGO_DEBUG", "1")
os.environ.pop("DATABASE_URL", None)

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("SQLITE_PATH", str(ROOT / "backend" / "cutover-src.sqlite3"))
sys.path.insert(0, str(ROOT / "backend"))
os.chdir(ROOT / "backend")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django  # noqa: E402

django.setup()

from django.contrib.auth import get_user_model  # noqa: E402
from django.core.management import call_command  # noqa: E402
from django.utils import timezone  # noqa: E402

from accounts.models import Profile  # noqa: E402
from family.models import ParentLink  # noqa: E402
from learning.management.commands.load_content import load_content  # noqa: E402
from learning.models import Answer, Attempt, Exam, Question  # noqa: E402
from ops.models import AdminAccount  # noqa: E402
from waitlist.models import WaitlistSignup  # noqa: E402

User = get_user_model()


def main():
    call_command("migrate", run_syncdb=False, verbosity=0)
    load_content()

    student, _ = User.objects.get_or_create(
        username="jordan@aptoraprep.local",
        defaults={"email": "jordan@aptoraprep.local", "first_name": "Jordan"},
    )
    student.set_password("Student-Passw0rd!")
    student.save()
    Profile.objects.get_or_create(
        user=student, defaults={"role": Profile.Role.STUDENT, "grade": "11th", "email_verified": True}
    )

    parent, _ = User.objects.get_or_create(
        username="dana@aptoraprep.local",
        defaults={"email": "dana@aptoraprep.local", "first_name": "Dana"},
    )
    parent.set_password("Parent-Passw0rd!")
    parent.save()
    Profile.objects.get_or_create(
        user=parent, defaults={"role": Profile.Role.PARENT, "email_verified": True}
    )

    owner, _ = User.objects.get_or_create(
        username="admin@aptoraprep.local",
        defaults={"email": "admin@aptoraprep.local", "first_name": "Local", "is_staff": True, "is_superuser": True},
    )
    owner.set_password("LocalDev-Passw0rd!")
    owner.is_staff = True
    owner.is_superuser = True
    owner.save()
    admin, _ = AdminAccount.objects.get_or_create(user=owner)
    admin.role = AdminAccount.Role.OWNER
    admin.require_2fa = False
    admin.save()

    WaitlistSignup.objects.get_or_create(
        email="waitlist@example.com", defaults={"first_name": "Sam", "role": WaitlistSignup.Role.STUDENT}
    )

    ParentLink.objects.get_or_create(
        parent=parent,
        email=student.email,
        defaults={"student": student, "student_name": "Jordan", "status": ParentLink.Status.ACTIVE},
    )

    q = Question.all_objects.order_by("id").first()
    if q is None:
        raise SystemExit("load_content did not create questions")
    q.console_edited = True
    q.explanation = (q.explanation or "seed") + " [console_edited fixture]"
    q.save(update_fields=["console_edited", "explanation"])

    attempt, _ = Attempt.objects.get_or_create(
        user=student,
        kind=Attempt.Kind.DIAGNOSTIC,
        exam=Exam.SAT,
        defaults={
            "status": Attempt.Status.SUBMITTED,
            "question_ids": [q.id],
            "answers": {str(q.id): q.answer},
            "time_limit": 600,
            "time_left": 0,
            "results": {"low": 1200, "high": 1400, "mid": 1300, "correct": 1, "total": 1},
            "submitted_at": timezone.now(),
        },
    )
    Answer.objects.get_or_create(
        user=student,
        question=q,
        source=Answer.Source.DIAGNOSTIC,
        defaults={"choice": q.answer, "correct": True},
    )
    print(f"Seeded SQLite at {os.environ.get('SQLITE_PATH', ROOT / 'backend' / 'db.sqlite3')}")
    print(f"  users={User.objects.count()} waitlist={WaitlistSignup.objects.count()} "
          f"attempts={Attempt.objects.count()} console_edited={Question.all_objects.filter(console_edited=True).count()}")


if __name__ == "__main__":
    main()
