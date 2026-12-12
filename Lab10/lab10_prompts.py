"""Lab 10: systematic prompt engineering with evaluation rubrics.

CampusBot has to write a 5-question MCQ quiz, as JSON, on any syllabus topic.
Five prompt versions (prompts/v1.txt to v5.txt) each add one technique. This
script runs every version on every topic 3 times, checks every output with
Python, has a second model score a sample as a judge, compares that with my
own scores, and builds the results table and chart.

Steps (one command each, run them in this order):

    python lab10_prompts.py run          # Task 3: 5 x 5 x 3 = 75 calls -> results.csv
    python lab10_prompts.py check        # Task 3: automatic checks -> outputs/auto_checks.csv
    python lab10_prompts.py score-sheet  # Task 4a: the 25 outputs I score by hand
    python lab10_prompts.py judge        # Task 4b: LLM-as-judge on the same 25 outputs
    python lab10_prompts.py compare      # Task 4c: human vs judge
    python lab10_prompts.py report       # Task 5: results table, chart, README update

run and judge are resumable: if a call fails or the free quota runs out,
run the same command again later and it carries on where it stopped.

Models run on Groq's free tier through its OpenAI compatible endpoint: the
key is read from GROQ_API_KEY (put it in Lab10/.env, which Git ignores). It is
never printed or saved. GEMINI_API_KEY still works as a fallback.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Callable

HERE = Path(__file__).resolve().parent
PROMPTS_DIR = HERE / "prompts"
OUT_DIR = HERE / "outputs"
RESULTS_CSV = HERE / "results.csv"              # all 75 generations (Task 3)
HUMAN_CSV = HERE / "human_scores.csv"           # my own rubric scores (Task 4a)
CHART_PNG = HERE / "score_by_version.png"       # Task 5 chart
README = HERE / "README.md"
RUBRIC_FILE = HERE / "rubric.md"

# ---------------------------------------------------------------------------
# 1. The experiment: test set, versions, runs
# ---------------------------------------------------------------------------
TOPICS = [  # Task 1a: five topics from the Agentic AI syllabus (Units 3 to 5)
    "CrewAI sequential and hierarchical processes",
    "Behaviour trees: selectors, sequences and decorators",
    "Retrieval-augmented generation (RAG) with a vector database",
    "Control barrier functions for safe agent actions",
    "Multi-agent group chat in AutoGen",
]
VERSIONS = ["v1", "v2", "v3", "v4", "v5"]
VERSION_NAMES = {
    "v1": "Baseline",
    "v2": "+ Role and audience",
    "v3": "+ Constraints and JSON schema",
    "v4": "+ Few-shot example",
    "v5": "+ Self-check",
}
SHORT_NAMES = {"v1": "Baseline", "v2": "Role", "v3": "Schema", "v4": "Few-shot", "v5": "Self-check"}
RUNS = 3
TEMPERATURE = 0.7          # generation temperature, fixed by the brief
JUDGE_TEMPERATURE = 0.0    # the judge should be as repeatable as possible
PAUSE_SECONDS = 20         # default gap between calls (Groq: 20 s, Gemini: 10 s)
SCORED_RUN = 1             # Task 4 scores run 1 of every version x topic (25 outputs)

# Task 1b: the five rubric criteria (full level descriptions are in rubric.md)
CRITERIA = ["correctness", "distractors", "clarity", "difficulty", "format"]
CRITERIA_LABELS = {
    "correctness": "Correctness",
    "distractors": "One correct option, good distractors",
    "clarity": "Clarity",
    "difficulty": "Difficulty matches label",
    "format": "Format",
}

RESULT_FIELDS = ["version", "topic", "run", "output", "model", "temperature", "seconds", "timestamp"]


# ---------------------------------------------------------------------------
# 2. Talking to the model through an OpenAI compatible endpoint
# ---------------------------------------------------------------------------
PROVIDERS = {
    # provider: (key variable, base url, model variable, default model, judge default)
    "groq": ("GROQ_API_KEY", "https://api.groq.com/openai/v1",
             "GROQ_MODEL", "openai/gpt-oss-120b", "openai/gpt-oss-20b"),
    "gemini": ("GEMINI_API_KEY", "https://generativelanguage.googleapis.com/v1beta/openai/",
               "GEMINI_MODEL", "gemini-3.6-flash", "gemini-3.6-flash"),
}
DEFAULT_PAUSE = {"groq": 20, "gemini": 10}  # groq's limit that bites is tokens per minute


def load_env() -> None:
    try:
        from dotenv import load_dotenv
        load_dotenv(HERE / ".env")
    except ImportError:
        pass


def provider() -> str:
    """groq unless LLM_PROVIDER says otherwise or only a Gemini key is set."""
    load_env()
    chosen = os.getenv("LLM_PROVIDER", "").strip().lower()
    if chosen in PROVIDERS:
        return chosen
    if not os.getenv("GROQ_API_KEY") and os.getenv("GEMINI_API_KEY"):
        return "gemini"
    return "groq"


def make_client():
    """OpenAI client pointed at Groq (or Gemini). The key only ever comes from the environment."""
    key_var, base_url, *_ = PROVIDERS[provider()]
    key = os.getenv(key_var)
    if not key:
        sys.exit(f"{key_var} is not set. Copy .env.example to .env and paste your key there.")
    from openai import OpenAI
    return OpenAI(api_key=key, base_url=base_url)


def model_name() -> str:
    """Model for the 75 quizzes. Change it with GROQ_MODEL (or GEMINI_MODEL) in .env."""
    _, _, model_var, default, _ = PROVIDERS[provider()]
    return os.getenv(model_var, default)


def judge_model_name() -> str:
    """Judge model. A different model from the generator, so it is not marking its own work."""
    _, _, model_var, _, default = PROVIDERS[provider()]
    return os.getenv("JUDGE_MODEL", default)


def default_pause() -> float:
    return float(os.getenv("PAUSE_SECONDS", DEFAULT_PAUSE[provider()]))


def extra_args(model: str) -> dict:
    """gpt-oss models think before answering; low effort keeps each call inside the free token limits."""
    if model.startswith("openai/gpt-oss"):
        return {"extra_body": {"reasoning_effort": "low"}}
    return {}


def is_rate_limit(err: Exception) -> bool:
    text = str(err).lower()
    return "429" in text or "resource_exhausted" in text or ("rate" in text and "limit" in text)


def call_model(client, model: str, prompt: str, temperature: float,
               sleep: Callable[[float], None] = time.sleep, retries: int = 3) -> str:
    """One chat completion. Retries rate limits and server errors with a growing wait."""
    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                **extra_args(model),
            )
            return resp.choices[0].message.content or ""
        except Exception as err:  # the API raises different classes for 429, 500, timeouts
            last_err = err
            wait = 30 * attempt if is_rate_limit(err) else 5 * attempt
            print(f"    call failed ({type(err).__name__}), waiting {wait}s, try {attempt}/{retries}")
            sleep(wait)
    raise RuntimeError(f"model call failed after {retries} tries: {last_err}")


def load_prompt(version: str) -> str:
    return (PROMPTS_DIR / f"{version}.txt").read_text(encoding="utf-8")


def fill(template: str, **values: str) -> str:
    """Put values into {placeholders}. str.format would break on the JSON braces."""
    for key, value in values.items():
        template = template.replace("{" + key + "}", value)
    return template


# ---------------------------------------------------------------------------
# 3. Task 3: run every version on every topic 3 times
# ---------------------------------------------------------------------------
def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def append_row(path: Path, fields: list[str], row: dict) -> None:
    """Append one row and close the file, so nothing is lost if the run stops."""
    new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        if new:
            writer.writeheader()
        writer.writerow(row)


def set_aside_other_model(path: Path, model: str) -> None:
    """If a saved file came from a different model, rename it so the new run starts clean.

    Mixing two models in one experiment would make the versions incomparable.
    Nothing is deleted: the old file stays next to it with the model in its name.
    """
    rows = read_csv(path)
    used = {r.get("model") or "unknown" for r in rows}
    if rows and used != {model}:
        tag = re.sub(r"[^A-Za-z0-9.-]+", "_", "_".join(sorted(used)))
        old = path.with_name(f"{path.stem}.{tag}.old.csv")
        path.rename(old)
        print(f"{path.name} was made with {', '.join(sorted(used))}; moved it to {old.name} "
              f"and starting fresh with {model}")


def run_all(client, model: str, results_path: Path = RESULTS_CSV, pause: float = PAUSE_SECONDS,
            sleep: Callable[[float], None] = time.sleep, versions=VERSIONS, topics=TOPICS,
            runs: int = RUNS, max_failures: int = 3) -> int:
    """Generate all outputs. Skips (version, topic, run) rows that are already saved."""
    set_aside_other_model(results_path, model)
    done = {(r["version"], r["topic"], r["run"]) for r in read_csv(results_path)}
    jobs = [(v, t, str(n)) for v in versions for t in topics for n in range(1, runs + 1)]
    todo = [j for j in jobs if j not in done]
    print(f"{len(jobs) - len(todo)} of {len(jobs)} outputs already saved, {len(todo)} to go "
          f"(model {model}, temperature {TEMPERATURE}, {pause}s between calls)")
    made, failures_in_a_row = 0, 0
    for i, (version, topic, run) in enumerate(todo):
        if i > 0:
            sleep(pause)  # free-tier rate limit
        prompt = fill(load_prompt(version), topic=topic)
        start = time.time()
        try:
            output = call_model(client, model, prompt, TEMPERATURE, sleep=sleep)
        except RuntimeError as err:
            failures_in_a_row += 1
            print(f"  {version} | {topic} | run {run}: FAILED ({err})")
            if failures_in_a_row >= max_failures:
                print("Several calls failed in a row, probably the daily free quota. "
                      "Run the same command again later; saved outputs are kept.")
                break
            continue
        failures_in_a_row = 0
        append_row(results_path, RESULT_FIELDS, {
            "version": version, "topic": topic, "run": run, "output": output,
            "model": model, "temperature": TEMPERATURE,
            "seconds": round(time.time() - start, 2),
            "timestamp": datetime.now().isoformat(timespec="seconds"),
        })
        made += 1
        print(f"  [{len(jobs) - len(todo) + made}/{len(jobs)}] {version} | {topic} | run {run}: "
              f"{len(output)} chars")
    return made


# ---------------------------------------------------------------------------
# 4. Task 3: automatic checks
# ---------------------------------------------------------------------------
FENCE = re.compile(r"^```(?:json|JSON)?\s*(.*?)\s*```$", re.S)


def parse_quiz(text: str) -> tuple[object | None, bool]:
    """Return (parsed JSON or None, had_code_fence).

    A ```json fence around otherwise valid JSON is stripped, because any program
    reading the quiz would strip it too. It is still recorded, since the v3 to v5
    prompts ask for no fences, and the rubric's Format criterion marks it down.
    """
    text = (text or "").strip()
    fenced = False
    match = FENCE.match(text)
    if match:
        text, fenced = match.group(1), True
    try:
        return json.loads(text), fenced
    except (json.JSONDecodeError, ValueError):
        return None, fenced


def get_questions(quiz: object) -> list | None:
    """The quiz may be {"questions": [...]} (the schema) or a bare list of questions."""
    if isinstance(quiz, dict) and isinstance(quiz.get("questions"), list):
        return quiz["questions"]
    if isinstance(quiz, list):
        return quiz
    return None


def get_options(question: dict) -> dict[str, str] | None:
    """Options as {letter: text}. Accepts the schema's dict or a plain list of 4."""
    options = question.get("options") if isinstance(question, dict) else None
    if isinstance(options, dict):
        return {str(k).strip().upper(): str(v).strip() for k, v in options.items()}
    if isinstance(options, list):
        return {"ABCDEFGH"[i]: str(v).strip() for i, v in enumerate(options[:8])}
    return None


def has_four_options(question: dict) -> bool:
    options = get_options(question)
    if options is None or len(options) != 4:
        return False
    texts = [t.lower() for t in options.values()]
    return all(texts) and len(set(texts)) == 4  # no blanks, no repeated options


def has_one_matching_answer(question: dict) -> bool:
    """Exactly one answer, and it points at exactly one option (by letter or by text)."""
    options = get_options(question)
    answer = question.get("answer") if isinstance(question, dict) else None
    if not options or not isinstance(answer, str) or not answer.strip():
        return False  # missing, or a list like ["A", "C"]
    a = answer.strip()
    letter = a.rstrip(").:").strip().upper()
    if letter in options:
        return True
    return sum(1 for t in options.values() if t.lower() == a.lower()) == 1


def has_all_fields(question: dict) -> bool:
    if not isinstance(question, dict):
        return False
    text_ok = all(isinstance(question.get(k), str) and question[k].strip()
                  for k in ("question", "explanation"))
    level_ok = str(question.get("difficulty", "")).strip().lower() in {"easy", "medium", "hard"}
    return text_ok and level_ok and "options" in question and "answer" in question


def check_output(text: str) -> dict:
    """The four checks from the brief, plus a fifth for the remaining fields."""
    quiz, fenced = parse_quiz(text)
    questions = get_questions(quiz) if quiz is not None else None
    qs = questions or []
    result = {
        "valid_json": quiz is not None,
        "five_questions": questions is not None and len(qs) == 5,
        "four_options": bool(qs) and all(has_four_options(q) for q in qs),
        "one_answer": bool(qs) and all(has_one_matching_answer(q) for q in qs),
        "all_fields": bool(qs) and all(has_all_fields(q) for q in qs),
        "code_fence": fenced,
        "n_questions": len(qs),
    }
    # pass = the four checks the brief asks for; checks_passed (0 to 5) is used for consistency
    result["passed"] = all(result[k] for k in ("valid_json", "five_questions", "four_options", "one_answer"))
    result["checks_passed"] = sum(result[k] for k in
                                  ("valid_json", "five_questions", "four_options", "one_answer", "all_fields"))
    return result


CHECK_FIELDS = ["version", "topic", "run", "valid_json", "five_questions", "four_options",
                "one_answer", "all_fields", "code_fence", "n_questions", "checks_passed", "passed"]


def check_all(results_path: Path = RESULTS_CSV, out_path: Path | None = None):
    """Score every saved output and print the pass rate per version."""
    import pandas as pd
    rows = []
    for r in read_csv(results_path):
        rows.append({"version": r["version"], "topic": r["topic"], "run": int(r["run"]),
                     **check_output(r["output"])})
    df = pd.DataFrame(rows, columns=CHECK_FIELDS)
    out_path = out_path or OUT_DIR / "auto_checks.csv"
    out_path.parent.mkdir(exist_ok=True)
    df.to_csv(out_path, index=False)
    if not df.empty:
        table = df.groupby("version")[["valid_json", "five_questions", "four_options",
                                       "one_answer", "all_fields", "passed"]].mean().mul(100).round(0)
        print("Pass rate per version (%):")
        print(table.to_string())
    return df


# ---------------------------------------------------------------------------
# 5. Task 4: human scoring sheet and LLM-as-judge
# ---------------------------------------------------------------------------
HUMAN_FIELDS = ["version", "topic", "run", *CRITERIA, "notes"]


def scored_rows(results_path: Path = RESULTS_CSV) -> list[dict]:
    """The 25 outputs that both I and the judge score: run 1 of each version x topic."""
    rows = [r for r in read_csv(results_path) if r["run"] == str(SCORED_RUN)]
    order = {(v, t): i for i, (v, t) in enumerate((v, t) for v in VERSIONS for t in TOPICS)}
    return sorted(rows, key=lambda r: order.get((r["version"], r["topic"]), 99))


def make_score_sheet(results_path: Path = RESULTS_CSV, human_path: Path = HUMAN_CSV,
                     sheet_path: Path | None = None) -> None:
    """Write the 25 outputs to one readable file, and a blank score CSV if there is none."""
    sheet_path = sheet_path or OUT_DIR / "to_score.md"
    sheet_path.parent.mkdir(exist_ok=True)
    lines = ["# Outputs to score by hand (Task 4a)", "",
             f"Score each one 1 to 5 on the five criteria in rubric.md and write the numbers into "
             f"{human_path.name}.", ""]
    for r in scored_rows(results_path):
        lines += [f"## {r['version']} | {r['topic']} | run {r['run']}", "", "```", r["output"], "```", ""]
    sheet_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {sheet_path.relative_to(HERE) if sheet_path.is_relative_to(HERE) else sheet_path}")
    if not human_path.exists() or not read_csv(human_path):
        with human_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=HUMAN_FIELDS)
            writer.writeheader()
            for v in VERSIONS:
                for t in TOPICS:
                    writer.writerow({"version": v, "topic": t, "run": SCORED_RUN})
        print(f"Wrote a blank {human_path.name}: fill in the five score columns")


def parse_judge(text: str) -> dict:
    """Turn the judge's JSON into {criterion: score, criterion_reason: reason}. Raises if unusable."""
    data, _ = parse_quiz(text)
    if not isinstance(data, dict):
        # judges sometimes add a sentence around the JSON: take the outermost {...}
        start, end = (text or "").find("{"), (text or "").rfind("}")
        data = json.loads(text[start:end + 1]) if start != -1 and end > start else None
    if not isinstance(data, dict):
        raise ValueError("judge reply is not a JSON object")
    out = {}
    for c in CRITERIA:
        item = data.get(c)
        score = item.get("score") if isinstance(item, dict) else item
        score = int(round(float(score)))
        if not 1 <= score <= 5:
            raise ValueError(f"{c} score {score} is outside 1 to 5")
        out[c] = score
        out[f"{c}_reason"] = item.get("reason", "") if isinstance(item, dict) else ""
    return out


JUDGE_FIELDS = ["version", "topic", "run", *CRITERIA, *[f"{c}_reason" for c in CRITERIA], "model", "judge_raw"]


def judge_all(client, model: str, results_path: Path = RESULTS_CSV, judge_path: Path | None = None,
              pause: float = PAUSE_SECONDS, sleep: Callable[[float], None] = time.sleep) -> int:
    """Score the same 25 outputs with the judge prompt. Resumable like run_all."""
    judge_path = judge_path or OUT_DIR / "judge_scores.csv"
    judge_path.parent.mkdir(exist_ok=True)
    template = (PROMPTS_DIR / "judge.txt").read_text(encoding="utf-8")
    rubric = RUBRIC_FILE.read_text(encoding="utf-8")
    set_aside_other_model(judge_path, model)
    done = {(r["version"], r["topic"], r["run"]) for r in read_csv(judge_path)}
    todo = [r for r in scored_rows(results_path) if (r["version"], r["topic"], r["run"]) not in done]
    print(f"{len(done)} judged already, {len(todo)} to go")
    made = 0
    for i, r in enumerate(todo):
        if i > 0:
            sleep(pause)
        prompt = fill(template, topic=r["topic"], rubric=rubric, output=r["output"])
        try:
            raw = call_model(client, model, prompt, JUDGE_TEMPERATURE, sleep=sleep)
            scores = parse_judge(raw)
        except (RuntimeError, ValueError, TypeError, json.JSONDecodeError) as err:
            print(f"  {r['version']} | {r['topic']}: judge failed ({err}); run judge again later")
            continue
        append_row(judge_path, JUDGE_FIELDS, {"version": r["version"], "topic": r["topic"],
                                              "run": r["run"], **scores, "model": model,
                                              "judge_raw": raw})
        made += 1
        print(f"  {r['version']} | {r['topic']}: " + ", ".join(f"{c} {scores[c]}" for c in CRITERIA))
    return made


def load_scores(path: Path):
    """Read a score CSV and keep only rows where all five criteria are filled in."""
    import pandas as pd
    if not path.exists():
        return pd.DataFrame(columns=["version", "topic", "run", *CRITERIA])
    df = pd.read_csv(path)
    for c in CRITERIA:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=CRITERIA).copy()
    df["run"] = df["run"].astype(int)
    df["avg"] = df[CRITERIA].mean(axis=1)
    return df


def compare(human_path: Path = HUMAN_CSV, judge_path: Path | None = None, out_path: Path | None = None):
    """Task 4c: where do my scores and the judge's differ by more than 1 point?"""
    import pandas as pd
    judge_path = judge_path or OUT_DIR / "judge_scores.csv"
    out_path = out_path or OUT_DIR / "human_vs_judge.csv"
    human, judge = load_scores(human_path), load_scores(judge_path)
    if human.empty or judge.empty:
        print("Need both human_scores.csv (filled in) and outputs/judge_scores.csv first.")
        return None
    m = human.merge(judge, on=["version", "topic", "run"], suffixes=("_human", "_judge"))
    for c in CRITERIA:
        m[f"{c}_diff"] = m[f"{c}_judge"] - m[f"{c}_human"]
    diffs = m[[f"{c}_diff" for c in CRITERIA]]
    m["max_abs_diff"] = diffs.abs().max(axis=1)
    m["avg_diff"] = m["avg_judge"] - m["avg_human"]
    m["differs_by_more_than_1"] = m["max_abs_diff"] > 1
    m = m.sort_values("max_abs_diff", ascending=False)
    keep = ["version", "topic", "run", *[f"{c}_{w}" for c in CRITERIA for w in ("human", "judge")],
            "avg_human", "avg_judge", "avg_diff", "max_abs_diff", "differs_by_more_than_1",
            *[f"{c}_reason" for c in CRITERIA if f"{c}_reason" in m]]
    out_path.parent.mkdir(exist_ok=True)
    m[keep].to_csv(out_path, index=False)
    stats = {
        "pairs": len(m),
        "any_criterion_gt1": int(m["differs_by_more_than_1"].sum()),
        "average_gt1": int((m["avg_diff"].abs() > 1).sum()),
        "mean_judge_minus_human": round(float(m["avg_diff"].mean()), 2),
        "exact_agreement_pct": round(float((diffs == 0).to_numpy().mean() * 100), 1),
    }
    print(f"{stats['any_criterion_gt1']} of {stats['pairs']} outputs differ by more than 1 point on at "
          f"least one criterion; {stats['average_gt1']} differ by more than 1 point on the average.")
    print(f"Judge minus human, on average: {stats['mean_judge_minus_human']:+.2f}. "
          f"Same score on {stats['exact_agreement_pct']}% of criterion scores.")
    print("\nBiggest disagreements (pick your 'judge was wrong' example from these):")
    for _, row in m.head(3).iterrows():
        worst = max(CRITERIA, key=lambda c: abs(row[f"{c}_diff"]))
        print(f"  {row['version']} | {row['topic']}: {worst} human {row[f'{worst}_human']:.0f}, "
              f"judge {row[f'{worst}_judge']:.0f}. Judge said: {row.get(f'{worst}_reason', '')}")
    (out_path.parent / "human_vs_judge_summary.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    return stats


# ---------------------------------------------------------------------------
# 6. Task 5: results table, chart, README
# ---------------------------------------------------------------------------
def summarise(checks, human, judge):
    """One row per version: pass rate, avg human, avg judge, consistency across the 3 runs."""
    import pandas as pd
    rows = []
    for v in VERSIONS:
        c = checks[checks["version"] == v]
        row = {"version": v, "technique": VERSION_NAMES[v], "outputs": len(c)}
        row["pass_rate"] = round(c["passed"].mean() * 100, 1) if len(c) else None
        # consistency: on how many topics did all 3 runs get the same pass/fail result,
        # and how far apart were their check counts (std of 0 to 5 checks passed)?
        same, spreads = 0, []
        for _, g in c.groupby("topic"):
            if len(g) == RUNS:
                same += int(g["passed"].nunique() == 1)
                spreads.append(float(g["checks_passed"].std(ddof=0)))
        row["topics_same_all_runs"] = same
        row["topics_with_all_runs"] = len(spreads)
        row["check_spread"] = round(sum(spreads) / len(spreads), 2) if spreads else None
        h, j = human[human["version"] == v], judge[judge["version"] == v]
        row["avg_human"] = round(h["avg"].mean(), 2) if len(h) else None
        row["avg_judge"] = round(j["avg"].mean(), 2) if len(j) else None
        rows.append(row)
    return pd.DataFrame(rows)


def fmt(value, suffix: str = "", digits: int = 2) -> str:
    if value is None or value != value:  # None or NaN
        return "not scored yet"
    return f"{value:.{digits}f}{suffix}" if isinstance(value, float) else f"{value}{suffix}"


def results_table_md(summary) -> str:
    lines = ["| Version | Technique | Auto-check pass rate | Avg human score (1-5) | Avg judge score (1-5) | "
             "Consistency across 3 runs |",
             "|---|---|---|---|---|---|"]
    for _, r in summary.iterrows():
        n = int(r["outputs"])
        if r["topics_with_all_runs"]:
            consistency = (f"{int(r['topics_same_all_runs'])}/{int(r['topics_with_all_runs'])} topics same "
                           f"result in all 3 runs, spread {r['check_spread']:.2f}")
        else:
            consistency = "not run yet"
        lines.append(f"| {r['version']} | {r['technique']} | {fmt(r['pass_rate'], '%', 0)} ({n} outputs) | "
                     f"{fmt(r['avg_human'])} | {fmt(r['avg_judge'])} | {consistency} |")
    return "\n".join(lines)


# palette picked for this lab: deep ink, warm brass, soft clay, on paper white
INK, BRASS, CLAY, PAPER, GRID = "#1D3557", "#C8963E", "#B5654B", "#FBF8F3", "#E4DDD2"


def make_chart(summary, path: Path = CHART_PNG) -> Path:
    """Two panels: rubric score per version (human vs judge) and auto-check pass rate."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    x = list(range(len(summary)))
    labels = [f"{v}\n{SHORT_NAMES[v]}" for v in summary["version"]]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8), gridspec_kw={"width_ratios": [1.5, 1]})
    fig.patch.set_facecolor(PAPER)
    width = 0.38
    have_human = summary["avg_human"].notna().any()
    series = [("Judge", "avg_judge", BRASS)]
    if have_human:
        series.insert(0, ("Human (me)", "avg_human", INK))
    for k, (name, col, color) in enumerate(series):
        offset = (k - (len(series) - 1) / 2) * width
        vals = summary[col].fillna(0).tolist()
        bars = ax1.bar([i + offset for i in x], vals, width, label=name, color=color, zorder=3)
        for b, v in zip(bars, summary[col]):
            if v == v and v is not None:
                ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.06, f"{v:.1f}",
                         ha="center", va="bottom", fontsize=8.5, color="#333333")
    ax1.set_ylim(0, 5.6)
    ax1.set_ylabel("Average rubric score (1 to 5)")
    ax1.set_title("Average rubric score per prompt version", loc="left", fontsize=11.5, fontweight="bold")
    ax1.legend(frameon=False, loc="upper left", ncol=2)

    rates = summary["pass_rate"].fillna(0).tolist()
    bars = ax2.bar(x, rates, 0.6, color=CLAY, zorder=3)
    for b, v in zip(bars, rates):
        ax2.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.0f}%", ha="center", va="bottom", fontsize=8.5)
    ax2.set_ylim(0, 112)
    ax2.set_ylabel("Outputs passing all auto checks (%)")
    ax2.set_title("Auto-check pass rate", loc="left", fontsize=11.5, fontweight="bold")

    for ax in (ax1, ax2):
        ax.set_facecolor(PAPER)
        ax.set_xticks(x)
        ax.set_xticklabels(labels, fontsize=8.5)
        ax.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.tick_params(axis="y", length=0)
    fig.suptitle("CampusBot quiz generator: five prompt versions", x=0.01, ha="left",
                 fontsize=13, fontweight="bold", color=INK)
    fig.tight_layout()
    fig.savefig(path, dpi=160, facecolor=PAPER)
    plt.close(fig)
    return path


def replace_between(text: str, name: str, new: str) -> str:
    """Replace what sits between <!-- NAME:START --> and <!-- NAME:END --> in the README."""
    start, end = f"<!-- {name}:START -->", f"<!-- {name}:END -->"
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    if not pattern.search(text):
        return text
    return pattern.sub(lambda _: f"{start}\n{new}\n{end}", text)


def report(results_path: Path = RESULTS_CSV, human_path: Path = HUMAN_CSV, judge_path: Path | None = None,
           chart_path: Path = CHART_PNG, readme_path: Path = README, out_dir: Path = OUT_DIR):
    judge_path = judge_path or out_dir / "judge_scores.csv"
    checks = check_all(results_path, out_dir / "auto_checks.csv")
    summary = summarise(checks, load_scores(human_path), load_scores(judge_path))
    summary.to_csv(out_dir / "summary.csv", index=False)
    table = results_table_md(summary)
    (out_dir / "results_table.md").write_text(table + "\n", encoding="utf-8")
    make_chart(summary, chart_path)
    if readme_path.exists():
        text = replace_between(readme_path.read_text(encoding="utf-8"), "RESULTS_TABLE", table)
        readme_path.write_text(text, encoding="utf-8")
    print("\n" + table)
    print(f"\nChart saved to {chart_path.name}; table also in outputs/results_table.md")
    return summary


# ---------------------------------------------------------------------------
# 7. Command line
# ---------------------------------------------------------------------------
def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="Lab 10 prompt engineering experiment")
    parser.add_argument("step", choices=["run", "check", "score-sheet", "judge", "compare", "report"])
    parser.add_argument("--pause", type=float, default=None, help="seconds between API calls")
    args = parser.parse_args(argv)
    OUT_DIR.mkdir(exist_ok=True)
    pause = args.pause if args.pause is not None else default_pause()
    if args.step == "run":
        run_all(make_client(), model_name(), pause=pause)
    elif args.step == "check":
        check_all()
    elif args.step == "score-sheet":
        make_score_sheet()
    elif args.step == "judge":
        judge_all(make_client(), judge_model_name(), pause=pause)
    elif args.step == "compare":
        compare()
    elif args.step == "report":
        report()


if __name__ == "__main__":
    main()
