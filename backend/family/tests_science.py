"""Parent reports leave ACT Science out while it's "coming soon" (review of #135)."""
from learning.models import Answer, Section, StudyProfile
from learning.practice import bank

from . import data
from .models import ParentLink
from .tests import Base


class ScienceOutOfParentReportsTests(Base):
    def test_the_report_has_no_science_course_progress_or_accuracy(self):
        StudyProfile.objects.filter(user=self.student).update(exam="act")
        self.connect(share={"time": True, "progress": True, "tests": True, "goals": True, "attention": True})
        link = ParentLink.objects.get(parent=self.parent, student=self.student)
        q = bank([Section.objects.get(slug="act-science")]).select_related("skill__domain").first()
        self.assertIsNotNone(q)
        for _ in range(4):
            Answer.objects.create(user=self.student, question=q, choice=0, correct=False, source="practice")
        subjects = data.report(link, "weekly")["report"]["subjects"]
        names = [s["n"] for s in subjects]
        self.assertTrue([n for n in names if "course progress" in n], names)
        self.assertFalse([n for n in names if "Science" in n or q.skill.domain.name in n], names)
