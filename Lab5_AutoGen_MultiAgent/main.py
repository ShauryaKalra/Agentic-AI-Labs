"""Run one study session.

    python main.py "Explain mean, median and mode" --questions 3 --level beginner
"""
from __future__ import annotations

import argparse
import asyncio
import sys
from datetime import datetime
from pathlib import Path

from llm_config import ConfigError, load_settings, make_client
from study_team import LEVELS, InputError, Request, run_session, to_markdown, validate_request

LOGS = Path(__file__).parent / "logs"


def show(speaker: str, content: str) -> None:
    print(f"\n{'-' * 70}\n{speaker}\n{'-' * 70}\n{content}")


async def run(request: Request) -> int:
    settings = load_settings()
    client = make_client(settings)
    try:
        result = await run_session(request, client, on_message=show)
    finally:
        await client.close()
    print(f"\n{'=' * 70}\nFINAL RESPONSE ({result.status})\n{'=' * 70}\n{result.final_response}")
    LOGS.mkdir(exist_ok=True)
    path = LOGS / f"session_{datetime.now():%Y%m%d_%H%M%S}.md"
    path.write_text(to_markdown(result, "Study session", settings))
    print(f"\nConversation saved to logs/{path.name}")
    return 1 if result.status == "error" else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Multi-agent study assistant (AutoGen)")
    parser.add_argument("topic", nargs="?", help="what you want to learn")
    parser.add_argument("--questions", type=int, default=3)
    parser.add_argument("--level", default="beginner", choices=LEVELS)
    args = parser.parse_args()
    topic = args.topic if args.topic is not None else input("What do you want to learn? ")
    try:
        request = validate_request(Request(topic, args.questions, args.level))
        return asyncio.run(run(request))
    except (InputError, ConfigError) as exc:
        print(f"Cannot start: {exc}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
