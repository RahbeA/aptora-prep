"""Server-side check of an ops FeatureFlag for one user. Same rule as the public status endpoint
(config/maintenance.py): enabled, and either rolled out to 100% or the user's stable hash bucket is under the
rollout. Keep the two in step.

A flag with no ops row falls back to DEFAULTS (overridable per environment with the optional
`KNOWLEDGE_FLAG_DEFAULTS` setting, a dict of key -> bool). `plan_v1` defaults on. A row that exists always
wins, so an ops admin turns plan v1 off by adding a `plan_v1` flag left disabled (or with a lower rollout).
There is deliberately no data migration for it: a row inserted by `migrate` would differ between the SQLite
copy and the freshly migrated Postgres in the cutover (ops/tests_cutover, pg_verify_cutover)."""
from django.conf import settings

DEFAULTS = {"plan_v1": True}


def default_for(key):
    return bool({**DEFAULTS, **(getattr(settings, "KNOWLEDGE_FLAG_DEFAULTS", None) or {})}.get(key, False))


def is_on(key, user):
    from ops.models import FeatureFlag

    f = FeatureFlag.objects.filter(key=key).first()
    if f is None:
        return default_for(key)
    if not f.enabled:
        return False
    if f.rollout >= 100:
        return True
    uid = getattr(user, "pk", None) if getattr(user, "is_authenticated", False) else None
    return uid is not None and (uid * 2654435761 + sum(map(ord, f.key))) % 100 < f.rollout
