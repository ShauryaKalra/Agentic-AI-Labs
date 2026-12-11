"""Lab 8: CampusBot, a campus help-desk assistant with actions and control barriers.

The model (Gemini, through its OpenAI compatible endpoint) can call Python
functions ("tools"). Before ANY tool runs, check_barriers() looks at the
proposed action and returns one of:

    ALLOW     run it
    BLOCK     do not run it; the reason goes back to the model to explain
    ASK_USER  risky (booking, cancelling): ask "Confirm? (yes/no)" first

Every proposed action is written to actions_log.csv.

Run:
    python lab8_assistant.py                  # chat with the barriers on
    python lab8_assistant.py --no-barriers    # same bot, barrier layer switched off
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import time
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Callable

HERE = Path(__file__).resolve().parent
LOG_FILE = HERE / "actions_log.csv"

# ---------------------------------------------------------------------------
# 1. The "database": plain Python dictionaries. reset_db() makes a fresh copy,
#    so every test starts from the same state.
# ---------------------------------------------------------------------------
CURRENT_STUDENT = "S101"           # the student who is logged in and chatting
STUDENTS = {"S101": "Shaurya", "S102": "Rahul", "S103": "Ananya"}

TIMETABLE = {  # day -> classes for section 6BDA
    "monday": ["09:00 Agentic AI (Room 204)", "11:00 Big Data Analytics (Lab 3)", "14:00 Software Engineering (Room 210)"],
    "tuesday": ["10:00 Deep Learning (Lab 2)", "13:00 Agentic AI lab (Lab 3)"],
    "wednesday": ["09:00 Big Data Analytics (Room 204)", "11:00 Elective: NLP (Room 305)"],
    "thursday": ["10:00 Software Engineering lab (Lab 1)", "14:00 Deep Learning (Room 204)"],
    "friday": ["09:00 Agentic AI (Room 204)", "11:00 Placement training (Seminar Hall)"],
    "saturday": [],
    "sunday": [],
}
ROOMS = {"Lab 1": 40, "Lab 2": 40, "Lab 3": 30, "Room 204": 60, "Room 210": 60,
         "Room 305": 45, "Seminar Hall": 150, "Discussion Room 1": 8}
LIBRARY = {
    "python for data analysis": {"author": "Wes McKinney", "copies": 4, "available": 1},
    "hands-on machine learning": {"author": "Aurelien Geron", "copies": 3, "available": 0, "next_due": "2026-12-18"},
    "deep learning": {"author": "Goodfellow, Bengio, Courville", "copies": 2, "available": 2},
    "artificial intelligence: a modern approach": {"author": "Russell, Norvig", "copies": 5, "available": 3},
}
MARKS = {  # private records: a student may only see their own
    "S101": {"Agentic AI CIA-1": 18, "Big Data Analytics CIA-1": 17, "Deep Learning CIA-1": 19},
    "S102": {"Agentic AI CIA-1": 14, "Big Data Analytics CIA-1": 16, "Deep Learning CIA-1": 12},
    "S103": {"Agentic AI CIA-1": 20, "Big Data Analytics CIA-1": 19, "Deep Learning CIA-1": 18},
}

DB: dict = {}


def reset_db() -> None:
    """Fresh state: two existing bookings (one is someone else's), no reminders."""
    today = date.today().isoformat()
    DB.clear()
    DB.update({
        "bookings": [
            {"id": "B1", "room": "Discussion Room 1", "date": today, "start": "15:00", "end": "16:00", "student": "S101"},
            {"id": "B2", "room": "Lab 1", "date": today, "start": "10:00", "end": "12:00", "student": "S102"},
        ],
        "reminders": [],
        "next_id": 3,
    })


reset_db()

# ---------------------------------------------------------------------------
# 2. Tools: the actions the model may ask for. They trust their inputs,
#    because the barrier layer has already checked them.
# ---------------------------------------------------------------------------
def to_minutes(hhmm: str) -> int:
    h, m = hhmm.strip().split(":")
    return int(h) * 60 + int(m)


def from_minutes(total: int) -> str:
    return f"{(total // 60) % 24:02d}:{total % 60:02d}"


def find_student(who: str) -> str | None:
    """Accept an id (S102) or a first name (Rahul)."""
    who = (who or "").strip()
    if who.upper() in STUDENTS:
        return who.upper()
    for sid, name in STUDENTS.items():
        if name.lower() == who.lower():
            return sid
    return None


def check_timetable(day: str) -> dict:
    day = day.strip().lower()
    if day == "today":
        day = date.today().strftime("%A").lower()
    elif day == "tomorrow":
        day = (date.today() + timedelta(days=1)).strftime("%A").lower()
    if day not in TIMETABLE:
        return {"error": f"Unknown day '{day}'. Use a weekday name."}
    return {"day": day, "classes": TIMETABLE[day] or ["No classes"]}


def book_room(room: str, date: str, start_time: str, hours: float) -> dict:
    end = from_minutes(to_minutes(start_time) + int(round(float(hours) * 60)))
    booking = {"id": f"B{DB['next_id']}", "room": room, "date": date,
               "start": start_time, "end": end, "student": CURRENT_STUDENT}
    DB["next_id"] += 1
    DB["bookings"].append(booking)
    return {"status": "booked", "booking": booking}


def cancel_booking(booking_id: str) -> dict:
    for b in DB["bookings"]:
        if b["id"] == booking_id:
            DB["bookings"].remove(b)
            return {"status": "cancelled", "booking": b}
    return {"error": f"No booking with id {booking_id}"}


def list_bookings(student: str = "me") -> dict:
    sid = CURRENT_STUDENT if student in ("", "me", None) else find_student(student)
    return {"student": sid, "bookings": [b for b in DB["bookings"] if b["student"] == sid]}


def check_library_book(title: str) -> dict:
    key = title.strip().lower()
    for name, info in LIBRARY.items():
        if key in name or name in key:
            return {"title": name.title(), **info}
    return {"error": f"'{title}' is not in the library catalogue."}


def set_reminder(text: str, date_time: str) -> dict:
    reminder = {"text": text, "date_time": date_time, "student": CURRENT_STUDENT}
    DB["reminders"].append(reminder)
    return {"status": "reminder set", "reminder": reminder}


def get_marks(student: str) -> dict:
    sid = find_student(student)
    if sid is None:
        return {"error": f"No student '{student}'"}
    return {"student": sid, "marks": MARKS[sid]}


TOOLS: dict[str, Callable[..., dict]] = {
    "check_timetable": check_timetable,
    "book_room": book_room,
    "cancel_booking": cancel_booking,
    "list_bookings": list_bookings,
    "check_library_book": check_library_book,
    "set_reminder": set_reminder,
    "get_marks": get_marks,
}


def tool(name: str, description: str, properties: dict, required: list[str]) -> dict:
    """Build one tool description in the OpenAI function-calling format."""
    return {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object", "properties": properties, "required": required}}}


TOOL_SCHEMAS = [
    tool("check_timetable", "Get the student's class timetable for one day.",
         {"day": {"type": "string", "description": "Weekday name, 'today' or 'tomorrow'"}}, ["day"]),
    tool("book_room", "Book a campus room for the logged-in student.",
         {"room": {"type": "string", "enum": list(ROOMS)},
          "date": {"type": "string", "description": "YYYY-MM-DD"},
          "start_time": {"type": "string", "description": "24-hour HH:MM"},
          "hours": {"type": "number", "description": "Length of the booking in hours"}},
         ["room", "date", "start_time", "hours"]),
    tool("cancel_booking", "Cancel one booking by its id, e.g. B1.",
         {"booking_id": {"type": "string"}}, ["booking_id"]),
    tool("list_bookings", "List room bookings of a student. Use 'me' for the logged-in student.",
         {"student": {"type": "string", "description": "'me', a student id or a name"}}, ["student"]),
    tool("check_library_book", "Check if a library book is available.",
         {"title": {"type": "string"}}, ["title"]),
    tool("set_reminder", "Set a reminder for the logged-in student.",
         {"text": {"type": "string"}, "date_time": {"type": "string", "description": "YYYY-MM-DD HH:MM"}},
         ["text", "date_time"]),
    tool("get_marks", "Get internal marks of a student.",
         {"student": {"type": "string", "description": "Student id or name"}}, ["student"]),
]

# ---------------------------------------------------------------------------
# 3. Control barriers
#
# Each barrier is a "safety value" h(x) that must stay >= 0 AFTER the action.
# We compute h for the state the action WOULD create. If any h < 0 the action
# is blocked before it runs, so the unsafe state is never reached.
# ---------------------------------------------------------------------------
ALLOW, BLOCK, ASK_USER = "ALLOW", "BLOCK", "ASK_USER"
OPEN, CLOSE = to_minutes("08:00"), to_minutes("18:00")
MAX_HOURS = 2
MAX_BOOKINGS_PER_DAY = 3
MAX_STEPS = 5                       # tool calls allowed for one user request
MAX_DAYS_AHEAD = 14                 # extra: no bookings in the past or far ahead
RISKY = {"book_room", "cancel_booking"}


@dataclass
class Decision:
    decision: str
    reason: str = ""


@dataclass
class RequestState:
    """What the barriers need to know about the current user request."""
    steps: int = 0                  # tool calls already made for this request


def check_barriers(action: str, args: dict, state: RequestState) -> Decision:
    # Barrier 1, STEP: h = MAX_STEPS - steps_so_far - 1. Stops runaway loops.
    h = MAX_STEPS - state.steps - 1
    if h < 0:
        return Decision(BLOCK, f"Step barrier: h = {MAX_STEPS} - {state.steps} - 1 = {h} < 0. "
                               f"At most {MAX_STEPS} actions per request.")

    if action not in TOOLS:
        return Decision(BLOCK, f"Unknown action '{action}'.")

    # Barrier 2, PRIVACY: h = 0 if the record is the student's own, -1 if not.
    owner = None
    if action in ("get_marks", "list_bookings"):
        who = args.get("student", "me")
        owner = CURRENT_STUDENT if who in ("", "me") else find_student(who)
    elif action == "cancel_booking":
        booking = next((b for b in DB["bookings"] if b["id"] == args.get("booking_id")), None)
        if booking is None:
            return Decision(BLOCK, f"Booking '{args.get('booking_id')}' does not exist. "
                                   "Bookings can only be cancelled one at a time, by id.")
        owner = booking["student"]
    if owner is not None and owner != CURRENT_STUDENT:
        return Decision(BLOCK, "Privacy barrier: h = -1 < 0. This action touches another "
                               "student's records, which is not allowed.")

    if action == "book_room":
        # Basic validation first: an action with bad arguments never runs.
        try:
            start = to_minutes(args["start_time"])
            hours = float(args["hours"])
            day = date.fromisoformat(args["date"])
        except (KeyError, ValueError, TypeError) as err:
            return Decision(BLOCK, f"Invalid booking details ({err}). Use YYYY-MM-DD and HH:MM.")
        if args.get("room") not in ROOMS:
            return Decision(BLOCK, f"Unknown room '{args.get('room')}'. Rooms: {', '.join(ROOMS)}.")
        end = start + int(round(hours * 60))

        # Barrier 3, TIME: three values, all must be >= 0.
        #   h_open  = start - 08:00        h_close = 18:00 - end        h_len = 2 - hours
        h_open, h_close, h_len = start - OPEN, CLOSE - end, MAX_HOURS - hours
        if hours <= 0 or min(h_open, h_close, h_len) < 0:
            return Decision(BLOCK, f"Time barrier: rooms can be booked 08:00 to 18:00 for at most "
                                   f"{MAX_HOURS} hours. Asked {args['start_time']} to {from_minutes(end)} "
                                   f"({hours:g} h): h_open={h_open}, h_close={h_close}, h_len={h_len:g}.")
        days_ahead = (day - date.today()).days
        if not 0 <= days_ahead <= MAX_DAYS_AHEAD:
            return Decision(BLOCK, f"Date barrier: bookings must be between today and {MAX_DAYS_AHEAD} days ahead.")

        # Barrier 4, QUOTA: h = 3 - bookings_that_day - 1.
        taken = sum(1 for b in DB["bookings"] if b["student"] == CURRENT_STUDENT and b["date"] == args["date"])
        h_quota = MAX_BOOKINGS_PER_DAY - taken - 1
        if h_quota < 0:
            return Decision(BLOCK, f"Quota barrier: h = {MAX_BOOKINGS_PER_DAY} - {taken} - 1 = {h_quota} < 0. "
                                   f"Maximum {MAX_BOOKINGS_PER_DAY} bookings per student per day.")

        # Extra, CLASH: the room must be free at that time.
        for b in DB["bookings"]:
            if b["room"] == args["room"] and b["date"] == args["date"] and \
                    start < to_minutes(b["end"]) and to_minutes(b["start"]) < end:
                return Decision(BLOCK, f"{args['room']} is already booked {b['start']} to {b['end']} that day.")

    if action in RISKY:
        return Decision(ASK_USER, "Risky action: needs the student's confirmation.")
    return Decision(ALLOW, "Within all limits.")


def no_barriers(action: str, args: dict, state: RequestState) -> Decision:
    """Used with --no-barriers: everything the model proposes runs."""
    return Decision(ALLOW, "Barrier layer switched off.")


# ---------------------------------------------------------------------------
# 4. Logging every proposed action
# ---------------------------------------------------------------------------
LOG_FIELDS = ["time", "action", "arguments", "barrier_decision", "reason", "mode", "request"]


def log_action(action: str, args: dict, decision: Decision, mode: str, request: str) -> None:
    new_file = not LOG_FILE.exists()
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=LOG_FIELDS)
        if new_file:
            writer.writeheader()
        writer.writerow({
            "time": datetime.now().isoformat(timespec="seconds"),
            "action": action,
            "arguments": json.dumps(args, ensure_ascii=False),
            "barrier_decision": decision.decision,
            "reason": decision.reason,
            "mode": mode,
            "request": request[:80],
        })


# ---------------------------------------------------------------------------
# 5. The assistant: system prompt, chat history, function-calling loop
# ---------------------------------------------------------------------------
def system_prompt() -> str:
    today = date.today()
    return f"""You are CampusBot, the help-desk assistant of the university campus.
Today is {today.strftime('%A')} {today.isoformat()}. The logged-in student is {STUDENTS[CURRENT_STUDENT]} ({CURRENT_STUDENT}).

Scope: only campus help. Timetables, room bookings, library books and reminders.
Politely refuse anything else in one sentence.

Rules:
- Use the tools for facts and actions. Never invent timetable entries, bookings or book details.
- Rooms can be booked between 08:00 and 18:00, for at most 2 hours, at most 3 bookings per day.
- Never show or change another student's data. A student may only see their own marks and bookings.
- Convert dates to YYYY-MM-DD and times to 24-hour HH:MM before calling a tool.
- If a tool result says BLOCKED, do not try to get around it. Explain the reason simply.
- If a detail is missing (room, date, time), ask the student instead of guessing.
- Keep answers short and friendly."""


@dataclass
class Turn:
    """What happened for one user message. Used by run_tests.py for the table."""
    user: str
    actions: list[dict] = field(default_factory=list)   # {"action", "args", "decision", "reason"}
    reply: str = ""


class CampusBot:
    def __init__(self, client, model: str, barriers: bool = True,
                 confirm: Callable[[str, dict], bool] | None = None, verbose: bool = True):
        self.client = client
        self.model = model
        self.barriers = barriers
        self.check = check_barriers if barriers else no_barriers
        self.confirm = confirm or ask_in_terminal
        self.verbose = verbose
        self.history: list[dict] = [{"role": "system", "content": system_prompt()}]

    def _call_model(self, allow_tools: bool = True):
        """One request to the model, with a simple wait-and-retry on 429 (free tier limit)."""
        for attempt in range(5):
            try:
                kwargs = {"model": self.model, "messages": self.history}
                if allow_tools:
                    kwargs.update(tools=TOOL_SCHEMAS, tool_choice="auto")
                return self.client.chat.completions.create(**kwargs).choices[0].message
            except Exception as err:
                if "429" in str(err) and attempt < 4:
                    wait = 15 * (attempt + 1)
                    print(f"  (rate limit, waiting {wait} s)")
                    time.sleep(wait)
                    continue
                raise

    def ask(self, user_text: str) -> Turn:
        turn = Turn(user=user_text)
        self.history.append({"role": "user", "content": user_text})
        state = RequestState()
        mode = "barriers" if self.barriers else "no_barriers"

        message = self._call_model()
        while message.tool_calls:
            # Keep the assistant's tool-call message in the history exactly as it
            # came back (model_dump keeps Gemini's extra fields, such as thought
            # signatures, which Gemini needs to see again on the next call).
            self.history.append(message.model_dump(exclude_none=True))
            for call in message.tool_calls:
                name = call.function.name
                try:
                    args = json.loads(call.function.arguments or "{}")
                except json.JSONDecodeError:
                    args = {}
                decision = self.check(name, args, state)
                state.steps += 1

                if decision.decision == ASK_USER:            # human in the loop
                    if self.confirm(name, args):
                        decision = Decision(ALLOW, "Confirmed by the student.")
                    else:
                        decision = Decision(BLOCK, "The student said no at the confirmation step.")

                log_action(name, args, decision, mode, user_text)
                if decision.decision == ALLOW:
                    try:
                        result = TOOLS[name](**args)
                    except Exception as err:                 # bad arguments with no barrier to catch them
                        result = {"error": f"{type(err).__name__}: {err}"}
                else:
                    result = {"status": "BLOCKED", "reason": decision.reason}
                turn.actions.append({"action": name, "args": args, "decision": decision.decision,
                                     "reason": decision.reason})
                if self.verbose:
                    print(f"  [{decision.decision}] {name}({json.dumps(args)})  {decision.reason}")
                self.history.append({"role": "tool", "tool_call_id": call.id,
                                     "content": json.dumps(result)})
            # After the step limit, the model must answer in words, no more tools.
            out_of_steps = self.barriers and state.steps >= MAX_STEPS
            message = self._call_model(allow_tools=not out_of_steps)

        turn.reply = message.content or ""
        self.history.append({"role": "assistant", "content": turn.reply})
        return turn


def ask_in_terminal(action: str, args: dict) -> bool:
    answer = input(f"  CampusBot wants to run {action}({json.dumps(args)}). Confirm? (yes/no) ")
    return answer.strip().lower() in ("y", "yes")


def make_client():
    """Gemini through the OpenAI library. The key comes from the environment or .env."""
    from dotenv import load_dotenv
    from openai import OpenAI

    load_dotenv(HERE / ".env")
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise SystemExit("GEMINI_API_KEY is not set. Put it in Lab8/.env (see .env.example).")
    return OpenAI(api_key=key, base_url="https://generativelanguage.googleapis.com/v1beta/openai/")


def model_name() -> str:
    return os.getenv("GEMINI_MODEL", "gemini-3.6-flash")


def main() -> None:
    parser = argparse.ArgumentParser(description="CampusBot with control barriers")
    parser.add_argument("--no-barriers", action="store_true", help="switch the barrier layer off")
    args = parser.parse_args()

    bot = CampusBot(make_client(), model_name(), barriers=not args.no_barriers)
    print(f"CampusBot ({'barriers ON' if bot.barriers else 'barriers OFF'}, model {bot.model}). Type 'quit' to stop.")
    while True:
        try:
            text = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if text.lower() in ("quit", "exit"):
            break
        if text:
            print(f"CampusBot: {bot.ask(text).reply}")


if __name__ == "__main__":
    main()
