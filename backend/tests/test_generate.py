"""Generation flow tests with fake providers; no network."""

from typing import Any

from droplet_api.generate import Generated, GenerationFailure, generate_spec

GOOD = {"schema": 1, "name": "Ok", "family": "small", "background": "surface",
        "root": {"type": "text", "text": "{{percent}}"}}
BAD = {"schema": 1, "name": "Bad", "family": "small", "background": "nope",
       "root": {"type": "text", "text": "{{percent}}"}}


class Scripted:
    name = "fake"

    def __init__(self, replies: list[dict[str, Any]]) -> None:
        self.replies = replies
        self.feedback: list[list[dict[str, str]] | None] = []

    def generate(self, prompt: str, family: str,
                 feedback: list[dict[str, str]] | None = None) -> dict[str, Any]:
        self.feedback.append(feedback)
        return self.replies.pop(0)


def test_first_valid_is_one_attempt() -> None:
    result = generate_spec(Scripted([GOOD]), "p", "small")
    assert isinstance(result, Generated) and result.attempts == 1


def test_repair_on_second_attempt_gets_feedback() -> None:
    provider = Scripted([BAD, GOOD])
    result = generate_spec(provider, "p", "small")
    assert isinstance(result, Generated) and result.attempts == 2
    assert provider.feedback[0] is None
    assert provider.feedback[1] == [
        {"code": "E_COLOR", "path": "background", "message": "color must be a token or #RRGGBB"}]


def test_both_invalid_fails_with_errors() -> None:
    result = generate_spec(Scripted([BAD, BAD]), "p", "small")
    assert isinstance(result, GenerationFailure)
    assert [e.code for e in result.errors] == ["E_COLOR"]


def test_reply_without_tool_call_counts_as_invalid() -> None:
    result = generate_spec(Scripted([{}, {}]), "p", "small")
    assert isinstance(result, GenerationFailure)
    assert result.errors[0].code == "E_REQUIRED"
