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
        self.calls = []     # the messages list from each call
        self.requests = []  # every argument from each call
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        self.calls.append(list(kwargs["messages"]))
        self.requests.append(kwargs)
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        msg = type("M", (), {"content": outcome})
        choice = type("C", (), {"message": msg, "finish_reason": "stop"})
        return type("R", (), {"choices": [choice]})


def _error(cls, status, text="boom"):
    request = httpx.Request("POST", "https://example.test/v1/chat/completions")
    return cls(text, response=httpx.Response(status, request=request), body=None)


def _ask(client, **kwargs):
    return ca.safe_completion(client, [{"role": "user", "content": "x"}], **kwargs)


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
    assert [m["role"] for m in fake.calls[1]] == ["system", "user", "assistant", "user"]
    assert fake.calls[1][1]["content"] == "q1"


def test_memory_window_keeps_system_and_last_turn_only():
    fake = FakeClient(["a1", "a2", "a3", "a4"])
    s = ca.ChatSession(fake, max_turns=1)
    for q in ["q1", "q2", "q3", "q4"]:
        s.send(q)
    assert [m["content"] for m in fake.calls[-1][1:]] == ["q3", "a3", "q4"]
    assert fake.calls[-1][0]["role"] == "system"


def test_zero_turns_means_no_memory():
    fake = FakeClient(["a1", "a2"])
    s = ca.ChatSession(fake, max_turns=0)
    s.send("q1")
    s.send("q2")
    assert len(fake.calls[1]) == 2


def test_reset_clears_history():
    s = ca.ChatSession(FakeClient(["a"]))
    s.send("q")
    s.reset()
    assert s.history == []


def test_empty_input_is_rejected_without_an_api_call():
    fake = FakeClient([])
    with pytest.raises(ca.ChatError, match="type a question"):
        ca.single_turn(fake, "   ")
    assert fake.calls == []


def test_empty_reply_is_reported():
    with pytest.raises(ca.ChatError, match="no text"):
        _ask(FakeClient([""]))


def test_retries_rate_limit_then_succeeds():
    fake = FakeClient([_error(openai.RateLimitError, 429), "ok"])
    assert _ask(fake) == "ok"
    assert len(fake.calls) == 2


def test_gives_up_after_max_retries():
    err = openai.APIConnectionError(request=httpx.Request("POST", "https://x"))
    fake = FakeClient([err] * 4)
    with pytest.raises(ca.ChatError, match="Gave up"):
        _ask(fake)
    assert len(fake.calls) == 4


def test_server_error_is_retried():
    fake = FakeClient([_error(openai.InternalServerError, 500), "fine"])
    assert _ask(fake) == "fine"


@pytest.mark.parametrize("error, message", [
    (_error(openai.AuthenticationError, 401), "Authentication"),
    (_error(openai.BadRequestError, 400, "API key not valid"), "Authentication"),
    (_error(openai.BadRequestError, 400, "bad field"), "bad request"),
    (_error(openai.NotFoundError, 404), "not found"),
    (_error(openai.PermissionDeniedError, 403), "403"),
])
def test_our_mistakes_are_not_retried(error, message):
    fake = FakeClient([error])
    with pytest.raises(ca.ChatError, match=message):
        _ask(fake)
    assert len(fake.calls) == 1


def test_wrong_gemini_key_found_in_raw_response_body():
    request = httpx.Request("POST", "https://example.test/v1/chat/completions")
    body = [{"error": {"code": 400, "message": "API key not valid."}}]
    response = httpx.Response(400, request=request, json=body)
    error = openai.BadRequestError("Error code: 400", response=response, body=body)
    with pytest.raises(ca.ChatError, match="Authentication"):
        _ask(FakeClient([error]))


def test_failed_send_does_not_pollute_history():
    s = ca.ChatSession(FakeClient([_error(openai.AuthenticationError, 401)]))
    with pytest.raises(ca.ChatError):
        s.send("q")
    assert s.history == []


@pytest.mark.parametrize("provider", ["gemini", "openai"])
def test_each_provider_uses_its_own_key_and_server(provider, monkeypatch):
    config = ca.PROVIDERS[provider]
    monkeypatch.setenv(config["key_name"], "test-key")
    client = ca.make_client(provider)
    assert str(client.base_url).rstrip("/") == config["base_url"].rstrip("/")
    assert client.api_key == "test-key"


def test_provider_extras_are_sent():
    fake = FakeClient(["ok"])
    _ask(fake, provider="openai")
    assert fake.requests[0]["reasoning_effort"] == "none"
    assert "max_completion_tokens" in fake.requests[0]


def test_missing_key_gives_clear_error(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        ca.get_api_key("gemini")


def test_results_file_is_written(tmp_path, monkeypatch):
    monkeypatch.setattr(ca, "RESULTS", [])
    ca.ask(lambda q: "reply", "question")
    path = tmp_path / "outputs" / "r.md"
    ca.save_results(str(path))
    text = path.read_text(encoding="utf-8")
    assert "question" in text and "reply" in text
