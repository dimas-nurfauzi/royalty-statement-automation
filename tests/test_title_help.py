"""The LLM only changes what a person is shown, and only within the choices the code gave it."""

from pathlib import Path

import pytest

from royalty import catalogue, llm
from royalty.formats import Line
from royalty.process import process_text
from royalty.title_help import TitleHelper

DATA = Path(__file__).parent.parent / "data"
CAT = catalogue.load(DATA / "catalogue")


class FakeLlm:
    """Answers from a dict keyed by line title; records what it was asked."""

    name = "fake"

    def __init__(self, answers: dict[str, str], fail: bool = False):
        self.answers, self.fail, self.asked = answers, fail, []

    def ask(self, system, user, schema):
        self.asked.append((user, schema))
        if self.fail:
            raise llm.LlmError("down")
        title = next(t for t in self.answers if t in user) if self.answers else None
        return {"reason": "fake", "match": self.answers.get(title, "none")}


def line(title: str, writers: tuple[str, ...] = ()) -> Line:
    return Line(1, title, 0, None, writers, "", (title,))


def test_candidates_are_the_closest_titles():
    helper = TitleHelper(FakeLlm({}), CAT)
    picks = helper.candidates(line("Wild Ginger feat. Performer 12"))
    assert len(picks) == 5 and picks[0] == "WK023"


def test_iswc_song_is_always_a_candidate():
    helper = TitleHelper(FakeLlm({}), CAT)
    assert "WK038" in helper.candidates(line("SALT IN THE WIND"), extra="WK038")


def test_the_schema_only_allows_the_candidates_or_none():
    fake = FakeLlm({"Neon Monsoon - Extended": "WK036"})
    help_ = TitleHelper(fake, CAT).ask(line("Neon Monsoon - Extended"))
    assert help_.work_id == "WK036"
    _, schema = fake.asked[0]
    assert schema["properties"]["match"]["enum"] == [*help_.candidates, "none"]


def test_an_answer_outside_the_choices_is_ignored():
    fake = FakeLlm({"Neon Monsoon - Extended": "WK001"})  # not among the candidates
    assert TitleHelper(fake, CAT).ask(line("Neon Monsoon - Extended")) is None


def test_the_model_never_sees_amounts():
    fake = FakeLlm({})
    TitleHelper(fake, CAT).ask(Line(1, "Neon Monsoon - Extended", 123, None, (), "", ("x",)))
    user, _ = fake.asked[0]
    assert "123" not in user


STREAM = """track_title,performer,isrc,streams,revenue_usd
Neon Monsoon - Extended,P,ZZ,1,1.0000
Paper Lanterns,P,ZZ,1,2.0000
"""


def test_llm_suggestion_replaces_the_rules_but_the_line_stays_in_review():
    fake = FakeLlm({"Neon Monsoon - Extended": "WK036"})
    r = process_text(STREAM, "s.csv", CAT, helper=TitleHelper(fake, CAT))
    hard, easy = r["lines"]
    assert (hard["work_id"], hard["suggested_by"], hard["status"]) == ("WK036", "llm", "review")
    assert hard["rules_work_id"] is None
    assert (easy["status"], easy["suggested_by"]) == ("auto", "rules")
    assert len(fake.asked) == 1  # automatic lines are never sent to the LLM
    assert r["payouts"] == process_text(STREAM, "s.csv", CAT)["payouts"]


def test_a_failing_llm_falls_back_to_the_rules():
    r = process_text(STREAM, "s.csv", CAT, helper=TitleHelper(FakeLlm({}, fail=True), CAT))
    assert r == process_text(STREAM, "s.csv", CAT)  # exactly as if there were no LLM


def test_from_env(monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    assert llm.from_env() is None
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.setenv("OLLAMA_MODEL", "m")
    assert llm.from_env().name == "ollama/m"
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    with pytest.raises(ValueError):
        llm.from_env()


def test_unreachable_ollama_is_an_llm_error():
    client = llm.Ollama(url="http://127.0.0.1:9", timeout=1)
    with pytest.raises(llm.LlmError):
        client.ask("s", "u", {"type": "object"})
    assert (client.stats.calls, client.stats.failures) == (1, 1)


def test_a_connection_reset_is_an_llm_error(monkeypatch):
    """Ollama still starting up resets the connection; that must not crash a statement."""

    def reset(*args, **kwargs):
        raise ConnectionResetError(104, "Connection reset by peer")

    monkeypatch.setattr(llm.urllib.request, "urlopen", reset)
    with pytest.raises(llm.LlmError):
        llm.Ollama().ask("s", "u", {"type": "object"})
