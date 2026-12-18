"""The formula guard shared by the waitlist CSV export and import.

A spreadsheet runs a cell starting with = + - @ tab or CR as a formula, so the export writes a
leading apostrophe in front of those. It also guards a value that already starts with an
apostrophe, so the import can always remove exactly one and get the original value back.
"""

GUARDED = ("=", "+", "-", "@", "\t", "\r", "'")


def spreadsheet_safe(value):
    """Stop a hostile name like =HYPERLINK(...) from running as a formula."""
    text = str(value)
    return "'" + text if text.startswith(GUARDED) else text


def unguard(value):
    """Undo spreadsheet_safe: "'=..." was written for "=...", "''x" for "'x"."""
    value = value or ""
    if len(value) > 1 and value[0] == "'" and value[1] in GUARDED:
        return value[1:]
    return value
