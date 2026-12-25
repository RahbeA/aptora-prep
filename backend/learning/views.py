import json
from datetime import date

from django.conf import settings
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import serializers, status
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from config.parsing import AsciiIntegerField, ascii_int

INT_MAX = 2**31 - 1  # a Postgres integer column: anything larger can only be an error
from config.permissions import IsStudent

from . import courses, services, test_tools
from .content.test_dates import PRESETS, is_national, preset_info, upcoming
from .models import Answer, Attempt, Chapter, Domain, Exam, Lesson, Section, Skill, StudyProfile


class StudentView(APIView):
    authentication_classes = [SessionAuthentication]  # enforces CSRF on writes for signed-in users
    permission_classes = [IsAuthenticated, IsStudent]


class SummaryView(StudentView):
    def get(self, request):
        return Response(services.summary(request.user))


class ProfileSerializer(serializers.ModelSerializer):
    finish = serializers.BooleanField(write_only=True, required=False, default=False)
    target_score = AsciiIntegerField(min_value=0, max_value=32767, required=False, allow_null=True)
    current_score = AsciiIntegerField(min_value=0, max_value=32767, required=False, allow_null=True)
    preset = serializers.SerializerMethodField()  # the chosen preset's label and month, from content/test_dates.py

    class Meta:
        model = StudyProfile
        fields = ["exam", "lead_exam", "test_date", "test_preset", "preset", "target_score", "current_score", "school",
                  "study_days", "daily_minutes", "onboarded", "finish"]
        read_only_fields = ["onboarded"]

    def get_preset(self, obj):
        return preset_info(obj.test_preset)

    def validate_school(self, value):
        return " ".join(value.split())

    def validate_test_date(self, value):
        if value and value < timezone.localdate() and value != getattr(self.instance, "test_date", None):  # an unchanged date can pass
            raise serializers.ValidationError("Choose a test date that hasn't passed.")
        return value

    def validate_study_days(self, value):
        if len(value) != 7 or set(value) - {"0", "1"} or "1" not in value:
            raise serializers.ValidationError("Pick at least one study day.")
        return value

    def validate_daily_minutes(self, value):
        if value not in (15, 30, 45, 60):
            raise serializers.ValidationError("Choose 15, 30, 45 or 60 minutes.")
        return value

    def to_representation(self, obj):
        data = super().to_representation(obj)
        day = obj.effective_test_date  # a preset's announced day, even if it was set after the student chose it
        data["test_date"] = day.isoformat() if day else None
        return data

    def _current(self, data, field, default=None):
        return data[field] if field in data else getattr(self.instance, field, default)

    def validate(self, data):
        exam = self._current(data, "exam", StudyProfile.Goal.ACT)
        lead = self._current(data, "lead_exam", "")
        # The same test decides the score range and which presets apply: ACT, or Both / Not sure leaning ACT.
        act = exam == "act" or (exam in ("both", "unsure") and lead == "act")
        lo, hi = (1, 36) if act else (400, 1600)
        # Rechecked when only the exam changes too, so a saved ACT 30 target can't sit under the SAT.
        score = self._current(data, "target_score")
        if score is not None and not lo <= score <= hi:
            raise serializers.ValidationError({"target_score": f"Choose a target between {lo} and {hi}."})
        # current_score is checked even when only the exam changed, so a saved ACT 24 can't sit under the SAT.
        current = self._current(data, "current_score")
        if current is not None:
            if not lo <= current <= hi:
                raise serializers.ValidationError({"current_score": f"Enter a score between {lo} and {hi}."})
            if not act and current % 10:
                raise serializers.ValidationError({"current_score": "SAT scores go up in steps of 10."})
        return self._apply_preset(data, exam, act)

    @staticmethod
    def _national_tests(exam, act):
        """Which national calendars a date may come from: ACT-leaning students the ACT, SAT students the SAT, otherwise either."""
        return ("act",) if act else ("sat",) if exam == "sat" else ("sat", "act")

    def _apply_preset(self, data, exam, act):
        """Keep test_preset and test_date consistent. A preset with no announced day stores no test_date."""
        preset = data.get("test_preset")
        if preset is None:  # an older client sending only test_date, or a change that doesn't touch the date
            saved = getattr(self.instance, "test_preset", "")
            if ("test_date" in data and data["test_date"] and saved not in PRESETS
                    and data["test_date"] == getattr(self.instance, "test_date", None)):
                # The form echoes back an unchanged date: treat it as untouched, so an older off-calendar date (or one
                # that has left the national list) never blocks other changes. An exam change still rechecks it below.
                del data["test_date"]
            if "test_date" in data and saved in PRESETS and data["test_date"] in (None, PRESETS[saved]["date"]):
                # Sending back the date a preset already set (or none, before its day is announced) keeps the preset.
                preset = data["test_preset"] = saved
            elif "test_date" in data:
                preset = data["test_preset"] = StudyProfile.TestPreset.NATIONAL if data["test_date"] else StudyProfile.TestPreset.NOT_BOOKED
            else:
                # Revalidate the saved preset when the exam changes: the Kentucky ACT preset needs an ACT student.
                saved = getattr(self.instance, "test_preset", "")
                if saved in PRESETS and PRESETS[saved]["exam"] == "act" and not act:
                    raise serializers.ValidationError({"test_preset": "That date is for the ACT. Choose the ACT, or a SAT date."})
                # A saved national date must still be a date for the new exam.
                day = getattr(self.instance, "test_date", None)
                if saved == StudyProfile.TestPreset.NATIONAL and day and ({"exam", "lead_exam"} & data.keys()):
                    if not any(is_national(t, day) for t in self._national_tests(exam, act)):
                        raise serializers.ValidationError({"test_date": "That date isn't a national date for this test. Choose one of the listed dates."})
                return data
        if preset in PRESETS:
            if (PRESETS[preset]["exam"] == "act") != act:
                raise serializers.ValidationError({"test_preset": "That date is for the ACT. Choose the ACT, or a SAT date."})
            info = preset_info(preset)
            data["test_date"] = date.fromisoformat(info["date"]) if info["date"] else None
        elif preset == StudyProfile.TestPreset.NATIONAL:
            day = data.get("test_date", getattr(self.instance, "test_date", None))
            if not day:
                raise serializers.ValidationError({"test_date": "Choose a test date."})
            if not any(is_national(t, day) for t in self._national_tests(exam, act)):
                raise serializers.ValidationError({"test_date": "Choose one of the listed national test dates."})
        else:  # not booked, or cleared
            data["test_date"] = None
        return data

    def update(self, instance, data):
        finish = data.pop("finish", False)
        instance = super().update(instance, data)
        if finish and not instance.onboarded:
            instance.onboarded = True
            instance.save(update_fields=["onboarded"])
        return instance


class ProfileView(StudentView):
    def get(self, request):
        today = timezone.localdate()
        return Response({
            "profile": ProfileSerializer(services.get_profile(request.user)).data,
            "test_dates": {e: [d.isoformat() for d in upcoming(e, today)] for e in ("sat", "act")},
            "presets": [preset_info(k) for k in PRESETS],
            "diagnostic": {e: services.diagnostic_overview(e) for e in (Exam.SAT, Exam.ACT)},
        })

    def post(self, request):
        ser = ProfileSerializer(services.get_profile(request.user), data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response({"profile": ser.data})


class StartDiagnosticView(StudentView):
    def post(self, request):
        attempt = services.start_diagnostic(request.user, request.data.get("exam"))
        return Response({"id": attempt.id}, status=status.HTTP_201_CREATED)


def own_attempt(request, pk):
    """A diagnostic sitting of this user. Practice-test sittings (act_runner) have their own endpoints."""
    return get_object_or_404(Attempt, pk=pk, user=request.user, kind=Attempt.Kind.DIAGNOSTIC)


class AttemptView(StudentView):
    def get(self, request, pk):
        from learning import sat_dx

        # An adaptive SAT module whose time ran out is submitted here (with what was saved), so a reload after
        # the deadline lands on the next module's intro, or on the results.
        return Response(services.runner_payload(sat_dx.maybe_autosubmit(own_attempt(request, pk))))


class AnswerValueField(serializers.Field):
    """A choice index, or typed text (up to 6 characters) for a typed-answer question."""

    def to_internal_value(self, data):
        if isinstance(data, bool):
            raise serializers.ValidationError("Not a valid answer.")
        if isinstance(data, int):
            if data < 0:
                raise serializers.ValidationError("Not a valid answer.")
            return data
        if isinstance(data, str) and len(data.strip()) <= 6:
            return data.strip()
        raise serializers.ValidationError("Not a valid answer.")

    def to_representation(self, value):
        return value


class SaveSerializer(serializers.Serializer):
    answers = serializers.DictField(child=AnswerValueField(), required=False)
    begin = serializers.BooleanField(required=False, default=False)
    marked = serializers.ListField(child=AsciiIntegerField(max_value=INT_MAX), required=False)
    current = AsciiIntegerField(min_value=0, required=False, max_value=INT_MAX)
    time_left = AsciiIntegerField(min_value=0, required=False, max_value=INT_MAX)
    elapsed = AsciiIntegerField(min_value=0, required=False, default=0)


class SaveAttemptView(StudentView):
    """Autosave. Answers are only accepted for this attempt's questions.

    An adaptive SAT sitting's clock is the server's (sat_dx): the client's time_left is ignored, a save after
    the open module's deadline is refused (409, code "time_up") and that module is submitted with the answers
    saved before it. Other sittings keep the older rule: the client's clock only runs down.

    Runs under the sitting's row lock (the same one submit and grade() take) and writes only its own fields,
    so a save racing the final submit can never reopen a graded sitting or land answers in a closed module."""

    def post(self, request, pk):
        from learning import sat_dx

        own_attempt(request, pk)  # 404 for someone else's sitting or a practice test
        ser = SaveSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        data = ser.validated_data
        with transaction.atomic():
            attempt = Attempt.objects.select_for_update().get(pk=pk)
            if attempt.status != Attempt.Status.IN_PROGRESS:
                return Response({"detail": "This test has already been submitted."}, status=status.HTTP_409_CONFLICT)
            late = sat_dx.expired(attempt) if sat_dx.is_sat_dx(attempt) else False
            if late:
                sat_dx.submit_module(attempt, expected=attempt.current_module)
            else:
                time_left = self._save(attempt, data)
        services.record_study(request.user, data["elapsed"])
        if late:  # outside the block, so the timed-out submit above commits
            raise sat_dx.TimeUp()
        return Response({"ok": True, "time_left": time_left})

    @staticmethod
    def _save(attempt, data):
        from learning import sat_dx

        adaptive = sat_dx.is_sat_dx(attempt)
        # An adaptive sitting only takes answers for the open module; earlier modules are locked.
        open_ids = sat_dx.current_ids(attempt) if adaptive else attempt.question_ids
        ids = set(open_ids)
        # Answering starts the clock too, so a client that never sends begin can't sit an untimed module.
        if adaptive and (data["begin"] or any(ascii_int(k) in ids for k in data.get("answers") or {})):
            sat_dx.begin(attempt)
        if "answers" in data:
            spr = set(QuestionModel.objects.filter(id__in=ids, spr_answers__isnull=False).exclude(spr_answers=[])
                      .values_list("id", flat=True))
            kept = {k: v for k, v in (attempt.answers or {}).items() if ascii_int(k) not in ids}
            for k, v in data["answers"].items():
                qid = ascii_int(k)  # ASCII digits only: "²" or "٣" is not a question id
                if qid not in ids:
                    continue
                if qid in spr and isinstance(v, str) and v:
                    kept[str(qid)] = v
                elif qid not in spr and isinstance(v, int) and v < 6:
                    kept[str(qid)] = v
            attempt.answers = kept
        if "marked" in data:
            others = [q for q in attempt.marked if q not in ids]
            attempt.marked = others + [q for q in data["marked"] if q in ids]
        if "current" in data:
            # len(question_ids) means "on the review page", so a reload resumes there.
            attempt.current = min(data["current"], len(open_ids))
        if adaptive:
            attempt.time_left = sat_dx.remaining_seconds(attempt)
        elif "time_left" in data:
            attempt.time_left = min(attempt.time_left, data["time_left"])
        # Only this view's fields: never status, results or the module bookkeeping that submit owns.
        attempt.save(update_fields=["answers", "marked", "current", "time_left"])
        return attempt.time_left


class SubmitAttemptView(StudentView):
    def post(self, request, pk):
        attempt = own_attempt(request, pk)
        from learning import sat_dx

        if attempt.status == Attempt.Status.IN_PROGRESS and sat_dx.is_sat_dx(attempt):
            # Submitting an adaptive SAT module opens the next one; the last one grades the sitting.
            # "module" names the module being submitted, so a repeated submit can't close the next one.
            module = request.data.get("module")
            done = sat_dx.submit_module(attempt, expected=module if isinstance(module, str) and module else None)
            return Response({"id": attempt.id, "done": done})
        if attempt.status == Attempt.Status.IN_PROGRESS:
            services.grade(attempt)  # locks and re-checks the status itself
        return Response({"id": attempt.id, "done": True})


class AttemptToolsView(StudentView):
    """PUT an eliminator or highlighter update for the open SAT-DX1 module (see learning.test_tools.apply)."""

    def put(self, request, pk):
        from learning import sat_dx

        return Response({"tools": sat_dx.save_tools(own_attempt(request, pk), request.data)})


class ResultsView(StudentView):
    def get(self, request, pk):
        attempt = own_attempt(request, pk)
        if attempt.status != Attempt.Status.SUBMITTED:
            return Response({"detail": "This test hasn't been submitted yet."}, status=status.HTTP_409_CONFLICT)
        return Response(services.results_payload(attempt))


# ---------- Courses, lessons and skills ----------


class CoursesView(StudentView):
    def get(self, request):
        return Response(courses.courses_index(request.user, services.get_profile(request.user)))


class CourseView(StudentView):
    def get(self, request, slug):
        return Response(courses.course_payload(request.user, get_object_or_404(Section, slug=slug)))


class UnitView(StudentView):
    def get(self, request, slug):
        unit = get_object_or_404(courses.units_with_pages().select_related("section"), slug=slug)
        return Response(courses.unit_payload(request.user, unit, request.query_params.get("course")))


class UnitCheatsheetView(StudentView):
    def get(self, request, slug):
        return Response(courses.unit_cheatsheet(request.user, get_object_or_404(courses.units_with_pages().select_related("section"), slug=slug)))


class ChapterView(StudentView):
    def get(self, request, slug):
        chapter = get_object_or_404(Chapter.objects.select_related("domain__section"), slug=slug)
        return Response(courses.chapter_payload(request.user, chapter, request.query_params.get("course")))


def get_lesson(slug):
    return get_object_or_404(Lesson.objects.select_related("chapter__domain__section"), slug=slug)


class LessonView(StudentView):
    def get(self, request, slug):
        return Response(courses.lesson_payload(request.user, get_lesson(slug)))


class LessonProgressSerializer(serializers.Serializer):
    step = AsciiIntegerField(min_value=0, required=False, max_value=INT_MAX)
    elapsed = AsciiIntegerField(min_value=0, required=False, default=0)
    bookmarked = serializers.BooleanField(required=False)
    notes = serializers.CharField(required=False, allow_blank=True, max_length=courses.MAX_NOTES, trim_whitespace=False)
    watched = AsciiIntegerField(min_value=0, required=False, max_value=INT_MAX)  # a video step's index


class LessonProgressView(StudentView):
    def post(self, request, slug):
        ser = LessonProgressSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        p = courses.save_progress(request.user, get_lesson(slug), **ser.validated_data)
        return Response({"ok": True, "step": p.step, "bookmarked": p.bookmarked})


class LessonCheckSerializer(serializers.Serializer):
    step = AsciiIntegerField(min_value=0, max_value=INT_MAX)
    choice = AsciiIntegerField(min_value=0, required=False, max_value=INT_MAX)
    response = serializers.JSONField(required=False)  # structured response for any question kind
    confidence = AsciiIntegerField(min_value=1, max_value=3, required=False)
    item = AsciiIntegerField(min_value=0, required=False, max_value=INT_MAX)  # a practice question inside a video or trap step

    def validate(self, data):
        if "choice" not in data and not isinstance(data.get("response"), dict):
            raise serializers.ValidationError("Send a choice or a response.")
        return data


class LessonCheckView(StudentView):
    def post(self, request, slug):
        ser = LessonCheckSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        d = ser.validated_data
        result = courses.check_answer(request.user, get_lesson(slug), d["step"], d.get("choice"), d.get("response"), d.get("confidence"), d.get("item"))
        if result is None:
            return Response({"detail": "That isn't a knowledge check in this lesson."}, status=status.HTTP_400_BAD_REQUEST)
        return Response(result)


class LessonCompleteView(StudentView):
    def post(self, request, slug):
        result = courses.complete_lesson(request.user, get_lesson(slug))
        if result is None:
            return Response({"detail": "Pass every knowledge check in this lesson to finish it."}, status=status.HTTP_409_CONFLICT)
        return Response(result)


class SkillMapView(StudentView):
    def get(self, request):
        slug = request.query_params.get("course")
        section = Section.objects.filter(slug=slug).first() if slug else None
        if not section:
            section = Section.objects.filter(exam=services.get_profile(request.user).primary_exam).order_by("order").first()
        if not section:
            return Response({"detail": "No courses yet."}, status=status.HTTP_404_NOT_FOUND)
        index = courses.courses_index(request.user, services.get_profile(request.user))
        return Response({**courses.skill_map(request.user, section), "courses": index["courses"]})


class SkillView(StudentView):
    def get(self, request, slug):
        skill = get_object_or_404(courses.skills_with_pages().select_related("domain__section", "chapter"), slug=slug)
        return Response(courses.skill_payload(request.user, skill))


# ---------- Practice, review and tutor ----------

from rest_framework.throttling import ScopedRateThrottle  # noqa: E402

from . import practice, tutor  # noqa: E402
from .models import PracticeSession, Question as QuestionModel, TutorConversation, TutorMessage  # noqa: E402


class PracticeHomeView(StudentView):
    def get(self, request):
        return Response(practice.home_payload(request.user, services.get_profile(request.user)))


class QuestionSearchView(StudentView):
    def get(self, request):
        q = request.query_params.get("q", "")[:80]
        return Response({"results": practice.search(request.user, services.get_profile(request.user), q)})


class SaveQuestionView(StudentView):
    def post(self, request, pk):
        q = get_object_or_404(QuestionModel.objects.filter(practice.visible_to(request.user)), pk=pk)
        practice.toggle_saved(request.user, q, bool(request.data.get("saved", True)))
        return Response({"ok": True})


class StartSessionSerializer(serializers.Serializer):
    mode = serializers.ChoiceField(choices=PracticeSession.Mode.values, default="pick")
    skill = serializers.SlugField(required=False)
    question = AsciiIntegerField(required=False, max_value=INT_MAX)
    subject = serializers.CharField(required=False, max_length=40)
    focus = serializers.ChoiceField(choices=["weak", "mistakes", "new", "any"], required=False)
    length = AsciiIntegerField(required=False, max_value=INT_MAX)
    level = serializers.ChoiceField(choices=["mixed", "easy", "medium", "hard"], required=False)
    lesson = serializers.SlugField(required=False)  # mastery: the lesson and step whose settings to use
    step = AsciiIntegerField(min_value=0, required=False, max_value=INT_MAX)


class StartSessionView(StudentView):
    def post(self, request):
        ser = StartSessionSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        session, error = practice.start_session(request.user, services.get_profile(request.user), ser.validated_data)
        if error:
            return Response({"detail": error}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"id": session.id}, status=status.HTTP_201_CREATED)


def own_session(request, pk):
    return get_object_or_404(PracticeSession, pk=pk, user=request.user)


class SessionView(StudentView):
    def get(self, request, pk):
        return Response(practice.session_payload(own_session(request, pk)))


class SessionAnswerSerializer(serializers.Serializer):
    question = AsciiIntegerField(max_value=INT_MAX)
    choice = AsciiIntegerField(min_value=0, required=False, allow_null=True, max_value=INT_MAX)
    text = serializers.CharField(required=False, allow_blank=True, max_length=40)
    response = serializers.JSONField(required=False)  # structured response for any question kind
    confidence = AsciiIntegerField(min_value=1, max_value=3, required=False)
    elapsed = AsciiIntegerField(min_value=0, required=False, default=0)
    current = AsciiIntegerField(min_value=0, required=False, max_value=INT_MAX)


class SessionAnswerView(StudentView):
    def post(self, request, pk):
        ser = SessionAnswerSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        d = ser.validated_data
        result = practice.answer(request.user, own_session(request, pk), d["question"], d.get("choice"), d.get("text", ""), d["elapsed"],
                                 d.get("current"), response=d.get("response"), confidence=d.get("confidence"))
        if result is None:
            return Response({"detail": "That answer doesn't fit this question."}, status=status.HTTP_400_BAD_REQUEST)
        return Response(result)


class SessionFlagView(StudentView):
    def post(self, request, pk):
        s = own_session(request, pk)
        qid = request.data.get("question")
        if qid not in s.question_ids:
            return Response({"detail": "That question isn't in this session."}, status=status.HTTP_400_BAD_REQUEST)
        on = bool(request.data.get("flagged", True))
        s.flagged = sorted(set(s.flagged) | {qid}) if on else [f for f in s.flagged if f != qid]
        s.save(update_fields=["flagged"])
        practice.toggle_saved(request.user, QuestionModel.objects.get(id=qid), on)
        return Response({"flagged": s.flagged})


class SessionFinishView(StudentView):
    def post(self, request, pk):
        elapsed = ascii_int(request.data.get("elapsed")) or 0
        return Response(practice.finish(request.user, own_session(request, pk), elapsed))


class ReviewView(StudentView):
    def get(self, request):
        return Response(practice.review_payload(request.user))


class TutorThrottle(ScopedRateThrottle):
    scope = "tutor"


class TutorView(StudentView):
    """Every tutor endpoint 404s while Ask Ace is off (settings.FEATURE_TUTOR), before auth or any lookup."""

    def initial(self, request, *args, **kwargs):
        if not settings.FEATURE_TUTOR:
            raise Http404
        super().initial(request, *args, **kwargs)


class TutorLobbyView(TutorView):
    def get(self, request):
        services.get_profile(request.user)
        return Response(tutor.lobby(request.user))


class TutorStartView(TutorView):
    def post(self, request):
        kind = request.data.get("kind", "free")
        if kind not in ("mistake", "concept", "plan", "free"):
            return Response({"detail": "Unknown kind of chat."}, status=status.HTTP_400_BAD_REQUEST)
        services.get_profile(request.user)
        qid = request.data.get("question")
        convo = tutor.start(request.user, kind, qid if isinstance(qid, int) else None, str(request.data.get("text", ""))[:200])
        if not convo:
            return Response({"detail": "There's no missed question to explain yet."}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"id": convo.id}, status=status.HTTP_201_CREATED)


def own_convo(request, pk):
    return get_object_or_404(TutorConversation.objects.select_related("question__skill__domain__section"), pk=pk, user=request.user)


class TutorConversationView(TutorView):
    def get(self, request, pk):
        return Response(tutor.convo_payload(own_convo(request, pk)))


UNAVAILABLE = {"detail": "Ace's chat isn't connected yet. Hints from saved explanations and similar problems still work.",
               "code": "tutor_unavailable"}


class TutorMessageView(TutorView):
    throttle_classes = [TutorThrottle]

    def post(self, request, pk):
        convo = own_convo(request, pk)
        text = str(request.data.get("text", "")).strip()[:2000]
        kind = request.data.get("kind")
        if not text:
            return Response({"detail": "Type a message first."}, status=status.HTTP_400_BAD_REQUEST)
        if not tutor.configured():
            return Response(UNAVAILABLE, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        TutorMessage.objects.create(conversation=convo, role="user", text=text)
        try:
            answer = tutor.reply(convo)
        except tutor.NotConfigured:
            convo.messages.filter(role="user").order_by("-id").first().delete()
            return Response(UNAVAILABLE, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        TutorMessage.objects.create(conversation=convo, role="assistant", text=answer)
        if kind == "hint":
            convo.hints += 1
        convo.save()
        return Response(tutor.convo_payload(convo))


class TutorActionView(TutorView):
    """Things Ace can do without AI: show the stored answer, or serve a similar problem."""

    def post(self, request, pk, action):
        convo = own_convo(request, pk)
        msg = tutor.show_answer(convo) if action == "answer" else tutor.similar_problem(convo) if action == "similar" else None
        if not msg:
            return Response({"detail": "Nothing more to show for this one."}, status=status.HTTP_400_BAD_REQUEST)
        convo.save()
        return Response(tutor.convo_payload(convo))


class TutorCheckView(TutorView):
    """Grade a 'try one' problem shown in a chat."""

    def post(self, request, pk):
        convo = own_convo(request, pk)
        qid = request.data.get("question")
        if not convo.messages.filter(problem_id=qid).exists():
            return Response({"detail": "That problem isn't in this chat."}, status=status.HTTP_400_BAD_REQUEST)
        q = QuestionModel.objects.select_related("skill__domain__section").get(id=qid)
        choice = request.data.get("choice")
        if not q.is_spr and not (isinstance(choice, int) and 0 <= choice < len(q.choices)):
            return Response({"detail": "Pick an answer."}, status=status.HTTP_400_BAD_REQUEST)
        text = str(request.data.get("text", ""))[:40]
        first = not Answer.objects.filter(user=request.user, question=q, source="practice", created_at__gte=convo.created_at).exists()
        if first:
            correct, _ = practice.record(request.user, q, choice, text, "practice")
            if correct:
                p = services.get_profile(request.user)
                p.xp += practice.XP_PER_CORRECT
                p.save(update_fields=["xp"])
                convo.xp += practice.XP_PER_CORRECT
                convo.save(update_fields=["xp"])
        else:
            correct = practice.is_correct(q, choice, text)
        return Response({"correct": correct, "xp": convo.xp, "reveal": practice.reveal(q, choice, text)})


# ---------- Assessments, progress, goals, achievements, flashcards, games ----------

from . import progress  # noqa: E402
from .models import PersonalGoal  # noqa: E402


class AssessmentsView(StudentView):
    def get(self, request):
        return Response(progress.assessments(request.user, services.get_profile(request.user)))


class ProgressView(StudentView):
    def get(self, request):
        profile = services.get_profile(request.user)
        exam = request.query_params.get("exam")
        exam = exam if exam in ("sat", "act") else profile.primary_exam
        return Response(progress.progress_payload(request.user, profile, exam))


class GoalsView(StudentView):
    def get(self, request):
        return Response(progress.goals_payload(request.user, services.get_profile(request.user)))


class PersonalGoalsView(StudentView):
    def post(self, request):
        text = str(request.data.get("text", "")).strip()[:140]
        if not text:
            return Response({"text": "Write a goal first."}, status=status.HTTP_400_BAD_REQUEST)
        if PersonalGoal.objects.filter(user=request.user).count() >= 20:
            return Response({"text": "You can keep up to 20 goals. Remove one first."}, status=status.HTTP_400_BAD_REQUEST)
        g = PersonalGoal.objects.create(user=request.user, text=text)
        return Response({"id": g.id, "text": g.text, "done": g.done}, status=status.HTTP_201_CREATED)


class PersonalGoalView(StudentView):
    def post(self, request, pk):
        g = get_object_or_404(PersonalGoal, pk=pk, user=request.user)
        if request.data.get("delete"):
            g.delete()
            return Response({"deleted": True})
        g.done = bool(request.data.get("done"))
        g.save(update_fields=["done"])
        return Response({"id": g.id, "text": g.text, "done": g.done})


class AchievementsView(StudentView):
    def get(self, request):
        return Response(progress.achievements_payload(request.user, services.get_profile(request.user)))


class FlashcardsView(StudentView):
    def get(self, request):
        return Response(progress.flashcards_payload(request.user, request.query_params.get("deck") or None))


class RateCardView(StudentView):
    def post(self, request):
        elapsed = request.data.get("elapsed", 0)
        r = progress.rate_card(request.user, str(request.data.get("card", "")), request.data.get("rating"), elapsed if isinstance(elapsed, int) else 0)
        if r is None:
            return Response({"detail": "Unknown card or rating."}, status=status.HTTP_400_BAD_REQUEST)
        return Response(r)


class GamesView(StudentView):
    def get(self, request):
        return Response(progress.games_payload(request.user))


class GameItemsView(StudentView):
    def get(self, request, slug):
        return Response({"items": progress.game_items(slug)})


class GameRoundView(StudentView):
    def post(self, request, slug):
        try:
            r = progress.record_round(request.user, slug, request.data)
        except (TypeError, ValueError):
            return Response({"detail": "Bad round data."}, status=status.HTTP_400_BAD_REQUEST)
        if r is None:
            return Response({"detail": "Unknown game."}, status=status.HTTP_404_NOT_FOUND)
        return Response(r)


class ObbyView(StudentView):
    def get(self, request):
        from . import obby

        return Response(obby.status(request.user, services.get_profile(request.user)))


class ObbyStartView(StudentView):
    def post(self, request):
        from . import obby

        r, err = obby.start(request.user, services.get_profile(request.user))
        if err:
            return Response({"detail": err}, status=status.HTTP_403_FORBIDDEN)
        return Response(r)


class ObbyFinishView(StudentView):
    def post(self, request):
        from . import obby

        try:
            r = obby.finish(request.user, services.get_profile(request.user), request.data.get("coins", 0))
        except (TypeError, ValueError):
            return Response({"detail": "Bad run data."}, status=status.HTTP_400_BAD_REQUEST)
        if r is None:
            return Response({"detail": "No open run today."}, status=status.HTTP_409_CONFLICT)
        return Response(r)


class SearchView(StudentView):
    def get(self, request):
        from .search import site_search

        return Response(site_search(request.user, services.get_profile(request.user), request.query_params.get("q", "")))


# ---------- ACT-DX1 diagnostic ----------

from rest_framework.throttling import ScopedRateThrottle as _Scoped  # noqa: E402

from . import act_dx  # noqa: E402


class ActDxView(StudentView):
    throttle_classes = [_Scoped]
    throttle_scope = "learning"


def _own_act(request, pk):
    return get_object_or_404(Attempt, pk=pk, user=request.user, kind=Attempt.Kind.DIAGNOSTIC, exam=Exam.ACT)


class ActDxStartView(ActDxView):
    def post(self, request):
        attempt, existed = act_dx.start(request.user)
        if attempt.status == Attempt.Status.SUBMITTED:
            return Response(act_dx.results_payload(attempt))
        return Response({"id": attempt.id, "status": attempt.status, "resumed": existed}, status=status.HTTP_201_CREATED)


class ActDxStateView(ActDxView):
    def get(self, request, pk):
        attempt = act_dx.maybe_autosubmit(_own_act(request, pk))
        if attempt.status == Attempt.Status.SUBMITTED:
            return Response({"id": attempt.id, "exam": "act", "status": "submitted", "phase": "done"})
        return Response(act_dx.state_payload(attempt))


class ActDxBeginView(ActDxView):
    """Start the open module's clock once the student leaves its intro screen."""

    def post(self, request, pk):
        attempt = act_dx.maybe_autosubmit(_own_act(request, pk))
        if attempt.status == Attempt.Status.SUBMITTED:
            return Response({"id": attempt.id, "exam": "act", "status": "submitted", "phase": "done"})
        attempt = act_dx.begin_module(attempt)
        return Response(act_dx.state_payload(attempt))


class ActDxAnswerSerializer(serializers.Serializer):
    question = AsciiIntegerField(max_value=INT_MAX)
    choice = AsciiIntegerField(allow_null=True, required=False, default=None, max_value=INT_MAX)
    guessed = serializers.BooleanField(required=False, default=False)
    flagged = serializers.BooleanField(required=False, default=False)
    time_ms = AsciiIntegerField(allow_null=True, required=False, min_value=0, max_value=24 * 3600 * 1000, default=None)


class ActDxAnswerView(ActDxView):
    def put(self, request, pk):
        attempt = _own_act(request, pk)
        ser = ActDxAnswerSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        d = ser.validated_data
        act_dx.save_answer(attempt, d["question"], d.get("choice"), d["guessed"], d["flagged"], d.get("time_ms"))
        return Response({"ok": True})


class ActDxToolsView(ActDxView):
    """PUT an eliminator or highlighter update for the open module (see learning.test_tools.apply)."""

    def put(self, request, pk):
        return Response({"tools": act_dx.save_tools(_own_act(request, pk), request.data)})


class ActDxSubmitModuleView(ActDxView):
    def post(self, request, pk):
        attempt = act_dx.maybe_autosubmit(_own_act(request, pk))
        if attempt.status == Attempt.Status.SUBMITTED:
            return Response({"id": attempt.id, "status": "submitted", "phase": "done"})
        include = request.data.get("include_science")
        if include is not None:
            include = bool(include)
        module = request.data.get("module")
        attempt = act_dx.submit_module(attempt, include_science=include, expected=module if isinstance(module, str) and module else None)
        if attempt.status == Attempt.Status.SUBMITTED:
            return Response({"id": attempt.id, "status": "submitted", "phase": "done"})
        return Response(act_dx.state_payload(attempt))


class ActDxResultsView(ActDxView):
    def get(self, request, pk):
        attempt = _own_act(request, pk)
        if attempt.status != Attempt.Status.SUBMITTED:
            return Response({"detail": "This test hasn't been submitted yet."}, status=status.HTTP_409_CONFLICT)
        return Response(act_dx.results_payload(attempt))


class ActDxResetDemoView(ActDxView):
    throttle_classes = []

    def post(self, request):
        from django.conf import settings

        if not settings.DEBUG:
            return Response(status=status.HTTP_404_NOT_FOUND)
        Attempt.objects.filter(user=request.user, kind=Attempt.Kind.DIAGNOSTIC).delete()
        return Response({"ok": True})


class ActDxDebugView(ActDxView):
    """Answers and expire helpers. 404 when DEBUG is off."""

    throttle_classes = []

    def get(self, request, pk):
        from django.conf import settings

        if not settings.DEBUG:
            return Response(status=status.HTTP_404_NOT_FOUND)
        attempt = _own_act(request, pk)
        if not attempt.current_module:
            return Response({"module": "", "questions": []})
        module = act_dx._module(act_dx.active_dx(), attempt.current_module)
        rows = [
            {"id": q.id, "num": q.num, "origin": q.origin, "answer": q.answer, "n_choices": len(q.choices)}
            for q in act_dx._questions(module)
        ]
        return Response({"module": module.code, "questions": rows})

    def post(self, request, pk):
        from django.conf import settings

        if not settings.DEBUG:
            return Response(status=status.HTTP_404_NOT_FOUND)
        attempt = act_dx.expire_open_module(_own_act(request, pk))
        return Response({"ok": True, "module": attempt.current_module})


# ---------- ACT practice tests (forms A01-A20): full-length and section sittings ----------

from . import act_runner  # noqa: E402


class ActTestView(APIView):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, IsStudent]
    throttle_classes = [_Scoped]
    throttle_scope = "learning"


def _own_test(request, pk):
    return get_object_or_404(Attempt.objects.select_related("practice_form"), pk=pk, user=request.user,
                             kind__in=act_runner.KINDS, exam=Exam.ACT)


class ActTestCatalogView(ActTestView):
    def get(self, request):
        from billing.gating import full_test_access

        return Response({"forms": act_runner.catalog(request.user), "access": full_test_access(request.user)})


class ActTestStartSerializer(serializers.Serializer):
    form = serializers.CharField(max_length=8)
    section = serializers.CharField(max_length=20, required=False, allow_blank=True)


class ActTestStartView(ActTestView):
    def post(self, request):
        ser = ActTestStartSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        attempt, resumed = act_runner.start(request.user, ser.validated_data["form"], ser.validated_data.get("section") or None)
        return Response({"id": attempt.id, "resumed": resumed}, status=status.HTTP_200_OK if resumed else status.HTTP_201_CREATED)


class ActTestStateView(ActTestView):
    def get(self, request, pk):
        return Response(act_runner.state_payload(_own_test(request, pk)))


class ActTestBeginView(ActTestView):
    """Start the open section's clock when the student leaves its intro screen."""

    def post(self, request, pk):
        return Response(act_runner.state_payload(act_runner.begin(_own_test(request, pk))))


class ActTestAnswerSerializer(serializers.Serializer):
    question = AsciiIntegerField(max_value=INT_MAX)
    choice = AsciiIntegerField(min_value=0, allow_null=True, required=False, max_value=INT_MAX)
    guessed = serializers.BooleanField(required=False, default=False)
    flagged = serializers.BooleanField(required=False, default=False)
    time_ms = AsciiIntegerField(min_value=0, max_value=24 * 3600 * 1000, required=False, allow_null=True)
    current = AsciiIntegerField(min_value=0, max_value=200, required=False)


class ActTestAnswerView(ActTestView):
    def put(self, request, pk):
        ser = ActTestAnswerSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        d = ser.validated_data
        act_runner.save_answer(_own_test(request, pk), d["question"], d.get("choice"), d["guessed"], d["flagged"], d.get("time_ms"), d.get("current"))
        return Response({"ok": True})


class ActTestPositionView(ActTestView):
    def put(self, request, pk):
        current = request.data.get("current")
        if not isinstance(current, int) or current < 0:
            return Response({"detail": "current must be a question index."}, status=status.HTTP_400_BAD_REQUEST)
        act_runner.save_position(_own_test(request, pk), current)
        return Response({"ok": True})


class ActTestGraphView(ActTestView):
    """PUT {"question": id, "graph": <Desmos state> | null}: the Math calculator's graph for that question."""

    # The site-wide DATA_UPLOAD_MAX_MEMORY_SIZE (16 KB) would refuse a busy graph before save_graph sees it, so
    # this view reads its own body with a larger cap. save_graph still holds the state to GRAPH_MAX_CHARS.
    # Room for a full-size state (GRAPH_MAX_CHARS characters) sent as UTF-8, up to 3 bytes each, plus the envelope.
    MAX_BODY = 3 * act_runner.GRAPH_MAX_CHARS + 4096

    def put(self, request, pk):
        try:
            declared = int(request.META.get("CONTENT_LENGTH") or 0)
        except ValueError:
            declared = 0
        if declared > self.MAX_BODY:
            return Response({"detail": "That graph is too big to save."}, status=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE)
        raw = request._request.read(self.MAX_BODY + 1)  # the raw stream: request.body would apply the 16 KB cap
        if len(raw) > self.MAX_BODY:
            return Response({"detail": "That graph is too big to save."}, status=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE)
        try:
            data = json.loads(raw or b"{}")
        except ValueError:
            return Response({"detail": "Send JSON."}, status=status.HTTP_400_BAD_REQUEST)
        q = data.get("question") if isinstance(data, dict) else None
        if not isinstance(q, int) or isinstance(q, bool):
            return Response({"detail": "question must be a question id."}, status=status.HTTP_400_BAD_REQUEST)
        self.save_graph(request, pk, q, data)
        return Response({"ok": True})

    def save_graph(self, request, pk, question, data):
        act_runner.save_graph(_own_test(request, pk), question, data.get("graph"), test_tools.order(data))


class ActTestToolsView(ActTestView):
    """PUT an eliminator or highlighter update for the open section (see learning.test_tools.apply)."""

    def put(self, request, pk):
        return Response({"tools": act_runner.save_tools(_own_test(request, pk), request.data)})


class ActTestSubmitSectionView(ActTestView):
    """Submit the section named in the body ("section": slug or key). If that section is no longer the open one
    (a double click, a second tab, or a timer that fired after the server already submitted it), nothing
    changes and the current state comes back."""

    def post(self, request, pk):
        section = request.data.get("section")
        if not isinstance(section, str) or not section:
            return Response({"detail": "Say which section to submit."}, status=status.HTTP_400_BAD_REQUEST)
        attempt = act_runner.submit_section(_own_test(request, pk), section)
        return Response(act_runner.state_payload(attempt))


class ActTestResultsView(ActTestView):
    def get(self, request, pk):
        attempt = act_runner.maybe_autosubmit(_own_test(request, pk))
        if attempt.status != Attempt.Status.SUBMITTED:
            return Response({"detail": "This test hasn't been submitted yet."}, status=status.HTTP_409_CONFLICT)
        return Response(act_runner.results_payload(attempt))


# ---------- SAT practice tests (forms S01-S20): adaptive full-length and section sittings ----------

from . import sat_runner  # noqa: E402


def _own_sat_test(request, pk):
    return get_object_or_404(Attempt.objects.select_related("practice_form"), pk=pk, user=request.user,
                             kind__in=sat_runner.KINDS, exam=Exam.SAT)


class SatTestCatalogView(ActTestView):
    def get(self, request):
        from billing.gating import full_test_access

        return Response({"forms": sat_runner.catalog(request.user), "access": full_test_access(request.user)})


class SatTestStartView(ActTestView):
    def post(self, request):
        ser = ActTestStartSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        attempt, resumed = sat_runner.start(request.user, ser.validated_data["form"], ser.validated_data.get("section") or None)
        return Response({"id": attempt.id, "resumed": resumed}, status=status.HTTP_200_OK if resumed else status.HTTP_201_CREATED)


class SatTestStateView(ActTestView):
    def get(self, request, pk):
        return Response(sat_runner.state_payload(_own_sat_test(request, pk)))


class SatTestBeginView(ActTestView):
    """Start the open module's clock when the student leaves its intro screen."""

    def post(self, request, pk):
        return Response(sat_runner.state_payload(sat_runner.begin(_own_sat_test(request, pk))))


class SatTestAnswerSerializer(ActTestAnswerSerializer):
    # A student-produced response: the typed answer (sat_runner checks its characters and length).
    text = serializers.CharField(max_length=20, required=False, allow_blank=True, trim_whitespace=True, default="")


class SatTestAnswerView(ActTestView):
    def put(self, request, pk):
        ser = SatTestAnswerSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        d = ser.validated_data
        sat_runner.save_answer(_own_sat_test(request, pk), d["question"], d.get("choice"), d.get("text") or "", d["guessed"],
                               d["flagged"], d.get("time_ms"), d.get("current"))
        return Response({"ok": True})


class SatTestPositionView(ActTestView):
    def put(self, request, pk):
        current = request.data.get("current")
        if not isinstance(current, int) or isinstance(current, bool) or current < 0:
            return Response({"detail": "current must be a question index."}, status=status.HTTP_400_BAD_REQUEST)
        sat_runner.save_position(_own_sat_test(request, pk), current)
        return Response({"ok": True})


class SatTestGraphView(ActTestGraphView):
    """PUT {"question": id, "graph": <Desmos state> | null}: a Math question's calculator graph (same body cap as the ACT's)."""

    def save_graph(self, request, pk, question, data):
        sat_runner.save_graph(_own_sat_test(request, pk), question, data.get("graph"), test_tools.order(data))


class AttemptGraphView(ActTestGraphView):
    """PUT {"question": id, "graph": <Desmos state> | null}: a SAT-DX1 Math question's calculator graph."""

    def save_graph(self, request, pk, question, data):
        from learning import sat_dx

        sat_dx.save_graph(own_attempt(request, pk), question, data.get("graph"), test_tools.order(data))


class SatTestToolsView(ActTestView):
    """PUT an eliminator or highlighter update for the open module (see learning.test_tools.apply)."""

    def put(self, request, pk):
        return Response({"tools": sat_runner.save_tools(_own_sat_test(request, pk), request.data)})


class SatTestSubmitModuleView(ActTestView):
    """Submit the module named in the body ("module": RW1, M2H, ...). If it is no longer the open one (a double
    click, a second tab, or a timer that fired after the server already submitted it), nothing changes."""

    def post(self, request, pk):
        module = request.data.get("module")
        if not isinstance(module, str) or not module:
            return Response({"detail": "Say which module to submit."}, status=status.HTTP_400_BAD_REQUEST)
        return Response(sat_runner.state_payload(sat_runner.submit_module(_own_sat_test(request, pk), module)))


class SatTestResultsView(ActTestView):
    def get(self, request, pk):
        attempt = sat_runner.maybe_autosubmit(_own_sat_test(request, pk))
        if attempt.status != Attempt.Status.SUBMITTED:
            return Response({"detail": "This test hasn't been submitted yet."}, status=status.HTTP_409_CONFLICT)
        return Response(sat_runner.results_payload(attempt))


class SatTestExpireView(ActTestView):
    """DEBUG only: run the open module's clock out, so e2e runs can check the timeout path without waiting."""

    def post(self, request, pk):
        from django.conf import settings

        if not settings.DEBUG:
            return Response(status=status.HTTP_404_NOT_FOUND)
        attempt = sat_runner.expire_open_module(_own_sat_test(request, pk))
        return Response({"ok": True, "module": attempt.current_module})


# ---------- Desmos calculator frame (T3) ----------
# The app's site-wide CSP has no 'unsafe-eval', which Desmos's calculator.js needs. The calculator runs in
# this same-origin frame page instead; only its response adds 'unsafe-eval', and only same-origin pages may
# frame it. The page and its script are static and hold no data: the API key arrives from the parent page
# by postMessage (frontend `DesmosCalculator`). Signed-in users only, like every app page that embeds it.

from pathlib import Path  # noqa: E402

from django.http import HttpResponse  # noqa: E402
from django.utils.decorators import method_decorator  # noqa: E402
from django.views.decorators.clickjacking import xframe_options_sameorigin  # noqa: E402

from config.security import csp_allow  # noqa: E402

_EMBED = Path(__file__).resolve().parent / "embed"


def _embed_file(name, content_type):
    response = HttpResponse((_EMBED / name).read_bytes(), content_type=content_type)
    response["Cache-Control"] = "no-cache"  # small, and must change with each deploy
    return response


class _EmbedView(APIView):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]


@method_decorator(xframe_options_sameorigin, name="dispatch")
class DesmosFrameView(_EmbedView):
    def get(self, request):
        response = _embed_file("desmos.html", "text/html; charset=utf-8")
        response["Referrer-Policy"] = "same-origin"
        return response


class DesmosScriptView(_EmbedView):
    def get(self, request):
        return _embed_file("desmos.js", "text/javascript; charset=utf-8")


desmos_frame = csp_allow(script_src=["'unsafe-eval'"], frame_ancestors=["'self'"])(DesmosFrameView.as_view())
desmos_script = DesmosScriptView.as_view()
