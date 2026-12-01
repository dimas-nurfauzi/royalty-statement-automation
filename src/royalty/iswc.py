"""ISWC: the international ID for a musical work (the song, not a recording).

Format: ``T-123.456.789-C``: the letter T, nine digits, and a check digit C.
The check digit catches most typos, so a mistyped ISWC is rejected instead of
pointing at the wrong song.
"""

import re

_DIGITS = re.compile(r"^T(\d{9})(\d)$")


def check_digit(nine_digits: str) -> int:
    """Check digit for nine digits: 1 (for the T) + sum of position x digit, mod 10."""
    if len(nine_digits) != 9 or not nine_digits.isdigit():
        raise ValueError(f"need nine digits, got {nine_digits!r}")
    total = 1 + sum(i * int(d) for i, d in enumerate(nine_digits, start=1))
    return (10 - total % 10) % 10


def format_iswc(nine_digits: str) -> str:
    """``123456789`` -> ``T-123.456.789-C`` with the right check digit."""
    c = check_digit(nine_digits)
    d = nine_digits
    return f"T-{d[0:3]}.{d[3:6]}.{d[6:9]}-{c}"


def normalise(raw: str | None) -> str | None:
    """Any common spelling -> ``T1234567890``, or None if empty or invalid.

    Statements write ISWCs as ``T-123.456.789-0``, ``T1234567890`` or
    ``t 123 456 789 0``. Invalid ones (wrong length or check digit) return None,
    so the line falls back to title matching instead of trusting a bad ID.
    """
    if raw is None:
        return None
    compact = re.sub(r"[\s.\-]", "", raw).upper()
    m = _DIGITS.match(compact)
    if not m:
        return None
    nine, given = m.groups()
    if check_digit(nine) != int(given):
        return None
    return compact
