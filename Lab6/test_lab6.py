"""Offline checks for Lab 6. A scripted fake model stands in for Ollama, so these
tests prove the crew is wired correctly (agents, context chaining, output file,
callbacks), not that the answers are good. Run with: pytest -q"""
import json

import pytest
from crewai import Process
from crewai.llms.base_llm import BaseLLM

import lab6_crew as lab


class FakeLLM(BaseLLM):
    """Answers every call with a fixed final answer and remembers the prompts."""

    prompts: list = []

    def call(self, messages, tools=None, callbacks=None, available_functions=None,
             from_task=None, from_agent=None, response_model=None):
        text = messages if isinstance(messages, str) else "\n".join(str(m.get("content", "")) for m in messages)
        self.prompts.append(text)
        if "Write 2-week plan" in text or "14-day study plan" in text:
            answer = "## Week 1\n- Day 1: SQL joins\n## Week 2\n- Day 14: mock interview"
        elif "Compare them with this student profile" in text:
            answer = "GAP-TABLE: pandas High, Power BI High, window functions Medium"
        else:
            answer = "TOP-SKILLS: 1. SQL 2. pandas 3. Power BI 4. Statistics 5. Excel"
        return f"Thought: I now know the final answer\nFinal Answer: {answer}"

    def supports_function_calling(self) -> bool:
        return False


@pytest.fixture
def fake(monkeypatch, tmp_path):
    llm = FakeLLM(model="fake")
    llm.prompts = []
    monkeypatch.setattr(lab, "make_llm", lambda: llm)
    monkeypatch.chdir(tmp_path)   # outputs/ is relative, so it lands in tmp_path
    lab.EVENTS.clear()
    return llm, tmp_path / "outputs"


def test_agents_have_role_goal_backstory_and_no_delegation(fake):
    agents = lab.build_agents(fake[0])
    for key in ("analyst", "advisor", "coach"):
        a = agents[key]
        assert a.role and a.goal and a.backstory
        assert a.allow_delegation is False and a.verbose is True


def test_context_chaining(fake):
    agents = lab.build_agents(fake[0])
    skills, gap, plan = lab.build_tasks(agents, "plan.md")
    assert gap.context == [skills] and plan.context == [gap]
    assert "{job_post}" in skills.description and "{profile}" in gap.description


def test_sequential_run_writes_plan_log_and_passes_context(fake):
    llm, out = fake
    summary = lab.run(Process.sequential)
    assert (out / "riya_plan.md").read_text().startswith("## Week 1")
    assert (out / "crew_log.txt").exists()
    # the gap task's prompt contained the analyst's answer: context really flowed
    assert any("TOP-SKILLS" in p and "student profile" in p for p in llm.prompts)
    assert [t["agent"] for t in summary["tasks"]] == ["Job Market Analyst", "Skill Gap Advisor", "Study Plan Coach"]
    assert sum("TASK" in e for e in lab.EVENTS) == 3          # task_callback ran 3 times
    # (step_callback only fires on tool steps in CrewAI 1.x, so it is not checked here)
    assert json.loads((out / "run_summary.json").read_text())["process"] == "sequential"


def test_hierarchical_crew_builds_and_runs_with_a_manager(fake):
    llm, out = fake
    summary = lab.run(Process.hierarchical)
    assert (out / "riya_plan_hierarchical.md").exists()
    assert summary["process"] == "hierarchical"
