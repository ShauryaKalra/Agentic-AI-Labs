"""Offline tests for chat_assistant.py. No API key or network is needed:
the OpenAI client is replaced by a fake that returns scripted replies or errors."""
try:  # newer openai releases ship with httpx2, older ones use httpx
    import httpx2 as httpx
except ImportError:
    import httpx
import openai
import pytest

import chat_assistant as ca


class FakeClient:
    """Mimics client.chat.completions.create(...) with a scripted list of outcomes."""

    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.calls = []  # the messages list from each call
        self.chat = self
        self.completions = self

    def create(self, model, messages, temperature, max_tokens):
        self.calls.append(list(messages))
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        msg = type("M", (), {"content": outcome})
        choice = type("C", (), {"message": msg})
        return type("R", (), {"choices": [choice]})


def _response(status):
    return httpx.Response(status, request=httpx.Request("POST", "https://api.openai.com/v1/x"))


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    monkeypatch.setattr(ca.time, "sleep", lambda s: None)


def test_single_turn_returns_reply_and_sends_system_prompt():
    fake = FakeClient(["hello"])
    assert ca.single_turn(fake, "hi") == "hello"
    assert fake.calls[0][0]["role"] == "system"
    assert fake.calls[0][1] == {"role": "user", "content": "hi"}


def test_session_remembers_earlier_turns():
    fake = FakeClient(["a1", "a2"])
    s = ca.ChatSession(fake)
    s.send("q1")
    s.send("q2")
    roles = [m["role"] for m in fake.calls[1]]
    assert roles == ["system", "user", "assistant", "user"]
    assert fake.calls[1][1]["content"] == "q1"


def test_memory_window_drops_old_messages_but_keeps_system():
    fake = FakeClient(["a"] * 4)
    s = ca.ChatSession(fake, max_messages=2)
    for q in ["q1", "q2", "q3", "q4"]:
        s.send(q)
    last = fake.calls[-1]
    assert last[0]["role"] == "system"
    assert len(last) == 3  # system + 2 most recent messages
    assert last[-1]["content"] == "q4"


def test_reset_clears_history():
    s = ca.ChatSession(FakeClient(["a"]))
    s.send("q")
    s.reset()
    assert s.history == []


def test_retries_rate_limit_then_succeeds():
    fake = FakeClient([openai.RateLimitError("slow down", response=_response(429), body=None), "ok"])
    assert ca.safe_completion(fake, [{"role": "user", "content": "x"}]) == "ok"
    assert len(fake.calls) == 2


def test_gives_up_after_max_retries():
    err = openai.APIConnectionError(request=httpx.Request("POST", "https://x"))
    fake = FakeClient([err, err, err])
    with pytest.raises(ca.ChatError, match="Gave up"):
        ca.safe_completion(fake, [{"role": "user", "content": "x"}])
    assert len(fake.calls) == 3


def test_auth_error_is_not_retried():
    fake = FakeClient([openai.AuthenticationError("bad key", response=_response(401), body=None)])
    with pytest.raises(ca.ChatError, match="Authentication"):
        ca.safe_completion(fake, [{"role": "user", "content": "x"}])
    assert len(fake.calls) == 1


def test_server_error_is_retried_but_client_error_is_not():
    ok = FakeClient([openai.InternalServerError("boom", response=_response(500), body=None), "fine"])
    assert ca.safe_completion(ok, [{"role": "user", "content": "x"}]) == "fine"
    nf = FakeClient([openai.NotFoundError("nope", response=_response(404), body=None)])
    with pytest.raises(ca.ChatError, match="404"):
        ca.safe_completion(nf, [{"role": "user", "content": "x"}])
    assert len(nf.calls) == 1


def test_failed_send_does_not_pollute_history():
    err = openai.AuthenticationError("bad key", response=_response(401), body=None)
    s = ca.ChatSession(FakeClient([err]))
    with pytest.raises(ca.ChatError):
        s.send("q")
    assert s.history == []


def test_missing_key_gives_clear_error(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="OPENAI_API_KEY"):
        ca.get_api_key()


def test_key_read_from_environment(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    assert ca.get_api_key() == "sk-test"


def test_base_url_is_optional_and_configurable(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.delenv("OPENAI_BASE_URL", raising=False)
    assert "api.openai.com" in str(ca.make_client().base_url)
    monkeypatch.setenv("OPENAI_BASE_URL", "https://example.test/v1/")
    assert "example.test" in str(ca.make_client().base_url)
