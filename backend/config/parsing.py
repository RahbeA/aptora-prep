"""Reading numbers that people type."""
import re

_DIGITS = re.compile(r"[0-9]+")
_SIGNED = re.compile(r"-?[0-9]+")


def ascii_int(value, max_digits=18, signed=False):
    """`value` as an int if it is ASCII digits only (surrounding spaces allowed), else None.

    `str.isdigit()` also accepts characters such as '²' that `int()` can't read, and `int()` refuses very long
    strings, so `if s.isdigit(): int(s)` can raise. Ints are accepted as they are when they're not negative;
    bools and everything else are None. 18 digits fit a 64-bit integer. `signed=True` also allows a leading "-",
    for values that are clamped afterwards. 0 is a real result: compare with None, not with `or`.
    """
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        value = str(value)
    if not isinstance(value, str):
        return None
    value = value.strip()
    if not (_SIGNED if signed else _DIGITS).fullmatch(value) or len(value.lstrip("-")) > max_digits:
        return None
    return int(value)


def _integer_field():
    from rest_framework import serializers

    class AsciiIntegerField(serializers.IntegerField):
        """DRF's IntegerField, but a string must be ASCII (an optional "-" and digits 0-9). DRF on its own takes
        "٣" as 3 and only refuses "²" by accident; this makes every typed number follow one rule."""

        def to_internal_value(self, data):
            if isinstance(data, str) and not re.fullmatch(r"\s*-?[0-9]+\s*", data):
                self.fail("invalid")
            return super().to_internal_value(data)

    return AsciiIntegerField


AsciiIntegerField = _integer_field()
