"""Run the five required test scenarios against the real model and save the logs.

    python run_scenarios.py          # all five
    python run_scenarios.py 3        # only test 3
"""
from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

from llm_config import ConfigError, load_settings, make_client
from study_team import InputError, Request, run_session, to_markdown

LOGS = Path(__file__).parent / "logs"

SCENARIOS = {
    1: ("Simple task requiring agent collaboration",
        [Request("Explain mean, median and mode", questions=3)], {}),
    2: ("Complex task requiring multiple agent interactions",
        [Request("Teach me how a confusion matrix works and how to get precision, recall and F1 score from it, with numbers",
                 questions=5, level="intermediate")], {}),
    3: ("Task requiring feedback and response refinement",
        [Request("Explain what a p-value means and the common mistakes people make about it",
                 questions=4, level="intermediate", require_revision=True)], {}),
    4: ("Invalid or incomplete user input",
        [Request(""), Request("12345 ??"), Request("Python lists", questions=50), Request("help me study for tomorrow")], {}),
    5: ("Conversation termination and final response generation",
        [Request("Explain recursion with an example", questions=2, require_revision=True)], {"max_messages": 4}),
}


async def main(chosen: list[int]) -> int:
    settings = load_settings()
    client = make_client(settings)
    LOGS.mkdir(exist_ok=True)
    summary_path = LOGS / "summary.json"
    summary = json.loads(summary_path.read_text()) if summary_path.exists() else {}
    try:
        for number in chosen:
            title, requests, options = SCENARIOS[number]
            sections, rows = [], []
            for index, request in enumerate(requests, 1):
                label = f"Test {number}" + (f", input {index}" if len(requests) > 1 else "") + f": {title}"
                shown = request.text or "(empty)"
                print(f"\n=== {label} | request: {shown!r}")
                try:
                    result = await run_session(request, client, on_message=lambda s, c: print(f"  {s}: {len(c)} characters"), **options)
                except InputError as exc:
                    print(f"  rejected before any API call: {exc}")
                    sections.append(f"# {label}\n\nRequest: `{shown}` (questions={request.questions})\n\nRejected by input validation before any API call:\n\n> {exc}\n")
                    rows.append({"request": shown, "status": "rejected", "messages": 0, "speakers": [], "note": str(exc)})
                    continue
                print(f"  -> {result.status}; {result.stop_reason or result.error}")
                sections.append(to_markdown(result, label, settings))
                rows.append({
                    "request": shown, "status": result.status, "messages": len(result.messages),
                    "speakers": [m["speaker"] for m in result.messages],
                    "note": result.stop_reason or result.error,
                    "quiz_check": result.quiz_problems,
                    "tokens": [result.prompt_tokens, result.completion_tokens],
                })
            (LOGS / f"test_{number}.md").write_text("\n\n---\n\n".join(sections))
            summary[str(number)] = {"title": title, "model": settings["model"], "provider": settings["provider"], "runs": rows}
    finally:
        await client.close()
    summary_path.write_text(json.dumps(dict(sorted(summary.items())), indent=1) + "\n")
    print("\nLogs saved in logs/")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(asyncio.run(main([int(a) for a in sys.argv[1:]] or sorted(SCENARIOS))))
    except ConfigError as exc:
        print(f"Cannot start: {exc}")
        sys.exit(2)
