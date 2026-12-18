"""Clean event props: small, flat, and free of personal data."""
import ipaddress
import json
import re

MAX_BYTES = 2048  # serialized JSON, after cleaning
MAX_KEYS = 20
MAX_KEY_LEN = 40
MAX_STR = 200
MAX_LIST = 20

# Keys that name a person or reach them. Matched case-insensitively and ignoring "_" and "-", so
# user_ip, userIp and user-ip are one key. Exact keys first, then substrings.
PII_KEYS = {
    "name", "firstname", "lastname", "fullname", "username", "displayname", "studentname", "parentname",
    "phone", "ip", "ipaddress", "userip", "clientip", "address", "ssn", "birthdate", "birthday",
}
# Substrings catch camelCase and run-together keys too: studentName, childname, homeAddr, dateOfBirth.
PII_SUBSTRINGS = ("email", "password", "token", "secret", "phone", "addr", "name", "birth", "dob")
EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
# Phone-like values: +44 20 7946 0958, (502) 555-0142, 502.555.0142, +15025550142. A run of digits and
# phone punctuation with 10-15 digits that is either written with separators or starts with "+".
# A bare run of digits such as 5025550142 is kept on purpose: ids and counts look exactly like that.
PHONE_RUN = re.compile(r"\+?\(?\d[\d\s().-]{8,}\d")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
IPV4 = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")
IPV6 = re.compile(r"(?<![\w:])(?:[0-9a-fA-F]{0,4}:){2,7}[0-9a-fA-F]{0,4}(?![\w:])")


def looks_like_phone(value: str) -> bool:
    for run in PHONE_RUN.findall(DATE.sub(" ", value)):
        digits = sum(c.isdigit() for c in run)
        if 10 <= digits <= 15 and (run.startswith("+") or any(c in run for c in " ().-")):
            return True
    return False


def looks_like_ip(value: str) -> bool:
    for found in (*IPV4.findall(value), *IPV6.findall(value)):
        try:
            ipaddress.ip_address(found)
            return True
        except ValueError:
            continue
    return False


SCALARS = (str, int, float, bool, type(None))


class PropsTooLarge(ValueError):
    pass


def is_pii_key(key: str) -> bool:
    k = key.lower().replace("_", "").replace("-", "")
    return k in PII_KEYS or any(s in k for s in PII_SUBSTRINGS)


def _scalar(v):
    if isinstance(v, str):
        return None if EMAIL_RE.search(v) or looks_like_phone(v) or looks_like_ip(v) else v[:MAX_STR]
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
