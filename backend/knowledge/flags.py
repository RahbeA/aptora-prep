"""Server-side check of an ops FeatureFlag for one user. Same rule as the public status endpoint
(config/maintenance.py): enabled, and either rolled out to 100% or the user's stable hash bucket is under the
rollout. Keep the two in step."""


def is_on(key, user):
    from ops.models import FeatureFlag

    f = FeatureFlag.objects.filter(key=key, enabled=True).first()
    if f is None:
        return False
    if f.rollout >= 100:
        return True
    uid = getattr(user, "pk", None) if getattr(user, "is_authenticated", False) else None
    return uid is not None and (uid * 2654435761 + sum(map(ord, f.key))) % 100 < f.rollout
