"""Knowledge API. Every view sets its permissions explicitly (the project default is changing)."""
from rest_framework import status
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import UserRateThrottle
from rest_framework.views import APIView

from config.permissions import IsStudent
from ops.core import IsAdmin as IsOpsAdmin

from . import content, feedback, goals, plan, recommender, services
from .models import SkillKnowledge


class EventsThrottle(UserRateThrottle):
    """Games post one request per round; a round takes at least several seconds. The rate lives here, not in
    DEFAULT_THROTTLE_RATES, because config/settings.py belongs to Lane 1."""

    scope = "knowledge_events"
    rate = "30/min"


class EventsView(APIView):
    """POST a game round's per-skill results:
    {"game": slug, "round_id": uuid, "results": [{"skill": "BOTH-ENG-U02-S05", "correct": true, "seconds": 4}]}"""

    authentication_classes = [SessionAuthentication]  # enforces CSRF on writes
    permission_classes = [IsAuthenticated, IsStudent]
    throttle_classes = [EventsThrottle]

    def post(self, request):
        data = request.data if isinstance(request.data, dict) else {}
        try:
            rnd, created = services.record_round(request.user, data.get("game"), data.get("round_id"), data.get("results"))
        except services.RoundError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"round": str(rnd.round_id), "events": rnd.events.count(), "created": created},
                        status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class StateView(APIView):
    """GET ?test=ACT|SAT: every skill on that test's course with p_known, n_obs and the 0-3 level."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, IsStudent]

    def get(self, request):
        test = (request.query_params.get("test") or "").upper()
        if test not in content.TESTS:
            return Response({"detail": "test must be ACT or SAT."}, status=status.HTTP_400_BAD_REQUEST)
        goals.check_daily_goal(request.user, days=(0, 1))
        return Response(services.test_view(request.user, test))


class BehaviorView(APIView):
    """GET ?test=ACT|SAT: behavior flags per section, with the evidence behind each, and `habits`: each flag
    as a sentence with the content that fixes it (recommender.habits), for the Progress page."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, IsStudent]

    def get(self, request):
        from .behavior import behavior_flags

        test = (request.query_params.get("test") or "").upper()
        if test not in content.TESTS:
            return Response({"detail": "test must be ACT or SAT."}, status=status.HTTP_400_BAD_REQUEST)
        flags = behavior_flags(request.user, test)
        return Response({**flags, "habits": recommender.habits(request.user, test, flags)})


class PredictedScoreView(APIView):
    """GET ?form=A01 (optional): the Aptora predicted ACT score, its range, and the top skills per section.
    `evidence` counts the knowledge updates behind it, `answers` the real answers (blanks excluded) and
    `skills_seen` the skills they touched; `ready` is False
    until there are SHOW_FROM_OBSERVATIONS."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, IsStudent]

    def get(self, request):
        from . import predictor

        test = (request.query_params.get("test") or "ACT").upper()
        if test != "ACT":
            return Response({"detail": "Predicted scores are ACT only for now (no SAT practice forms yet)."},
                            status=status.HTTP_404_NOT_FOUND)
        from django.db.models import Sum

        seen = SkillKnowledge.objects.filter(user=request.user, n_obs__gt=0)
        evidence = seen.aggregate(n=Sum("n_obs"))["n"] or 0  # knowledge updates: an answer counts once per skill
        answers = answers_behind(request.user)
        try:
            body = predictor.predict(request.user, request.query_params.get("form") or None)
            # The Progress page shows the score only once there is evidence behind it, never for a blank state.
            return Response({**body, "evidence": evidence, "answers": answers, "skills_seen": seen.count(),
                             "ready": evidence >= predictor.SHOW_FROM_OBSERVATIONS})
        except predictor.NoReferenceForm as e:
            return Response({"detail": str(e)}, status=status.HTTP_404_NOT_FOUND)


def answers_behind(user):
    """How many of the student's answers fed the knowledge model: Answer rows in the AppliedAnswer ledger that hold an
    answer (a pick, typed text or a structured response, the same test as services._answered). Blanks and graph-only
    saves are left out, and so are game results, which aren't answers."""
    from learning.models import Answer

    from .models import AppliedAnswer
    from .services import _answered

    applied = AppliedAnswer.objects.filter(answer__user=user).values("answer_id")
    return sum(1 for a in Answer.objects.filter(pk__in=applied).only("choice", "text", "response") if _answered(a))


class NextUpView(APIView):
    """GET: the home hub's one pick for the student's own test, with a one-sentence reason (recommender.py)."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, IsStudent]

    def get(self, request):
        goals.check_daily_goal(request.user, days=(0, 1))
        return Response(recommender.next_up(request.user))


class PlanView(APIView):
    """GET: today's plan filling the daily goal (plan.py). {"enabled": false, "items": []} while `plan_v1` is off."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, IsStudent]

    def get(self, request):
        return Response(plan.today(request.user))


class DxPrioritiesView(APIView):
    """GET: the student's own ACT-DX1 attempt's "Likely priorities", each with the pick that works on it
    (links.py), so the results page links into the plan. 404 for another student's attempt."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, IsStudent]

    def get(self, request, attempt_id):
        from learning.models import Attempt

        from . import links

        attempt = Attempt.objects.filter(pk=attempt_id, user=request.user, kind=Attempt.Kind.DIAGNOSTIC, exam="act",
                                         status=Attempt.Status.SUBMITTED).first()
        if attempt is None:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response({"attempt": attempt.pk, "priorities": links.dx_priorities(request.user, attempt)})


class ItemStatsView(APIView):
    """Ops console: GET the latest content-feedback report. ?flagged=1 keeps only flagged rows;
    ?download=items|lessons downloads it as CSV. Ops admins only (ops session)."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsOpsAdmin]

    def get(self, request):
        import csv
        import io

        from django.http import HttpResponse

        from .feedback import ITEM_COLUMNS, LESSON_COLUMNS
        from .models import ContentReport

        report = ContentReport.objects.first()
        if report is None:
            return Response({"report": None})
        items, lessons = report.items, report.lessons
        if request.query_params.get("flagged") in ("1", "true"):
            items = [r for r in items if r["flags"]]
            lessons = [r for r in lessons if r["flags"]]
        table = request.query_params.get("download")  # not ?format=: DRF reserves it for content negotiation
        if table in ("items", "lessons"):
            rows, columns = (lessons, LESSON_COLUMNS) if table == "lessons" else (items, ITEM_COLUMNS)
            buf = io.StringIO()
            w = csv.DictWriter(buf, fieldnames=columns)
            w.writeheader()
            for r in rows:
                w.writerow({k: feedback.csv_cell(r.get(k)) for k in columns})  # formula-safe, as in the files
            resp = HttpResponse(buf.getvalue(), content_type="text/csv")
            resp["Content-Disposition"] = f'attachment; filename="{"lesson" if table == "lessons" else "item"}-stats.csv"'
            return resp
        return Response({"report": {
            "created_at": report.created_at, "window_start": report.window_start, "window_end": report.window_end,
            "questions": len(report.items), "flagged_items": report.flagged_items,
            "lessons": len(report.lessons), "flagged_lessons": report.flagged_lessons,
        }, "items": items, "lessons": lessons})
