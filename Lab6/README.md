# Lab 6: Implementing CrewAI Role-Based Agents with Task Coordination

Subject: Agentic AI (BDA403-6N), Unit 3  
Student: Shaurya Kalra  
Registration number: 24215223

## Application: Placement Preparation Crew
Riya is a final-year student who wants a Data Analyst job. She knows Python basics, SQL basics and Excel. A crew of agents reads a Data Analyst job post, finds the gaps in her profile and writes a 2-week placement plan.

The submitted runs used `openai/gpt-oss-120b` on Groq, run in Google Colab with the key stored as a Colab secret. Without a Groq key the same code uses `llama3.2` in Ollama on your own computer, so no key is needed for a local run.

## Agent and task design
| Agent | Role | Goal | Task | Context received |
|---|---|---|---|---|
| Job Market Analyst | Reads the job post | Pick the 5 most important skills, in order | Extract top skills from `{job_post}` | None (only the job post input) |
| Skill Gap Advisor | Career mentor | Compare the skills with the profile and rank the gaps | Find skill gaps against `{profile}` | Job Market Analyst's output |
| Study Plan Coach | Study planner | Turn the gaps into a 14-day plan | Write the 2-week plan, saved to `riya_plan.md` | Skill Gap Advisor's output |
| Placement Officer | Manager (hierarchical run only) | Give each task to the right member and check the work | Assigns and reviews all three tasks | Everything the workers return |

- All three workers have `allow_delegation=False` and `verbose=True`. `max_iter=3` stops a model from looping. The manager has `max_iter=5`.
- On Groq the crew sets `max_rpm=4`, caps each answer at 2,500 tokens with low reasoning effort, and waits and retries when Groq returns a rate-limit error. The free tier allows 8,000 tokens a minute.
- Each task has a `description` and an `expected_output`. `context=[...]` passes the earlier task's output into the next task's prompt.
- `{job_post}` and `{profile}` are filled in by `crew.kickoff(inputs={...})`.

## Two processes
- **Sequential** (`Process.sequential`): tasks run in the listed order, each by its fixed agent.
- **Hierarchical** (`Process.hierarchical`, `manager_agent=placement_officer`): the tasks have no fixed agent. The Placement Officer reads each task, delegates it to a worker through CrewAI's "Delegate work to coworker" tool, reads the answer and either accepts it or asks again. The manager is not in the `agents` list, and CrewAI turns on its delegation automatically.

## Observability
All three options from the brief are used:
1. `output_log_file` on the Crew: `outputs/crew_log.txt` (sequential) and `outputs/crew_log_hierarchical.txt`.
2. Callbacks: `task_callback=on_task_done` prints which agent finished which task. Each agent also has its own `step_callback` that prints its name with each step. In CrewAI 1.x step callbacks fire on tool steps, so in practice they show the manager's delegation steps.
3. `crew.usage_metrics` is printed after each kickoff and saved in `outputs/run_summary*.json` with the run time.

All callback lines are also saved in `outputs/callback_events.txt`, with a timestamp. The first line of each run prints the computer name and system username.

## Installation and execution
### In Google Colab with Groq (used for the submitted runs)
1. Add a Colab secret named `GROQ_API_KEY` with your Groq key and allow the notebook to read it. Never paste the key into a cell.
2. Run:
   ```python
   !git clone https://github.com/ShauryaKalra/Agentic-AI-Labs.git /content/labs
   %cd /content/labs/Lab6
   !pip install -q -r requirements.txt
   from google.colab import userdata
   import os
   os.environ["GROQ_API_KEY"] = userdata.get("GROQ_API_KEY")
   !python lab6_crew.py --process sequential
   !python lab6_crew.py --process hierarchical
   ```
   `GROQ_MODEL` changes the model (default `openai/gpt-oss-120b`).

### On your own computer with Ollama
1. Install Ollama from https://ollama.com, then:
   ```bash
   ollama pull llama3.2
   ```
   Ollama must be running (the desktop app, or `ollama serve`).
2. Python 3.10 to 3.13:
   ```bash
   cd Lab6
   pip install -r requirements.txt
   python lab6_crew.py                          # sequential, then hierarchical
   python lab6_crew.py --process sequential     # one at a time
   python lab6_crew.py --process hierarchical
   pytest -q                                    # 4 offline tests with a scripted fake model
   ```
3. Set `OLLAMA_MODEL=llama3.1` (or another pulled model) to try a different model.

## Files
| File | What it holds |
|---|---|
| `lab6_crew.py` | Agents, tasks, both crews, callbacks, run summary |
| `test_lab6.py` | Offline tests: agent settings, context chaining, output file, callbacks, both crews build and run |
| `outputs/riya_plan.md` | Final plan from the sequential run |
| `outputs/riya_plan_hierarchical.md` | Final plan from the hierarchical run |
| `outputs/crew_log.txt`, `outputs/crew_log_hierarchical.txt` | CrewAI log files |
| `outputs/run_summary.json`, `outputs/run_summary_hierarchical.json` | Time and token usage |
| `outputs/callback_events.txt` | Everything the callbacks printed |
| `outputs/crew_verbose_hierarchical.txt` | Verbose output of the hierarchical run, box borders removed |
| `screenshots/` | Verbose output and final plan for both runs |

## Results
Both runs: Google Colab, user `root`, 12 Dec 2026, model `groq/openai/gpt-oss-120b`.

| Process | Time (s) | Total tokens | Requests | Plan file | Notes |
|---|---|---|---|---|---|
| Sequential | 8.1 | 14,565 | 9 | `outputs/riya_plan.md` | Each worker did its own task. Words per task: 71, 243, 875 |
| Hierarchical | 43.6 | 75,176 | 42 | `outputs/riya_plan_hierarchical.md` | Placement Officer delegated 3 times, once per task, and sent nothing back for a redo. One 27 s wait for the Groq rate limit. Words per task: 96, 276, 1063 |

`task_callback` reports "finished by Placement Officer" for every hierarchical task, because CrewAI records the manager as the agent of each task. The delegation shows in `outputs/crew_verbose_hierarchical.txt` as `Tool: delegate_work_to_coworker` lines followed by the worker's name (each call prints the line twice, when it starts and when it completes).

### Screenshots
Each screenshot shows `whoami` (root, the Colab user) and the date.
- `screenshots/sequential_verbose.jpg`: start of the sequential run with the verbose output
- `screenshots/sequential_plan.jpg`: callback lines, run summary and the start of the plan
- `screenshots/hierarchical_delegation.jpg`: the Placement Officer handing each task to a worker
- `screenshots/hierarchical_plan.jpg`: hierarchical run summary and the start of its plan

## Comparison of the two processes
Both processes produced a full 14-day plan with the high-priority gaps first and a mock interview on Day 14. The sequential run was much cheaper: 8.1 seconds and 14,565 tokens against 43.6 seconds and 75,176 tokens for the hierarchical run, about five times the tokens. The extra cost comes from the manager. It reads each task, writes a brief for a worker, reads the answer and checks it, so every task needs several more model calls (42 requests against 9). The hierarchical plan was more practical. It used real sample datasets (Chinook and Titanic), added a mini-project and a GitHub portfolio day, and put the BI tool in the high-priority group. It also had one mistake: the Skill Gap Advisor marked communication as "already has" although the profile says nothing about it, the manager accepted that without checking, and the plan has no communication practice. The sequential plan kept communication and gave statistics two days. Delegation was visible in the verbose log as three "delegate work to coworker" calls, one for each task. In my first hierarchical run the manager wrote every answer itself, and it only delegated after its backstory told it to.

## Learnings
- A manager agent does not delegate just because the process is hierarchical. It answered all three tasks itself until its backstory told it to use the delegate tool for every task.
- Hierarchical runs cost far more tokens, so on a free API tier they hit rate limits. Capping answer length and waiting on a rate-limit error made the run finish.
- Hosted model lists change. Groq had removed the model I planned to use, so the model name should be a setting, not fixed in the code.
