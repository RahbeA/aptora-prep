"""Google sign-in via Firebase Authentication.

The browser signs in with Google through Firebase and sends us the Firebase ID token. We verify the
token's signature, audience and issuer against our Firebase project, then treat the verified Google
email like any other login. Django's session stays the only thing that keeps someone signed in.
"""

import time

from django.conf import settings


class InvalidToken(Exception):
    pass


CLOCK_SKEW = 60


def configured():
    return bool(
        settings.FIREBASE_PROJECT_ID
        and settings.FIREBASE_API_KEY
        and settings.FIREBASE_AUTH_DOMAIN
        and settings.FIREBASE_APP_ID
    )


def public_config():
    if not configured():
        return None
    return {
        "apiKey": settings.FIREBASE_API_KEY,
        "authDomain": settings.FIREBASE_AUTH_DOMAIN,
        "projectId": settings.FIREBASE_PROJECT_ID,
        "appId": settings.FIREBASE_APP_ID,
    }


def verify(token):
    """Return {uid, email, name} for a valid Firebase ID token from a Google sign-in, else raise InvalidToken."""
    if not token or not isinstance(token, str) or len(token) > 4096:
        raise InvalidToken("missing")
    claims = _decode(token)
    firebase = claims.get("firebase") or {}
    if firebase.get("sign_in_provider") != "google.com":
        raise InvalidToken("provider")
    email = (claims.get("email") or "").strip().lower()
    if not email or claims.get("email_verified") is not True:
        raise InvalidToken("email")
    uid = claims.get("sub") or ""
    if not uid or not isinstance(uid, str):
        raise InvalidToken("uid")
    return {"uid": uid, "email": email, "name": (claims.get("name") or "").strip()}


def _decode(token):
    # google.oauth2.id_token.verify_firebase_token: signature against Google's public keys, aud, iss, sub, exp, iat.
    from google.auth import exceptions
    from google.auth.transport import requests as ga_requests
    from google.oauth2 import id_token

    project = settings.FIREBASE_PROJECT_ID
    try:
        claims = id_token.verify_firebase_token(
            token,
            ga_requests.Request(),
            audience=project,
            clock_skew_in_seconds=CLOCK_SKEW,
        )
    except (ValueError, exceptions.GoogleAuthError) as e:
        raise InvalidToken("signature") from e
    if claims.get("iss") != f"https://securetoken.google.com/{project}":
        raise InvalidToken("issuer")
    now = time.time()
    for claim in ("exp", "iat", "auth_time"):
        value = claims.get(claim)
        if not isinstance(value, (int, float)):
            raise InvalidToken(claim)
    if claims["exp"] < now - CLOCK_SKEW:
        raise InvalidToken("exp")
    if claims["iat"] > now + CLOCK_SKEW:
        raise InvalidToken("iat")
    if claims["auth_time"] > now + CLOCK_SKEW:
        raise InvalidToken("auth_time")
    return claims
