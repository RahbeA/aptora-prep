"""Clean event props: small, flat, and free of personal data."""
import json
import re

MAX_BYTES = 2048  # serialized JSON, after cleaning
MAX_KEYS = 20
MAX_KEY_LEN = 40
MAX_STR = 200
MAX_LIST = 20

# Keys that name a person or reach them. Matched case-insensitively, exactly or by substring.
PII_KEYS = {
    "name", "first_name", "last_name", "full_name", "username", "display_name", "student_name", "parent_name",
    "phone", "ip", "ip_address", "address", "dob", "birthdate", "birth_date", "birthday",
}
# Substrings catch camelCase and run-together keys too: studentName, childname, homeAddr.
PII_SUBSTRINGS = ("email", "password", "token", "secret", "phone", "addr", "name")
EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
# Phone-like values: +44 20 7946 0958, (502) 555-0142, 502.555.0142, +15025550142. A run of digits and
# phone punctuation with 10-15 digits that is either written with separators or starts with "+".
PHONE_RUN = re.compile(r"\+?\(?\d[\d\s().-]{8,}\d")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def looks_like_phone(value: str) -> bool:
    for run in PHONE_RUN.findall(DATE.sub(" ", value)):
        digits = sum(c.isdigit() for c in run)
        if 10 <= digits <= 15 and (run.startswith("+") or any(c in run for c in " ().-")):
            return True
    return False
SCALARS = (str, int, float, bool, type(None))


class PropsTooLarge(ValueError):
    pass


def is_pii_key(key: str) -> bool:
    k = key.lower()
    return k in PII_KEYS or any(s in k for s in PII_SUBSTRINGS)


def _scalar(v):
    if isinstance(v, str):
        return None if EMAIL_RE.search(v) or looks_like_phone(v) else v[:MAX_STR]
    if isinstance(v, float) and v != v:  # NaN is not valid JSON
        return None
    return v


def clean_props(raw) -> tuple[dict, list[str]]:
    """Returns (props, dropped_keys). Non-dicts become {}; nested objects, PII keys and email-like
    strings are dropped; strings are cut to 200 characters. Raises PropsTooLarge if the result
    is still over MAX_BYTES."""
    if not isinstance(raw, dict):
        return {}, []
    out, dropped = {}, []
    for key, value in raw.items():
        key = str(key)
        if len(out) >= MAX_KEYS or len(key) > MAX_KEY_LEN or is_pii_key(key):
            dropped.append(key[:MAX_KEY_LEN])
            continue
        if isinstance(value, SCALARS):
            original, value = value, _scalar(value)
            if value is None and original is not None:
                dropped.append(key)
                continue
        elif isinstance(value, (list, tuple)) and all(isinstance(x, SCALARS) for x in value):
            value = [x for x in (_scalar(x) for x in value[:MAX_LIST]) if x is not None]
        else:
            dropped.append(key)
            continue
        out[key] = value
    if len(json.dumps(out, default=str)) > MAX_BYTES:
        raise PropsTooLarge(f"props are larger than {MAX_BYTES} bytes")
    return out, dropped
