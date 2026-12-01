from decimal import Decimal as D
from pathlib import Path

import pytest

from royalty import catalogue
from royalty.formats import Line
from royalty.matching import Matcher, normalise_title

CAT = catalogue.load(Path(__file__).parent.parent / "data" / "catalogue")
MATCHER = Matcher(CAT)


def line(title, iswc=None, writers=()):
    return Line(1, title, D("1.00"), iswc, tuple(writers), "", (title,))


def work_id(title):
    return next(w.work_id for w in CAT.works.values() if w.title == title)


@pytest.mark.parametrize(
    ("raw", "norm"),
    [
        ("Café de Medianoche (Live)", "cafe de medianoche"),
        ("CAFE DE MEDIANOCHE - Remastered 2021", "cafe de medianoche"),
        ("Sunday Ferry - Radio Edit", "sunday ferry"),
        ("Dämmerung in Blau [Acoustic]", "dammerung in blau"),
        ("Salt-in-the-Wind", "salt in the wind"),
    ],
)
def test_normalise_title(raw, norm):
    assert normalise_title(raw) == norm


def test_valid_iswc_wins_over_title():
    work = CAT.works[work_id("Paper Lanterns")]
    m = MATCHER.match(line("PAPER LANTERNS", iswc=work.iswc))
    assert (m.work_id, m.method, m.reasons) == (work.work_id, "iswc", ())


def test_iswc_pointing_at_a_different_song_goes_to_review():
    other = CAT.works[work_id("Paper Lanterns")]
    m = MATCHER.match(line("Midnight Laundromat", iswc=other.iswc))
    assert "iswc_title_conflict" in m.reasons


def test_mistyped_iswc_falls_back_to_title_and_is_flagged():
    m = MATCHER.match(line("Velvet Compass", iswc="T-123.456.789-0"))
    assert m.work_id == work_id("Velvet Compass")
    assert m.method == "title"
    assert "invalid_iswc" in m.flags


def test_typo_is_a_suggestion_never_automatic():
    m = MATCHER.match(line("Lcihter am Hafen"))
    assert (m.work_id, m.method) == (work_id("Lichter am Hafen"), "suggestion")
    assert "close_title" in m.reasons


@pytest.mark.parametrize("title", ["Static Orange", "Langit Biru", "Harbour Lights Again"])
def test_lookalikes_that_are_not_ours_are_not_matched(title):
    m = MATCHER.match(line(title))
    assert m.work_id is None
    assert "not_found" in m.reasons


def test_writers_on_the_statement_must_be_on_the_work():
    title = "Neon Monsoon"
    right = [CAT.writers[s.writer_id].name for s in CAT.works[work_id(title)].shares]
    assert MATCHER.match(line(title, writers=right)).reasons == ()
    assert "writer_mismatch" in MATCHER.match(line(title, writers=["Nobody Known"])).reasons
