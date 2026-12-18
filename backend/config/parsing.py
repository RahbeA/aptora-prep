"""Reading numbers that people type."""
import re

_DIGITS = re.compile(r"[0-9]+")


def ascii_int(value, max_digits=18):
    """`value` as an int if it is ASCII digits only (surrounding spaces allowed), else None.

    `str.isdigit()` also accepts characters such as '²' that `int()` can't read, and `int()` refuses very long
    strings, so `if s.isdigit(): int(s)` can raise. Ints are accepted as they are when they're not negative;
    bools and everything else are None. 18 digits fit a 64-bit integer.
    """
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        value = str(value)
    if not isinstance(value, str):
        return None
    value = value.strip()
    if not _DIGITS.fullmatch(value) or len(value) > max_digits:
        return None
    return int(value)
