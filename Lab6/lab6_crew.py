"""Lab 6: a CrewAI placement preparation crew for Riya.

Three role-based agents read a Data Analyst job post and build a 2-week plan:

    Job Market Analyst  ->  Skill Gap Advisor  ->  Study Plan Coach
    (top 5 skills)          (gaps by priority)     (day-wise plan, saved to a file)

The same tasks run twice:
    1. Process.sequential   : tasks run in the order listed, each with a fixed agent.
    2. Process.hierarchical : a Placement Officer (manager) decides which agent
                              does each task and reviews the result.

Model: Groq (openai/gpt-oss-120b) when GROQ_API_KEY is set, for example in
Colab; otherwise llama3.2 running locally in Ollama, with no key needed.

Run (with GROQ_API_KEY set, or with Ollama running and `ollama pull llama3.2` done once):
    python lab6_crew.py                    # sequential, then hierarchical
    python lab6_crew.py --process sequential
    python lab6_crew.py --process hierarchical
"""
from __future__ import annotations

import argparse
import getpass
import json
import os
import platform
import time
from datetime import datetime
from pathlib import Path

# CrewAI can ask, after a run, whether you want to see traces online. That
# question would block the script, so tracing is switched off before import.
os.environ.setdefault("CREWAI_TRACING_ENABLED", "false")
os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")

from crewai import LLM, Agent, Crew, Process, Task  # noqa: E402  (import after the env vars)

HERE = Path(__file__).resolve().parent
# CrewAI only accepts a RELATIVE output_file path (it strips a leading "/"),
# so all output paths are relative and main() runs from this folder.
OUTPUTS = Path("outputs")

# ---------------------------------------------------------------------------
# Inputs. These go into the task descriptions through the {job_post} and
# {profile} placeholders when crew.kickoff(inputs=...) is called.
# ---------------------------------------------------------------------------
JOB_POST = """\
Data Analyst (Graduate), Bengaluru, hybrid.
We are looking for a graduate Data Analyst to join our business insights team.
Responsibilities: write SQL queries to pull and join data from our sales database;
clean and analyse data in Python (pandas); build dashboards in Power BI or Tableau;
track KPIs and explain trends to business teams; run simple A/B test analysis.
Requirements: strong SQL (joins, GROUP BY, window functions); Python with pandas;
one BI tool (Power BI or Tableau); basic statistics (mean, variance, hypothesis
testing); advanced Excel (pivot tables, XLOOKUP); clear written and spoken
communication. Nice to have: Git, a portfolio of 2 to 3 data projects."""

PROFILE = """\
Riya, final-year B.Sc. student. Knows Python basics (loops, functions, lists),
SQL basics (SELECT, WHERE, simple joins) and Excel (formulas, basic charts).
Has not used pandas, Power BI, Tableau or window functions. No portfolio yet.
Can study about 4 hours a day for the next 2 weeks."""


def wait_out_groq_rate_limits(max_tries: int = 8) -> None:
    """Groq's free tier allows 8,000 tokens a minute on gpt-oss-120b, and the manager
    run sends long prompts. When Groq answers "rate limit reached, try again in Xs",
    wait that long and send the same request again instead of failing the whole crew.
    CrewAI calls litellm.completion through the module, so wrapping it here is enough."""
    import re
    import time
    import litellm

    if getattr(litellm.completion, "_waits_out_rate_limits", False):
        return
    original = litellm.completion

    def completion(*args, **kwargs):
        for attempt in range(1, max_tries + 1):
            try:
                return original(*args, **kwargs)
            except litellm.RateLimitError as err:
                if attempt == max_tries or "too large" in str(err).lower():
                    raise  # a request bigger than the whole minute's budget never fits
                found = re.search(r"try again in ([0-9.]+)s", str(err))
                wait = float(found.group(1)) + 2 if found else 20.0
                print(f"[rate limit] Groq asked to wait, sleeping {wait:.0f} s (try {attempt} of {max_tries})")
                time.sleep(wait)

    completion._waits_out_rate_limits = True
    litellm.completion = completion


def make_llm() -> LLM:
    """Groq if GROQ_API_KEY is set (works in Colab), otherwise llama3.2 in local Ollama.

    GROQ_MODEL picks the Groq model (default openai/gpt-oss-120b).
    OLLAMA_MODEL picks the local model if you pulled another one.
    """
    if os.getenv("GROQ_API_KEY"):
        wait_out_groq_rate_limits()
        model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
        # A cap on each answer, and low reasoning, keep every request well under the
        # free tier's 8,000 tokens a minute (Groq counts the cap as part of the request).
        return LLM(
            model=f"groq/{model}",
            api_key=os.environ["GROQ_API_KEY"],
            temperature=0.3,
            max_tokens=int(os.getenv("GROQ_MAX_TOKENS", "2500")),
            reasoning_effort="low",
        )
    model = os.getenv("OLLAMA_MODEL", "llama3.2")
    # temperature 0.3: mostly steady answers, still a little variety in wording
    return LLM(model=f"ollama/{model}", base_url="http://localhost:11434", temperature=0.3)


# ---------------------------------------------------------------------------
# Observability: two callbacks
# ---------------------------------------------------------------------------
EVENTS: list[str] = []  # everything the callbacks print, also saved to outputs/


def stamp() -> str:
    return datetime.now().strftime("%H:%M:%S")


def record(line: str) -> None:
    line = f"[{stamp()}] {line}"
    print(line, flush=True)
    EVENTS.append(line)


def make_step_logger(role: str):
    """Return a step_callback for ONE agent, so every printed step says which
    agent took it. In CrewAI 1.x this fires on steps that use a tool. The workers
    have no tools, so in practice it shows the Placement Officer's delegation
    steps in the hierarchical run, which is exactly where delegation is visible."""

    def on_step(step) -> None:
        kind = type(step).__name__                       # e.g. AgentAction, AgentFinish, ToolResult
        tool = getattr(step, "tool", None)               # set when the agent used a tool (delegation)
        detail = f" using tool '{tool}'" if tool else ""
        record(f"STEP  {role} finished a step ({kind}){detail}")

    return on_step


def on_task_done(output) -> None:
    """task_callback: CrewAI calls this when any task finishes."""
    name = output.name or output.description[:45].replace("\n", " ")
    words = len((output.raw or "").split())
    record(f"TASK  '{name}' finished by {output.agent} ({words} words)")


# ---------------------------------------------------------------------------
# Task 1: three role-based agents (plus the manager for Task 4)
# ---------------------------------------------------------------------------
def build_agents(llm: LLM) -> dict[str, Agent]:
    analyst = Agent(
        role="Job Market Analyst",
        goal="Pick out the 5 skills that matter most for the job in the posting, in order of importance.",
        backstory=(
            "You have screened thousands of entry-level analytics job posts for a campus "
            "placement cell. You can tell a must-have skill from a nice-to-have, and you "
            "only report what the posting actually asks for."
        ),
        llm=llm,
        allow_delegation=False,  # the brief: workers do their own task, no handing off
        verbose=True,            # print the agent's reasoning while it works
        max_iter=3,              # a small local model can loop; three tries is enough
        step_callback=make_step_logger("Job Market Analyst"),
    )
    advisor = Agent(
        role="Skill Gap Advisor",
        goal="Compare the required skills with the student's profile and rank the gaps by priority.",
        backstory=(
            "You are a career mentor who has helped many final-year students move into data "
            "roles. You are honest about what is missing and practical about what to fix first."
        ),
        llm=llm,
        allow_delegation=False,
        verbose=True,
        max_iter=3,
        step_callback=make_step_logger("Skill Gap Advisor"),
    )
    coach = Agent(
        role="Study Plan Coach",
        goal="Turn the skill gaps into a realistic day-by-day 14-day study plan.",
        backstory=(
            "You design short, focused study plans for students with limited time. Every day "
            "in your plans has one clear topic, a free resource type and a small practice task."
        ),
        llm=llm,
        allow_delegation=False,
        verbose=True,
        max_iter=3,
        step_callback=make_step_logger("Study Plan Coach"),
    )
    # Task 4: the manager. CrewAI sets allow_delegation=True on a manager itself.
    # A manager must not have tools of its own; it only gets CrewAI's delegation tools.
    officer = Agent(
        role="Placement Officer",
        goal="Get a correct, complete 2-week placement plan for the student by giving each task to the right team member and checking their work.",
        backstory=(
            "You run the university placement cell. You know what each member of your team is "
            "good at, you hand out work clearly, and you send back anything that is incomplete. "
            "You never write a task's answer yourself: for every task you use the 'Delegate work "
            "to coworker' tool to give it to the Job Market Analyst, the Skill Gap Advisor or the "
            "Study Plan Coach, pass them all the context they need, and then check what they return."
        ),
        llm=llm,
        allow_delegation=True,
        verbose=True,
        max_iter=5,
        step_callback=make_step_logger("Placement Officer"),
    )
    return {"analyst": analyst, "advisor": advisor, "coach": coach, "officer": officer}


# ---------------------------------------------------------------------------
# Task 2: one task per agent, chained with `context`
# ---------------------------------------------------------------------------
def build_tasks(agents: dict[str, Agent], plan_file: str, assign_agents: bool = True) -> list[Task]:
    """assign_agents=False is used for the hierarchical run: the tasks have no
    fixed agent, so the manager has to choose who does each one."""

    def who(key: str):
        return agents[key] if assign_agents else None

    skills_task = Task(
        name="Extract top skills",
        description=(
            "Read this job post:\n{job_post}\n\n"
            "List the 5 most important skills for this job, most important first. "
            "For each skill give one line saying where the post asks for it."
        ),
        expected_output="A numbered list of exactly 5 skills, each with a one-line reason taken from the job post.",
        agent=who("analyst"),
    )
    gap_task = Task(
        name="Find skill gaps",
        description=(
            "You have the top 5 skills for the job (in your context). Compare them with "
            "this student profile:\n{profile}\n\n"
            "For each skill say: already has it, partly has it, or missing. Then list the gaps "
            "by priority (High, Medium, Low) with a one-line reason."
        ),
        expected_output="A table of the 5 skills with the student's level, then a priority list of gaps (High, Medium, Low).",
        agent=who("advisor"),
        context=[skills_task],   # receives the Job Market Analyst's output
    )
    plan_task = Task(
        name="Write 2-week plan",
        description=(
            "Using the prioritised skill gaps (in your context) and the student's time "
            "available ({profile}), write a 14-day study plan. High priority gaps come first. "
            "Each day: topic, what to study, one free resource type, and a small practice task. "
            "Day 14 is a mock interview and portfolio review."
        ),
        expected_output="A markdown plan with a heading per week and one bullet per day, Day 1 to Day 14.",
        agent=who("coach"),
        context=[gap_task],      # receives the Skill Gap Advisor's output
        output_file=plan_file,   # the final plan is written here
        create_directory=True,
    )
    return [skills_task, gap_task, plan_task]


# ---------------------------------------------------------------------------
# Tasks 3 to 5: build the crew, run it, report what happened
# ---------------------------------------------------------------------------
def run(process: Process) -> dict:
    OUTPUTS.mkdir(exist_ok=True)
    llm = make_llm()
    agents = build_agents(llm)
    hierarchical = process == Process.hierarchical

    # Sequential output names follow the brief; the hierarchical run gets its own
    # names so it does not overwrite the sequential results.
    suffix = "_hierarchical" if hierarchical else ""
    plan_file = (OUTPUTS / f"riya_plan{suffix}.md").as_posix()   # relative path
    log_file = (OUTPUTS / f"crew_log{suffix}.txt").as_posix()

    tasks = build_tasks(agents, plan_file, assign_agents=not hierarchical)
    workers = [agents["analyst"], agents["advisor"], agents["coach"]]

    crew_args = dict(
        agents=workers,
        tasks=tasks,
        process=process,
        verbose=True,
        output_log_file=log_file,     # observability 1: CrewAI writes a log of every task
        task_callback=on_task_done,   # observability 2: our function after each task
        tracing=False,
    )
    if os.getenv("GROQ_API_KEY"):
        # Groq's free tier allows 8,000 tokens a minute on gpt-oss-120b, so CrewAI is
        # told to space out its requests (and make_llm waits out any rate limit).
        crew_args["max_rpm"] = int(os.getenv("CREW_MAX_RPM", "4"))
    if hierarchical:
        # The manager is NOT in the agents list. Option used here: manager_agent.
        # (The other option from the brief is manager_llm=llm, where CrewAI makes
        # a generic manager itself.)
        crew_args["manager_agent"] = agents["officer"]

    crew = Crew(**crew_args)

    record(f"RUN   {process.value} started on {platform.node()} as user '{getpass.getuser()}'")
    start = time.perf_counter()
    result = crew.kickoff(inputs={"job_post": JOB_POST, "profile": PROFILE})
    seconds = round(time.perf_counter() - start, 1)
    record(f"RUN   {process.value} finished in {seconds} s")

    # observability 3: token usage for the whole run
    metrics = crew.usage_metrics.model_dump() if crew.usage_metrics else {}
    print("\nusage_metrics:", json.dumps(metrics, indent=2))

    summary = {
        "process": process.value,
        "model": agents["coach"].llm.model,
        "seconds": seconds,
        "usage_metrics": metrics,
        "tasks": [{"name": t.name, "agent": (t.output.agent if t.output else None)} for t in tasks],
        "plan_file": Path(plan_file).name,
        "log_file": Path(log_file).name,
        "finished_at": datetime.now().isoformat(timespec="seconds"),
        "final_answer_preview": str(result)[:300],
    }
    with open(OUTPUTS / f"run_summary{suffix}.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Placement preparation crew (CrewAI on Groq or Ollama)")
    parser.add_argument("--process", choices=["sequential", "hierarchical", "both"], default="both")
    args = parser.parse_args()
    os.chdir(HERE)  # so outputs/ is created next to this file wherever you run it from

    order = ["sequential", "hierarchical"] if args.process == "both" else [args.process]
    results = []
    for name in order:
        try:
            results.append(run(Process(name)))
        except Exception as err:  # e.g. Ollama not running, or the manager gets stuck
            record(f"ERROR {name} run failed: {type(err).__name__}: {err}")

    with open(OUTPUTS / "callback_events.txt", "a", encoding="utf-8") as f:
        f.write("\n".join(EVENTS) + "\n")

    if results:
        print("\nSummary")
        for r in results:
            tokens = r["usage_metrics"].get("total_tokens", "?")
            print(f"  {r['process']:<13} {r['seconds']:>7} s   {tokens} tokens   plan: outputs/{r['plan_file']}")


if __name__ == "__main__":
    main()
