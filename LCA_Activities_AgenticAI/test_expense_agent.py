"""Offline tests for expense_agent.py. No API key or internet is needed.

Two kinds of stand-in are used: a FakeClient with scripted replies for the agent logic,
and a small local HTTP server that speaks the Chat Completions format, so the real
OpenAI library and Semantic Kernel can run end to end."""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace

try:  # newer openai releases ship with httpx2, older ones use httpx
    import httpx2 as httpx
except ImportError:
    import httpx
import inspect

import openai
import pytest

import expense_agent as ea

EXPENSES = {"rent": 12000, "food": 4500, "travel": 1800, "entertainment": 2200}


# ---------- helpers ----------

def tool_call(name, arguments, call_id="call_1"):
    args = arguments if isinstance(arguments, str) else json.dumps(arguments)
    return SimpleNamespace(id=call_id, function=SimpleNamespace(name=name, arguments=args))


def reply(content=None, tool_calls=None):
    return SimpleNamespace(content=content, tool_calls=tool_calls or [])


class FakeClient:
    """Mimics client.chat.completions.create(...) with a scripted list of outcomes."""

    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.requests = []
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        self.requests.append({**kwargs, "messages": list(kwargs["messages"])})
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return SimpleNamespace(choices=[SimpleNamespace(message=outcome, finish_reason="stop")])


def _error(cls, status, text="boom", headers=None):
    request = httpx.Request("POST", "https://example.test/v1/chat/completions")
    response = httpx.Response(status, request=request, headers=headers or {}, text=text)
    return cls(text, response=response, body=None)


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    monkeypatch.setattr(ea.time, "sleep", lambda s: None)


# ---------- native functions ----------

def test_total_and_top_expense():
    assert ea.calculate_total_expenses(EXPENSES) == {"total_expenses": 20500.0, "categories": 4}
    top = ea.identify_top_expense(EXPENSES)
    assert top["top_category"] == "rent" and top["amount"] == 12000.0
    assert top["share_percent"] == 58.5 and top["tied_with"] == []


def test_top_expense_reports_ties():
    assert ea.identify_top_expense({"a": 5, "b": 5, "c": 1})["tied_with"] == ["b"]


def test_savings_and_overspending():
    saved = ea.calculate_savings(40000, 20500)
    assert saved["savings"] == 19500.0 and saved["savings_rate_percent"] == 48.8
    assert saved["status"] == "saved"
    over = ea.calculate_savings(1000, 1500)
    assert over["savings"] == -500.0 and over["status"] == "overspent"


def test_remaining_budget():
    ok = ea.calculate_remaining_budget(25000, 20500)
    assert ok["remaining"] == 4500.0 and ok["percent_used"] == 82.0
    assert ok["status"] == "within budget"
    assert ea.calculate_remaining_budget(100, 150)["status"] == "over budget"


def test_numeric_strings_are_accepted():
    assert ea.calculate_total_expenses({"a": "1,000", "b": " 5 "})["total_expenses"] == 1005.0


@pytest.mark.parametrize("bad", [-1, "abc", None, True, float("nan"), float("inf"), [1], {}])
def test_invalid_amounts_are_rejected(bad):
    with pytest.raises(ea.InvalidInput):
        ea.calculate_total_expenses({"food": bad})


@pytest.mark.parametrize("bad", [None, [], [1, 2], {}, "rent"])
def test_expenses_must_be_a_non_empty_mapping(bad):
    with pytest.raises(ea.InvalidInput):
        ea.calculate_total_expenses(bad)


def test_income_and_budget_must_be_positive():
    with pytest.raises(ea.InvalidInput, match="greater than zero"):
        ea.calculate_savings(0, 100)
    with pytest.raises(ea.InvalidInput, match="negative"):
        ea.calculate_savings(-5, 100)
    with pytest.raises(ea.InvalidInput, match="greater than zero"):
        ea.calculate_remaining_budget(0, 10)


# ---------- schemas and execute_tool ----------

def test_every_function_has_one_matching_schema():
    schema = {t["function"]["name"]: t["function"]["parameters"] for t in ea.TOOLS}
    assert set(schema) == set(ea.FUNCTIONS)
    assert len(ea.FUNCTIONS) >= 3
    for name, function in ea.FUNCTIONS.items():
        params = list(inspect.signature(function).parameters)
        assert list(schema[name]["properties"]) == params
        assert schema[name]["required"] == params
        assert all(t["function"]["description"] for t in ea.TOOLS)


def test_execute_tool_runs_the_real_function():
    out = ea.execute_tool("calculate_savings", '{"income": 100, "total_expenses": 40}')
    assert out["savings"] == 60.0


def test_execute_tool_never_raises():
    assert "Unknown function" in ea.execute_tool("delete_everything", "{}")["error"]
    assert "not valid JSON" in ea.execute_tool("calculate_savings", "{oops")["error"]
    assert "JSON object" in ea.execute_tool("calculate_savings", "[1, 2]")["error"]
    assert "Wrong arguments" in ea.execute_tool("calculate_savings", '{"income": 5}')["error"]
    assert "Wrong arguments" in ea.execute_tool("calculate_savings", '{"x": 1, "income": 5, "total_expenses": 1}')["error"]
    assert "negative" in ea.execute_tool("calculate_savings", '{"income": -5, "total_expenses": 1}')["error"]
    assert "Wrong arguments" in ea.execute_tool("calculate_savings", "")["error"]


# ---------- call_model ----------

def _call(client, **kwargs):
    return ea.call_model(client, [{"role": "user", "content": "x"}], **kwargs)


def test_call_model_sends_tools_and_returns_the_message():
    fake = FakeClient([reply("hi")])
    assert _call(fake, tools=ea.TOOLS).content == "hi"
    request = fake.requests[0]
    assert request["tools"] == ea.TOOLS and request["tool_choice"] == "auto"
    assert request["model"] == ea.MODEL and "max_completion_tokens" in request


def test_call_model_omits_tools_when_none():
    fake = FakeClient([reply("hi")])
    _call(fake)
    assert "tools" not in fake.requests[0]


def test_gpt_oss_gets_low_reasoning_effort_others_do_not():
    assert ea.request_extras("openai/gpt-oss-120b") == {"reasoning_effort": "low"}
    assert ea.request_extras("gemini-3.5-flash-lite") == {}


def test_wrong_key_stops_at_once():
    for exc in (_error(openai.AuthenticationError, 401),
                _error(openai.BadRequestError, 400, '{"error": "API key not valid"}')):
        fake = FakeClient([exc])
        with pytest.raises(ea.ChatError, match="Authentication failed"):
            _call(fake)
        assert len(fake.requests) == 1


def test_missing_model_and_retired_model_messages():
    with pytest.raises(ea.ChatError, match="not found"):
        _call(FakeClient([_error(openai.NotFoundError, 404)]))
    with pytest.raises(ea.ChatError, match="retired"):
        _call(FakeClient([_error(openai.BadRequestError, 400, "The model has been decommissioned")]))


def test_other_bad_requests_are_not_retried():
    fake = FakeClient([_error(openai.BadRequestError, 400, "nonsense")])
    with pytest.raises(ea.ChatError, match="rejected"):
        _call(fake)
    assert len(fake.requests) == 1


def test_malformed_tool_call_is_retried():
    bad = _error(openai.BadRequestError, 400, '{"error": {"code": "tool_use_failed"}}')
    fake = FakeClient([bad, bad, reply("ok")])
    assert _call(fake).content == "ok"
    assert len(fake.requests) == 3


def test_malformed_tool_call_gives_up_with_a_clear_message():
    bad = _error(openai.BadRequestError, 400, "tool_use_failed")
    with pytest.raises(ea.ChatError, match="malformed"):
        _call(FakeClient([bad] * 3), max_retries=3)


def test_rate_limit_waits_for_the_time_groq_asks(monkeypatch):
    waits = []
    monkeypatch.setattr(ea.time, "sleep", waits.append)
    limited = _error(openai.RateLimitError, 429, "slow down", headers={"retry-after": "7"})
    assert _call(FakeClient([limited, reply("ok")])).content == "ok"
    assert waits == [7.0]


def test_retry_after_is_limited_and_falls_back():
    assert ea._retry_after(_error(openai.RateLimitError, 429, headers={"retry-after": "9999"}), 5) == 60.0
    assert ea._retry_after(_error(openai.RateLimitError, 429), 5) == 5


def test_server_errors_back_off_then_give_up(monkeypatch):
    waits = []
    monkeypatch.setattr(ea.time, "sleep", waits.append)
    fake = FakeClient([_error(openai.InternalServerError, 503)] * 4)
    with pytest.raises(ea.ChatError, match="Gave up after 4"):
        _call(fake, max_retries=4, base_delay=5)
    assert waits == [5, 10, 20]


def test_other_client_errors_are_not_retried():
    fake = FakeClient([_error(openai.PermissionDeniedError, 403)])
    with pytest.raises(ea.ChatError, match="403"):
        _call(fake)
    assert len(fake.requests) == 1


# ---------- the agent loop ----------

def test_agent_calls_a_function_and_answers_from_its_result():
    fake = FakeClient([
        reply(tool_calls=[tool_call("calculate_total_expenses", {"expenses": EXPENSES})]),
        reply("Your total is 20500."),
    ])
    agent = ea.ExpenseAgent(fake)
    assert agent.run("What is my total?") == "Your total is 20500."

    # The second request must carry the assistant's call and the real result.
    second = fake.requests[1]["messages"]
    assert second[-2]["role"] == "assistant" and second[-2]["tool_calls"][0]["id"] == "call_1"
    assert second[-1]["role"] == "tool" and second[-1]["tool_call_id"] == "call_1"
    assert json.loads(second[-1]["content"])["total_expenses"] == 20500.0
    assert agent.last_calls[0]["name"] == "calculate_total_expenses"


def test_agent_runs_several_calls_from_one_reply():
    fake = FakeClient([
        reply(tool_calls=[
            tool_call("calculate_total_expenses", {"expenses": EXPENSES}, "a"),
            tool_call("calculate_savings", {"income": 40000, "total_expenses": 20500}, "b"),
        ]),
        reply("done"),
    ])
    agent = ea.ExpenseAgent(fake)
    agent.run("total and savings")
    tool_messages = [m for m in fake.requests[1]["messages"] if m["role"] == "tool"]
    assert [m["tool_call_id"] for m in tool_messages] == ["a", "b"]
    assert len(agent.last_calls) == 2


def test_agent_survives_a_wrong_function_name_and_bad_numbers():
    fake = FakeClient([
        reply(tool_calls=[tool_call("make_coffee", {})]),
        reply(tool_calls=[tool_call("calculate_savings", {"income": -1, "total_expenses": 5})]),
        reply("I could not calculate that."),
    ])
    agent = ea.ExpenseAgent(fake)
    assert agent.run("hi") == "I could not calculate that."
    assert "Unknown function" in agent.last_calls[0]["result"]["error"]
    assert "negative" in agent.last_calls[1]["result"]["error"]


def test_agent_stops_after_max_steps():
    looping = [reply(tool_calls=[tool_call("calculate_savings", {"income": 1, "total_expenses": 1})])] * 3
    agent = ea.ExpenseAgent(FakeClient(looping), max_steps=3)
    with pytest.raises(ea.ChatError, match="all 3 steps"):
        agent.run("loop")
    assert len(agent.last_calls) == 3


def test_empty_input_never_reaches_the_api():
    fake = FakeClient([])
    for bad in ["", "   ", None, "x" * 2000]:
        with pytest.raises(ea.ChatError):
            ea.ExpenseAgent(fake).run(bad)
    assert fake.requests == []


def test_empty_reply_is_reported_and_not_stored():
    agent = ea.ExpenseAgent(FakeClient([reply("  ")]))
    with pytest.raises(ea.ChatError, match="no text"):
        agent.run("hello")
    assert agent.history == []


def test_agent_remembers_earlier_turns_and_can_reset():
    fake = FakeClient([reply("a1"), reply("a2")])
    agent = ea.ExpenseAgent(fake)
    agent.run("q1")
    agent.run("q2")
    assert [m["role"] for m in fake.requests[1]["messages"]] == ["system", "user", "assistant", "user"]
    agent.reset()
    assert agent.history == []


def test_memory_window_and_zero_window():
    fake = FakeClient([reply("a1"), reply("a2"), reply("a3")])
    agent = ea.ExpenseAgent(fake, max_turns=1)
    for q in ["q1", "q2", "q3"]:
        agent.run(q)
    assert [m["content"] for m in fake.requests[-1]["messages"][1:]] == ["q2", "a2", "q3"]
    fake = FakeClient([reply("a1"), reply("a2")])
    agent = ea.ExpenseAgent(fake, max_turns=0)
    agent.run("q1")
    agent.run("q2")
    assert len(fake.requests[1]["messages"]) == 2


def test_failed_call_is_not_stored():
    agent = ea.ExpenseAgent(FakeClient([_error(openai.AuthenticationError, 401)]))
    with pytest.raises(ea.ChatError):
        agent.run("q1")
    assert agent.history == []


# ---------- a local server that speaks Chat Completions ----------

class MockHandler(BaseHTTPRequestHandler):
    """Plays the model. Picks a function call from keywords, then summarises the result."""

    def log_message(self, *args):
        pass

    def _send(self, status, payload):
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    @staticmethod
    def _message(content=None, calls=()):
        message = {"role": "assistant", "content": content}
        if calls:
            message["tool_calls"] = [
                {"id": f"call_{i}", "type": "function",
                 "function": {"name": n, "arguments": json.dumps(a)}}
                for i, (n, a) in enumerate(calls)]
        return {"id": "x", "object": "chat.completion", "created": 0, "model": "mock",
                "choices": [{"index": 0, "finish_reason": "stop", "message": message}]}

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.headers["Authorization"] != "Bearer test-key":
            return self._send(401, {"error": {"message": "Invalid API Key",
                                              "type": "invalid_request_error", "code": "invalid_api_key"}})
        if body["model"] == "no-such-model":
            return self._send(404, {"error": {"message": "model not found"}})
        messages = body["messages"]
        if "tools" not in body:
            return self._send(200, self._message("Interpretation: your spending looks balanced."))
        if messages[-1]["role"] == "tool":
            results = [m["content"] for m in messages if m["role"] == "tool"]
            return self._send(200, self._message("Results: " + " | ".join(results)))

        text = messages[-1]["content"]
        food = {"rent": 12000, "food": 4500, "travel": 1800, "entertainment": 2200}
        if "mutual fund" in text or text.strip() == "Calculate my savings.":
            return self._send(200, self._message("I can only help with your own spending."))
        if "-40000" in text:
            calls = [("calculate_savings", {"income": -40000, "total_expenses": 5000})]
        elif "abc" in text:
            calls = [("calculate_total_expenses", {"expenses": {"food": "abc", "travel": 500}})]
        elif "budget" in text:
            calls = [("calculate_total_expenses", {"expenses": food}),
                     ("identify_top_expense", {"expenses": food}),
                     ("calculate_savings", {"income": 40000, "total_expenses": 20500}),
                     ("calculate_remaining_budget", {"budget": 25000, "total_spent": 20500})]
        elif "savings" in text:
            calls = [("calculate_total_expenses", {"expenses": {"rent": 9000, "food": 4000, "transport": 2500}}),
                     ("calculate_savings", {"income": 30000, "total_expenses": 15500})]
        else:
            calls = [("calculate_total_expenses", {"expenses": food})]
        self._send(200, self._message(calls=calls))


@pytest.fixture()
def mock_server(monkeypatch):
    server = ThreadingHTTPServer(("127.0.0.1", 0), MockHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setattr(ea, "BASE_URL", f"http://127.0.0.1:{server.server_port}/v1")
    monkeypatch.setattr(ea, "MODEL", "mock-model")
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    yield server
    server.shutdown()


def _real_client(key="test-key"):
    return ea.OpenAI(api_key=key, base_url=ea.BASE_URL, timeout=5.0, max_retries=0)


def test_end_to_end_with_the_real_openai_library(mock_server):
    agent = ea.ExpenseAgent(_real_client())
    text = agent.run("I spent a lot. What is my total spending? budget 25000")
    assert agent.last_calls and "total_expenses" in text
    assert [c["name"] for c in agent.last_calls] == [
        "calculate_total_expenses", "identify_top_expense", "calculate_savings",
        "calculate_remaining_budget"]


def test_end_to_end_invalid_number_comes_back_as_an_error_result(mock_server):
    agent = ea.ExpenseAgent(_real_client())
    text = agent.run("My income is -40000 and I spent 5000 on food. Calculate my savings.")
    assert "cannot be negative" in text


def test_end_to_end_wrong_key_is_reported(mock_server):
    with pytest.raises(ea.ChatError, match="Authentication failed"):
        ea.ExpenseAgent(_real_client("wrong")).run("hello")


def test_end_to_end_wrong_model(mock_server):
    with pytest.raises(ea.ChatError, match="not found"):
        ea.call_model(_real_client(), [{"role": "user", "content": "x"}], model="no-such-model")


# ---------- Semantic Kernel ----------

def test_plugin_registers_all_native_functions():
    kernel = ea.build_kernel(with_llm=False)
    names = {f.name for f in kernel.get_plugin("ExpensePlugin")}
    assert names == set(ea.FUNCTIONS)


def test_kernel_invoke_runs_native_functions_without_a_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    async def go():
        kernel = ea.build_kernel(with_llm=False)
        result = await kernel.invoke(plugin_name="ExpensePlugin",
                                     function_name="calculate_savings",
                                     arguments=ea.KernelArguments(income=40000, total_expenses=20500))
        return result.value

    assert ea.run_async(go())["savings"] == 19500.0


def test_report_with_native_functions_only(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    report = ea.run_async(ea.generate_report(40000, EXPENSES, budget=25000, interpret=False))
    assert "Total spending: 20500" in report and "Biggest category: rent" in report
    assert "remaining 4500" in report and "native functions only" in report


def test_report_rejects_invalid_numbers_with_a_clear_message():
    with pytest.raises(ea.ChatError, match="income cannot be negative"):
        ea.run_async(ea.generate_report(-1, EXPENSES, interpret=False))
    with pytest.raises(ea.ChatError, match="must be a number"):
        ea.run_async(ea.generate_report(100, {"food": "abc"}, interpret=False))


def test_report_adds_the_semantic_function_output(mock_server):
    report = ea.run_async(ea.generate_report(40000, EXPENSES, budget=25000))
    assert "Savings: 19500" in report
    assert "Interpretation: your spending looks balanced." in report


def test_report_keeps_the_numbers_when_the_model_fails(mock_server, monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "wrong-key")
    report = ea.run_async(ea.generate_report(40000, EXPENSES))
    assert "Savings: 19500" in report and "Interpretation unavailable" in report


def test_run_async_works_inside_a_running_loop():
    import asyncio

    async def inner():
        return 42

    async def outer():  # a notebook already has a running loop
        return ea.run_async(inner())

    assert asyncio.run(outer()) == 42


# ---------- credentials ----------

def test_missing_key_gives_a_clear_message(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="GROQ_API_KEY not found"):
        ea.get_api_key("groq")


def test_key_is_read_from_the_environment_and_stripped(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "  abc  ")
    assert ea.get_api_key("groq") == "abc"
