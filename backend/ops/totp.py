"""Time-based one-time codes (RFC 6238), compatible with Google Authenticator, 1Password, Authy."""
import base64
import hashlib
import hmac
import secrets
import struct
import time
from urllib.parse import quote


def new_secret():
    return base64.b32encode(secrets.token_bytes(20)).decode().rstrip("=")


def _code(secret, counter):
    key = base64.b32decode(secret + "=" * (-len(secret) % 8))
    digest = hmac.new(key, struct.pack(">Q", counter), hashlib.sha1).digest()
    o = digest[-1] & 0x0F
    return f"{(struct.unpack('>I', digest[o:o + 4])[0] & 0x7FFFFFFF) % 1_000_000:06d}"


def now_code(secret):
    return _code(secret, int(time.time()) // 30)


def verify(secret, code, window=1):
    code = "".join(c for c in str(code) if c in "0123456789")  # ASCII only: compare_digest refuses other digits
    if not secret or len(code) != 6:
        return False
    t = int(time.time()) // 30
    return any(hmac.compare_digest(_code(secret, t + d), code) for d in range(-window, window + 1))


def uri(secret, email):
    return f"otpauth://totp/{quote('Aptora Admin:' + email)}?secret={secret}&issuer={quote('Aptora Admin')}"


def hash_code(code):
    return hashlib.sha256(code.strip().lower().replace("-", "").encode()).hexdigest()


def recovery_codes(n=8):
    plain = [f"{secrets.token_hex(3)}-{secrets.token_hex(3)}" for _ in range(n)]
    return plain, [hash_code(c) for c in plain]
