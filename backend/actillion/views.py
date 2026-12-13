"""DRF endpoints under /api/actillion/ (SPEC §6)."""

from django.conf import settings
from django.core import signing
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.http import HttpResponseRedirect
from django.db import transaction
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle, SimpleRateThrottle
from rest_framework.views import APIView

from . import daily
from .models import Player, PlayerToken, School

COOKIE = "actillion_player"
INVITE_COOKIE = "actillion_via"
COOKIE_AGE = 60 * 60 * 24 * 730
LOGIN_SALT = "actillion-login"


def set_player_cookie(response, token: str) -> None:
    response.set_cookie(
        COOKIE, token, max_age=COOKIE_AGE, httponly=True, secure=not settings.DEBUG, samesite="Lax", path="/"
    )


class PlayerThrottle(SimpleRateThrottle):
    def get_cache_key(self, request, view):
        player = getattr(request, "actillion_player", None)
        return self.cache_format % {"scope": self.scope, "ident": player.pk if player else self.get_ident(request)}


class BurstThrottle(PlayerThrottle):
    scope = "actillion_burst"


class SustainedThrottle(PlayerThrottle):
    scope = "actillion_sustained"


class IPThrottle(SimpleRateThrottle):
    scope = "actillion_ip"

    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}


class GameView(APIView):
    """Finds or creates the anonymous player from the HttpOnly cookie."""

    authentication_classes = []
    permission_classes = [AllowAny]
    create_player = True

    def initial(self, request, *args, **kwargs):
        request.actillion_player = daily.player_for_token(request.COOKIES.get(COOKIE))
        request.actillion_new_token = None
        if request.actillion_player is None and self.create_player:
            request.actillion_player, request.actillion_new_token = daily.create_player()
        super().initial(request, *args, **kwargs)

    def finalize_response(self, request, response, *args, **kwargs):
        response = super().finalize_response(request, response, *args, **kwargs)
        token = getattr(request, "actillion_new_token", None)
        if token:
            set_player_cookie(response, token)
        response["Cache-Control"] = "no-store"
        return response

    def handle_exception(self, exc):
        if isinstance(exc, daily.GameError):
            return Response({"ok": False, "detail": str(exc)}, status=exc.status)
        return super().handle_exception(exc)

    @property
    def player(self) -> Player:
        return self.request.actillion_player

    def befriend_from_cookie(self, response):
        code = self.request.COOKIES.get(INVITE_COOKIE)
        if code:
            daily.befriend(self.player, code)
            response.delete_cookie(INVITE_COOKIE, path="/")
        return response


class TodayView(GameView):
    create_player = False

    def get(self, request):
        return Response(daily.today_payload(self.player))


class StartPlayView(GameView):
    def post(self, request):
        play = daily.start_play(self.player)
        response = Response({"playId": str(play.pk), "number": play.puzzle.number})
        return self.befriend_from_cookie(response)


class OpenRoundView(GameView):
    def post(self, request, play_id, n):
        play = daily.play_for(self.player, play_id)
        rnd, slot = daily.open_round(play, n)
        return Response(daily.round_payload(rnd, slot))


class AnswerView(GameView):
    create_player = False
    throttle_classes = [BurstThrottle, SustainedThrottle, IPThrottle]

    def post(self, request, play_id, n):
        if not self.player:
            raise daily.GameError("start a run first", 403)
        data = request.data if isinstance(request.data, dict) else {}
        play = daily.play_for(self.player, play_id)
        return Response(daily.submit_answer(play, n, data.get("raw", "")))


class TimeoutView(GameView):
    create_player = False

    def post(self, request, play_id, n):
        if not self.player:
            raise daily.GameError("start a run first", 403)
        play = daily.play_for(self.player, play_id)
        return Response(daily.time_out(play, n))


class ResultsView(GameView):
    create_player = False

    def get(self, request, play_id):
        if not self.player:
            raise daily.GameError("start a run first", 403)
        return Response(daily.results_payload(daily.play_for(self.player, play_id)))


class LeaderboardView(GameView):
    def get(self, request):
        return Response(daily.leaderboard(self.player, request.query_params.get("board", "school")))


class InviteView(GameView):
    def post(self, request):
        puzzle = daily.today_puzzle()
        play = self.player.plays.filter(puzzle=puzzle, finished_at__isnull=False).first()
        name = self.player.display_name or "Your friend"
        if play:
            band = daily.band_for(play.score)[2]
            teaser = f"{name} hit {play.score} on Actillion #{puzzle.number} and reached the {band}. Can you go higher?"
            if band == "Space":
                teaser = f"{name} hit {play.score} on Actillion #{puzzle.number} and reached space. Can you match it?"
        else:
            teaser = f"{name} wants to race you on Actillion #{puzzle.number}. Can you climb higher?"
        return Response(
            {
                "code": self.player.invite_code,
                "link": f"aptoraprep.com/actillion/f/{self.player.invite_code}",
                "teaser": teaser,
            }
        )


class SchoolSearchView(GameView):
    create_player = False

    def get(self, request):
        q = (request.query_params.get("q") or "").strip()
        if len(q) < 2:
            return Response({"schools": []})
        rows = School.objects.filter(name__icontains=q)[:8]
        return Response({"schools": [{"id": s.pk, "name": s.name, "city": s.city, "state": s.state} for s in rows]})


def _send_login_link(request, player: Player) -> None:
    from waitlist.notify import deliver

    token = signing.dumps(str(player.pk), salt=LOGIN_SALT)
    url = request.build_absolute_uri(f"/api/actillion/login/{token}")
    body = (
        f"Tap this link to sign in to Actillion and keep your {player.streak}-day streak on this device:\n\n"
        f"{url}\n\nThe link works for 7 days. If you didn’t ask for it, ignore this email."
    )
    try:
        deliver("Your Actillion sign-in link", body, [player.email])
    except Exception:
        import logging

        logging.getLogger(__name__).exception("Actillion login email failed")


class SignupView(GameView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "actillion_auth"

    def post(self, request):
        data = request.data if isinstance(request.data, dict) else {}
        name = " ".join(str(data.get("name", "")).split())[:40]
        email = str(data.get("email", "")).strip().lower()[:254]
        school_name = " ".join(str(data.get("school", "")).split())[:120]
        errors = {}
        if not name:
            errors["name"] = "Add your first name."
        try:
            validate_email(email)
        except ValidationError:
            errors["email"] = "That email doesn’t look right."
        if errors:
            return Response({"ok": False, "errors": errors}, status=400)
        existing = Player.objects.filter(email=email).exclude(pk=self.player.pk).first()
        if existing:
            # That email already has a streak. Don't reveal it here: email a sign-in link.
            _send_login_link(request, existing)
            return Response({"ok": True, "emailed": True})
        with transaction.atomic():
            school = None
            if data.get("schoolId"):
                school = School.objects.filter(pk=data.get("schoolId")).first()
            if not school and school_name:
                school = School.objects.filter(name__iexact=school_name).first() or School.objects.create(
                    name=school_name
                )
            self.player.display_name, self.player.email = name, email
            if school:
                self.player.school = school
            self.player.save(update_fields=["display_name", "email", "school"])
        response = Response({"ok": True, "emailed": False, "school": school.name if school else None})
        return self.befriend_from_cookie(response)


class LoginRequestView(GameView):
    create_player = False
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "actillion_auth"

    def post(self, request):
        data = request.data if isinstance(request.data, dict) else {}
        email = str(data.get("email", "")).strip().lower()
        player = Player.objects.filter(email=email).first() if email else None
        if player:
            _send_login_link(request, player)
        return Response({"ok": True})  # same answer either way


def login_link(request, token):
    try:
        player_id = signing.loads(token, salt=LOGIN_SALT, max_age=60 * 60 * 24 * 7)
    except signing.BadSignature:
        return HttpResponseRedirect("/actillion/?login=expired")
    player = Player.objects.filter(pk=player_id).first()
    if not player:
        return HttpResponseRedirect("/actillion/?login=expired")
    import secrets

    new = secrets.token_urlsafe(32)
    PlayerToken.objects.create(player=player, token_hash=daily.hash_token(new))
    response = HttpResponseRedirect("/actillion/?login=ok")
    set_player_cookie(response, new)
    return response


def invite_landing(request, code):
    """aptoraprep.com/actillion/f/{code}: remember who invited this visitor, then show the game."""
    response = HttpResponseRedirect("/actillion/")
    if code.isalnum() and len(code) <= 16:
        response.set_cookie(
            INVITE_COOKIE, code, max_age=60 * 60 * 24 * 7, httponly=True, secure=not settings.DEBUG, samesite="Lax"
        )
    return response
