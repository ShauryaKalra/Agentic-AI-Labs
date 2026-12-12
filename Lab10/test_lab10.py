"""Offline tests for Lab 10. No API key and no network: the model is a fake client.

    pytest -q
"""
import csv
import json
from types import SimpleNamespace

import pytest

import lab10_prompts as lab


def quiz(n_questions=5, n_options=4, answer="B", fenced=False, extra_text=""):
    qs = []
    for i in range(1, n_questions + 1):
        options = {"ABCDEFG"[k]: f"option {k} of q{i}" for k in range(n_options)}
        qs.append({"id": i, "question": f"Question {i}?", "options": options, "answer": answer,
                   "explanation": "Because.", "difficulty": ["easy", "medium", "hard"][i % 3]})
    text = json.dumps({"topic": "t", "questions": qs})
    if fenced:
        text = f"```json\n{text}\n```"
    return extra_text + text


PROSE = "Here is your quiz!\n1. What is RAG?\nA) ...\nB) ...\nAnswer: B"


class FakeClient:
    """Mimics client.chat.completions.create and returns canned replies in order."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, model, messages, temperature, **extra):
        self.calls.append({"model": model, "prompt": messages[0]["content"], "temperature": temperature,
                           **extra})
        reply = self.replies.pop(0) if self.replies else quiz()
        if isinstance(reply, Exception):
            raise reply
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=reply))])


# ---------- prompts ----------
def test_five_prompt_files_build_on_each_other():
    texts = [lab.load_prompt(v) for v in lab.VERSIONS]
    assert all("{topic}" in t for t in texts)
    for earlier, later in zip(texts[1:], texts[2:]):
        assert len(later) > len(earlier)  # each version adds one technique on top
    assert "examiner" in texts[1] and "examiner" not in texts[0]
    assert '"questions"' in texts[2] and '"questions"' not in texts[1]
    assert "Example of one complete question" in texts[3] and "Example" not in texts[2]
    assert "Self-check" in texts[4] and "Self-check" not in texts[3]
    for v in lab.VERSIONS:
        assert chr(0x2014) not in lab.load_prompt(v)  # no long dashes in the prompts


def test_fill_keeps_json_braces():
    out = lab.fill(lab.load_prompt("v3"), topic="RAG")
    assert "quiz on RAG." in out and '"options": {"A"' in out


# ---------- automatic checks ----------
def test_good_quiz_passes_everything():
    r = lab.check_output(quiz())
    assert r["passed"] and r["all_fields"] and r["checks_passed"] == 5 and not r["code_fence"]


def test_fenced_json_is_parsed_but_recorded():
    r = lab.check_output(quiz(fenced=True))
    assert r["valid_json"] and r["passed"] and r["code_fence"]


@pytest.mark.parametrize("text, failed", [
    (PROSE, "valid_json"),
    (quiz(extra_text="Sure! "), "valid_json"),
    (quiz(n_questions=4), "five_questions"),
    (quiz(n_options=3), "four_options"),
    (quiz(answer="E"), "one_answer"),
    (quiz(answer=["A", "C"]), "one_answer"),
])
def test_bad_outputs_fail_the_right_check(text, failed):
    r = lab.check_output(text)
    assert not r[failed] and not r["passed"]


def test_answer_can_be_option_text_but_must_be_unique():
    q = {"question": "q", "options": ["red", "blue", "green", "pink"], "answer": "blue",
         "explanation": "e", "difficulty": "easy"}
    assert lab.has_one_matching_answer(q)
    q["options"] = ["red", "blue", "blue", "pink"]
    assert not lab.has_four_options(q)  # repeated option


def test_missing_difficulty_only_fails_all_fields():
    data = json.loads(quiz())
    del data["questions"][0]["difficulty"]
    r = lab.check_output(json.dumps(data))
    assert r["passed"] and not r["all_fields"] and r["checks_passed"] == 4


# ---------- run loop ----------
def test_run_all_is_resumable_and_sleeps_between_calls(tmp_path):
    results = tmp_path / "results.csv"
    sleeps = []
    client = FakeClient([PROSE] * 3)
    made = lab.run_all(client, "fake-model", results, pause=10, sleep=sleeps.append,
                       versions=["v1", "v3"], topics=lab.TOPICS[:2], runs=2)
    assert made == 8 and len(client.calls) == 8
    assert sleeps == [10] * 7  # one pause between each pair of calls
    assert all(c["temperature"] == 0.7 for c in client.calls)
    rows = list(csv.DictReader(results.open()))
    assert list(rows[0])[:4] == ["version", "topic", "run", "output"]
    # second run finds everything saved and makes no calls
    client2 = FakeClient([])
    assert lab.run_all(client2, "fake-model", results, sleep=lambda s: None,
                       versions=["v1", "v3"], topics=lab.TOPICS[:2], runs=2) == 0
    assert client2.calls == []


def test_run_all_retries_then_stops_on_repeated_failures(tmp_path):
    results = tmp_path / "results.csv"
    err = Exception("Error code: 429 RESOURCE_EXHAUSTED")
    client = FakeClient([err, quiz()] + [err] * 20)
    waits = []
    made = lab.run_all(client, "m", results, pause=0, sleep=waits.append,
                       versions=["v3"], topics=lab.TOPICS, runs=1)
    assert made == 1           # first call retried after a 429 and then worked
    assert 30 in waits         # rate limits wait 30 s before the retry
    assert len(list(csv.DictReader(results.open()))) == 1  # failed jobs are not saved, so a rerun retries them


# ---------- judge ----------
JUDGE_REPLY = json.dumps({c: {"score": s, "reason": f"{c} reason"}
                          for c, s in zip(lab.CRITERIA, [5, 4, 4, 3, 5])})


def test_parse_judge_reads_scores_and_reasons():
    out = lab.parse_judge("Here you go:\n" + JUDGE_REPLY)
    assert out["correctness"] == 5 and out["difficulty"] == 3 and out["format_reason"] == "format reason"
    with pytest.raises(ValueError):
        lab.parse_judge(JUDGE_REPLY.replace('"score": 5', '"score": 9', 1))


def write_fake_results(path, outputs_by_version):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=lab.RESULT_FIELDS)
        w.writeheader()
        for v, outputs in outputs_by_version.items():
            for t in lab.TOPICS:
                for run, out in enumerate(outputs, start=1):
                    w.writerow({"version": v, "topic": t, "run": run, "output": out, "model": "m",
                                "temperature": 0.7, "seconds": 1, "timestamp": "x"})


MOCK = {  # a believable pattern: v1/v2 prose, v3 sometimes broken, v4/v5 clean
    "v1": [PROSE, PROSE, PROSE],
    "v2": [PROSE, PROSE, quiz(fenced=True, n_questions=4)],
    "v3": [quiz(fenced=True), quiz(answer="E"), quiz()],
    "v4": [quiz(), quiz(), quiz(n_options=3)],
    "v5": [quiz(), quiz(), quiz()],
}


def test_judge_uses_rubric_and_only_scores_run_1(tmp_path):
    results, judged = tmp_path / "results.csv", tmp_path / "judge.csv"
    write_fake_results(results, MOCK)
    client = FakeClient([JUDGE_REPLY] * 25)
    assert lab.judge_all(client, "m", results, judged, pause=0, sleep=lambda s: None) == 25
    assert all(c["temperature"] == 0.0 for c in client.calls)
    assert "Criterion 2, One correct option" in client.calls[0]["prompt"]
    assert "{output}" not in client.calls[0]["prompt"] and "{rubric}" not in client.calls[0]["prompt"]
    assert lab.judge_all(FakeClient([]), "m", results, judged, pause=0, sleep=lambda s: None) == 0


# ---------- whole pipeline: checks, score sheet, compare, report, chart ----------
def test_full_pipeline_with_mock_outputs(tmp_path):
    out = tmp_path / "outputs"
    out.mkdir()
    results, human, judged = tmp_path / "results.csv", tmp_path / "human.csv", out / "judge_scores.csv"
    write_fake_results(results, MOCK)

    checks = lab.check_all(results, out / "auto_checks.csv")
    rate = checks.groupby("version")["passed"].mean().mul(100).round(1).to_dict()
    assert rate == {"v1": 0.0, "v2": 0.0, "v3": 66.7, "v4": 66.7, "v5": 100.0}

    lab.make_score_sheet(results, human, out / "to_score.md")
    sheet = (out / "to_score.md").read_text()
    assert sheet.count("## v") == 25
    rows = list(csv.DictReader(human.open()))
    assert len(rows) == 25 and rows[0]["correctness"] == ""

    # pretend I scored them: low for prose versions, high later
    base = {"v1": 2, "v2": 2, "v3": 3, "v4": 4, "v5": 5}
    for r in rows:
        for c in lab.CRITERIA:
            r[c] = base[r["version"]]
    with human.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=lab.HUMAN_FIELDS)
        w.writeheader()
        w.writerows(rows)
    # judge: generous, and very wrong on one v1 output
    lab.judge_all(FakeClient([JUDGE_REPLY] * 25), "m", results, judged, pause=0, sleep=lambda s: None)

    stats = lab.compare(human, judged, out / "human_vs_judge.csv")
    assert stats["pairs"] == 25
    assert stats["any_criterion_gt1"] == 20  # only v4 rows stay within 1 point everywhere
    assert (out / "human_vs_judge_summary.json").exists()

    readme = tmp_path / "README.md"
    readme.write_text("before\n<!-- RESULTS_TABLE:START -->\nold\n<!-- RESULTS_TABLE:END -->\nafter\n")
    chart = tmp_path / "chart.png"
    summary = lab.report(results, human, judged, chart, readme, out)
    assert chart.exists() and chart.stat().st_size > 10_000
    text = readme.read_text()
    assert "old" not in text and "| v5 | + Self-check | 100% (15 outputs)" in text and "after" in text
    v1 = summary.set_index("version").loc["v1"]
    assert v1["topics_same_all_runs"] == 5 and v1["avg_human"] == 2.0
    v4 = summary.set_index("version").loc["v4"]
    assert v4["topics_same_all_runs"] == 0  # run 3 always fails, so no topic is consistent


def test_report_works_before_any_scoring(tmp_path):
    out = tmp_path / "outputs"
    out.mkdir()
    results = tmp_path / "results.csv"
    write_fake_results(results, MOCK)
    summary = lab.report(results, tmp_path / "none.csv", out / "none.csv", tmp_path / "c.png",
                         tmp_path / "README.md", out)
    assert summary["avg_human"].isna().all()
    assert "not scored yet" in (out / "results_table.md").read_text()


# ---------- provider and model switches ----------
def test_groq_is_the_default_and_judge_is_a_different_model(monkeypatch):
    for var in ["LLM_PROVIDER", "GROQ_MODEL", "JUDGE_MODEL", "PAUSE_SECONDS", "GEMINI_API_KEY"]:
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("GROQ_API_KEY", "test")
    assert lab.provider() == "groq"
    assert lab.model_name() == "openai/gpt-oss-120b"
    assert lab.judge_model_name() == "openai/gpt-oss-20b"
    assert lab.default_pause() == 20
    monkeypatch.delenv("GROQ_API_KEY")
    monkeypatch.setenv("GEMINI_API_KEY", "test")
    assert lab.provider() == "gemini"


def test_gpt_oss_calls_ask_for_low_reasoning(tmp_path):
    client = FakeClient([quiz()])
    lab.call_model(client, "openai/gpt-oss-120b", "hi", 0.7, sleep=lambda s: None)
    assert client.calls[0]["extra_body"] == {"reasoning_effort": "low"}
    client = FakeClient([quiz()])
    lab.call_model(client, "other-model", "hi", 0.7, sleep=lambda s: None)
    assert "extra_body" not in client.calls[0]


def test_outputs_from_another_model_are_set_aside_not_mixed(tmp_path):
    results = tmp_path / "results.csv"
    lab.run_all(FakeClient([]), "old-model", results_path=results, sleep=lambda s: None,
                versions=["v1"], topics=["t"], runs=2)
    lab.run_all(FakeClient([]), "new-model", results_path=results, sleep=lambda s: None,
                versions=["v1"], topics=["t"], runs=2)
    rows = lab.read_csv(results)
    assert len(rows) == 2 and {r["model"] for r in rows} == {"new-model"}
    old = tmp_path / "results.old-model.old.csv"
    assert old.exists() and len(lab.read_csv(old)) == 2
