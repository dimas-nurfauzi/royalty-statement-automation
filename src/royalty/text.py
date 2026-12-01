"""Small text helpers shared by the generator and the matcher."""

import unicodedata


def strip_accents(s: str) -> str:
    """'Café Été' -> 'Cafe Ete'."""
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
