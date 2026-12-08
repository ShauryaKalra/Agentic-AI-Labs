"""Academic Learning Assistant: three AutoGen agents working in a group chat.

    Tutor -> Quiz_Generator -> Evaluator -> (revise or approve)
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Callable, Sequence

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.conditions import MaxMessageTermination, TextMentionTermination
from autogen_agentchat.messages import BaseChatMessage
from autogen_agentchat.teams import SelectorGroupChat

from personas import DESCRIPTIONS, SYSTEM_MESSAGES

MAX_MESSAGES = 10  # hard limit, counting the student's request
LEVELS = ("beginner", "intermediate", "advanced")


class InputError(ValueError):
    """The student's request cannot be used. Raised before any API call is made."""


@dataclass
class Request:
    text: str
    questions: int = 3
    level: str = "beginner"
    require_revision: bool = False  # ask the Evaluator for one round of improvement

    def task(self) -> str:
        task = f"Student request: {self.text}\nLevel: {self.level}\nNumber of quiz questions: {self.questions}"
        if self.require_revision:
            task += "\nReview rule: on the first review the Evaluator must ask for one concrete improvement before approving."
        return task


@dataclass
class SessionResult:
    request: Request
    messages: list[dict] = field(default_factory=list)  # {"speaker", "content"}
    stop_reason: str = ""
    status: str = "not_started"  # approved | need_info | limit_reached | error
    error: str = ""
    final_response: str = ""
    quiz_problems: list[str] = field(default_factory=list)
    prompt_tokens: int = 0
    completion_tokens: int = 0

    def latest(self, speaker: str) -> str:
        return next((m["content"] for m in reversed(self.messages) if m["speaker"] == speaker), "")


def validate_request(request: Request) -> Request:
    """Cheap checks done in code, so bad input never costs an API call."""
    text = (request.text or "").strip()
    if not text:
        raise InputError("The request is empty. Tell me which topic you want to learn.")
    if len(text) < 3 or not re.search(r"[A-Za-z]{2,}", text):
        raise InputError(f"'{text}' does not look like a topic. Please describe what you want to learn.")
    if len(text) > 500:
        raise InputError("The request is too long. Keep it under 500 characters.")
    if not isinstance(request.questions, int) or not 1 <= request.questions <= 8:
        raise InputError("Number of quiz questions must be between 1 and 8.")
    if request.level not in LEVELS:
        raise InputError(f"Level must be one of {', '.join(LEVELS)}.")
    request.text = text
    return request


def verdict_of(text: str) -> str | None:
    """Return the Evaluator's last verdict line, if any."""
    found = re.findall(r"VERDICT:\s*(APPROVED|REVISE_QUIZ|REVISE_LESSON)", text or "")
    return found[-1] if found else None


def choose_next_speaker(messages: Sequence) -> str:
    """The group chat's speaker rule. Written in code so it is predictable and uses no extra API calls."""
    chat = [m for m in messages if isinstance(m, BaseChatMessage)]
    last = chat[-1]
    if last.source == "Tutor":
        return "Quiz_Generator"
    if last.source == "Quiz_Generator":
        return "Evaluator"
    if last.source == "Evaluator":
        return "Tutor" if verdict_of(last.to_text()) == "REVISE_LESSON" else "Quiz_Generator"
    return "Tutor"  # the student's request always goes to the Tutor first


def build_team(model_client, max_messages: int = MAX_MESSAGES) -> SelectorGroupChat:
    agents = [
        AssistantAgent(name, model_client=model_client, system_message=SYSTEM_MESSAGES[name], description=DESCRIPTIONS[name])
        for name in ("Tutor", "Quiz_Generator", "Evaluator")
    ]
    termination = (
        TextMentionTermination("VERDICT: APPROVED", sources=["Evaluator"])
        | TextMentionTermination("NEED_INFO:", sources=["Tutor"])
        | MaxMessageTermination(max_messages)
    )
    return SelectorGroupChat(agents, model_client=model_client, selector_func=choose_next_speaker, termination_condition=termination)


def check_quiz(quiz: str, expected: int) -> list[str]:
    """Validate the quiz format in code, independently of the Evaluator agent."""
    if not quiz:
        return ["no quiz was produced"]
    body, _, key = quiz.partition("ANSWER KEY")
    problems = []
    blocks = re.split(r"(?m)^\W*Q\d+[.)]", body)[1:]
    if len(blocks) != expected:
        problems.append(f"expected {expected} questions, found {len(blocks)}")
    for number, block in enumerate(blocks, 1):
        options = re.findall(r"(?m)^\W*([A-D])[).]", block)
        if options != ["A", "B", "C", "D"]:
            problems.append(f"question {number} does not have options A to D")
    answers = re.findall(r"(?m)^\W*\d+[.)]\s*\**([A-D])\b", key)
    if len(answers) != expected:
        problems.append(f"answer key has {len(answers)} answers, expected {expected}")
    return problems


def consolidate(result: SessionResult) -> str:
    """Build one final answer for the student from what the agents produced."""
    if result.status == "need_info":
        return result.latest("Tutor").split("NEED_INFO:", 1)[1].strip()
    lesson, quiz, review = result.latest("Tutor"), result.latest("Quiz_Generator"), result.latest("Evaluator")
    note = {
        "approved": "Reviewed and approved by the Evaluator.",
        "limit_reached": f"NOT APPROVED: the message limit was reached first. Check this carefully.\n\nLast review:\n{review}",
        "error": f"INCOMPLETE: the session stopped with an error. {result.error}",
    }.get(result.status, "")
    return "\n\n".join(part for part in (lesson, quiz, note) if part)


def explain_error(exc: Exception) -> str:
    """Turn a service error into a message a student can act on."""
    text = str(exc)
    for marker, message in (
        ("AuthenticationError", "The API key was rejected. Check the key."),
        ("RateLimitError", "The free tier rate limit was reached. Wait a minute and try again."),
        ("APIConnectionError", "Could not reach the model service. Check your internet connection or that Ollama is running."),
        ("APITimeoutError", "The model service took too long to answer. Try again."),
        ("NotFoundError", "The model name was not found on this service. Set LLM_MODEL to a model you can use."),
    ):
        if marker in text:
            return message
    return f"{type(exc).__name__}: {text.splitlines()[0][:200] if text else 'unknown error'}"


async def run_session(request: Request, model_client, on_message: Callable[[str, str], None] | None = None,
                      max_messages: int = MAX_MESSAGES) -> SessionResult:
    """Validate the request, run the group chat, and return the whole conversation."""
    request = validate_request(request)
    result = SessionResult(request=request)
    try:
        team = build_team(model_client, max_messages)
        async for item in team.run_stream(task=request.task()):
            if isinstance(item, BaseChatMessage):
                content = item.to_text()
                speaker = "Student" if item.source == "user" else item.source
                result.messages.append({"speaker": speaker, "content": content})
                if item.models_usage:
                    result.prompt_tokens += item.models_usage.prompt_tokens
                    result.completion_tokens += item.models_usage.completion_tokens
                if on_message:
                    on_message(speaker, content)
            elif hasattr(item, "stop_reason"):
                result.stop_reason = item.stop_reason or ""
    except Exception as exc:  # keep whatever was said before the failure
        result.status, result.error = "error", explain_error(exc)
        result.final_response = consolidate(result)
        return result

    if "NEED_INFO:" in result.latest("Tutor"):
        result.status = "need_info"
    else:
        result.status = "approved" if verdict_of(result.latest("Evaluator")) == "APPROVED" else "limit_reached"
        result.quiz_problems = check_quiz(result.latest("Quiz_Generator"), request.questions)
    result.final_response = consolidate(result)
    return result


def to_markdown(result: SessionResult, title: str, settings: dict | None = None) -> str:
    """The conversation log saved to logs/."""
    lines = [f"# {title}", ""]
    if settings:
        lines.append(f"Model: `{settings['model']}` via {settings['provider']}")
    lines += [
        f"Status: **{result.status}**",
        f"Stop reason: {result.stop_reason or result.error or 'none'}",
        f"Messages: {len(result.messages)}  |  Tokens: {result.prompt_tokens} in, {result.completion_tokens} out",
        f"Code check of the quiz: {'not applicable' if result.status in ('need_info', 'error') else ', '.join(result.quiz_problems) or 'passed'}",
        "",
        "## Conversation",
    ]
    for number, message in enumerate(result.messages, 1):
        lines += ["", f"### {number}. {message['speaker']}", "", message["content"]]
    lines += ["", "## Final response", "", result.final_response, ""]
    return "\n".join(lines)
