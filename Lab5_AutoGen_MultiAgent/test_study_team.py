"""Offline tests. A scripted model replaces the real one, so no key or network is needed.

    pytest -q
"""
import asyncio

import pytest
from autogen_ext.models.replay import ReplayChatCompletionClient

import llm_config
from llm_config import ConfigError, load_settings
from study_team import InputError, Request, check_quiz, explain_error, run_session, validate_request, verdict_of

LESSON = "LESSON: Mean\nThe mean is the sum divided by the count.\nKey points:\n- add\n- count\n- divide"
QUIZ = """QUIZ
Q1. Mean of 2 and 4?
A) 2
B) 3
C) 4
D) 6
ANSWER KEY:
1. B - (2+4)/2"""
OK = "Looks correct.\nVERDICT: APPROVED"
FIX_QUIZ = "Option C is also defensible.\nVERDICT: REVISE_QUIZ"
FIX_LESSON = "Add an example.\nVERDICT: REVISE_LESSON"


def run(replies, request=None, **kwargs):
    return asyncio.run(run_session(request or Request("the mean", questions=1), ReplayChatCompletionClient(replies), **kwargs))


def speakers(result):
    return [m["speaker"] for m in result.messages]


def test_three_agents_speak_in_order_and_stop_on_approval():
    r = run([LESSON, QUIZ, OK])
    assert speakers(r) == ["Student", "Tutor", "Quiz_Generator", "Evaluator"]
    assert r.status == "approved" and "APPROVED" in r.stop_reason
    assert "LESSON: Mean" in r.final_response and "ANSWER KEY" in r.final_response
    assert r.quiz_problems == []


def test_quiz_revision_goes_back_to_the_quiz_generator():
    r = run([LESSON, QUIZ, FIX_QUIZ, QUIZ, OK])
    assert speakers(r)[1:] == ["Tutor", "Quiz_Generator", "Evaluator", "Quiz_Generator", "Evaluator"]
    assert r.status == "approved"


def test_lesson_revision_goes_back_to_the_tutor():
    r = run([LESSON, QUIZ, FIX_LESSON, LESSON, QUIZ, OK])
    assert speakers(r)[3:5] == ["Evaluator", "Tutor"]
    assert r.status == "approved"


def test_message_limit_stops_an_endless_argument():
    r = run([LESSON, QUIZ, FIX_QUIZ] + [QUIZ, FIX_QUIZ] * 10, max_messages=6)
    assert len(r.messages) == 6
    assert r.status == "limit_reached"
    assert "NOT APPROVED" in r.final_response


def test_vague_request_stops_after_the_tutor_asks():
    r = run(["NEED_INFO: Which subject is your test on?"], Request("help me study"))
    assert speakers(r) == ["Student", "Tutor"]
    assert r.status == "need_info" and r.final_response == "Which subject is your test on?"


def test_service_failure_keeps_the_partial_conversation():
    r = run([LESSON])  # the scripted model runs out, like a service failing midway
    assert r.status == "error" and r.error
    assert "LESSON: Mean" in r.final_response and "INCOMPLETE" in r.final_response


@pytest.mark.parametrize("request_", [
    Request(""), Request("   "), Request("??"), Request("12345"), Request("x" * 501),
    Request("lists", questions=0), Request("lists", questions=9), Request("lists", level="expert"),
])
def test_bad_input_is_rejected_before_any_model_call(request_):
    with pytest.raises(InputError):
        validate_request(request_)


def test_revision_rule_is_only_in_the_task_when_asked():
    assert "Review rule" not in Request("lists").task()
    assert "Review rule" in Request("lists", require_revision=True).task()


def test_verdict_takes_the_last_line():
    assert verdict_of("VERDICT: REVISE_QUIZ ... VERDICT: APPROVED") == "APPROVED"
    assert verdict_of("no verdict here") is None


def test_quiz_check_catches_format_problems():
    assert check_quiz(QUIZ, 1) == []
    assert "expected 2 questions, found 1" in check_quiz(QUIZ, 2)
    assert any("options" in p for p in check_quiz(QUIZ.replace("D) 6\n", ""), 1))
    assert any("answer key" in p for p in check_quiz(QUIZ.split("ANSWER KEY")[0], 1))


def test_service_errors_become_plain_messages():
    assert "key was rejected" in explain_error(RuntimeError("AuthenticationError: 401"))
    assert "rate limit" in explain_error(RuntimeError("RateLimitError: 429"))


def test_missing_key_gives_a_clear_message(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "groq")
    monkeypatch.setattr(llm_config, "_read_key", lambda name: None)  # ignore any real key (.env or Colab)
    with pytest.raises(ConfigError, match="GROQ_API_KEY"):
        load_settings()
