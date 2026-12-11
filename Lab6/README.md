# Lab 6: Implementing CrewAI Role-Based Agents with Task Coordination

Subject: Agentic AI (BDA403-6N), Unit 3  
Student: Shaurya Kalra  
Registration number: 24215223

## Application: Placement Preparation Crew
Riya is a final-year student who wants a Data Analyst job. She knows Python basics, SQL basics and Excel. A crew of agents reads a Data Analyst job post, finds the gaps in her profile and writes a 2-week placement plan.

The model is `llama3.2` running locally in Ollama, so no API key is needed.

## Agent and task design
| Agent | Role | Goal | Task | Context received |
|---|---|---|---|---|
| Job Market Analyst | Reads the job post | Pick the 5 most important skills, in order | Extract top skills from `{job_post}` | None (only the job post input) |
| Skill Gap Advisor | Career mentor | Compare the skills with the profile and rank the gaps | Find skill gaps against `{profile}` | Job Market Analyst's output |
| Study Plan Coach | Study planner | Turn the gaps into a 14-day plan | Write the 2-week plan, saved to `riya_plan.md` | Skill Gap Advisor's output |
| Placement Officer | Manager (hierarchical run only) | Give each task to the right member and check the work | Assigns and reviews all three tasks | Everything the workers return |

- All three workers have `allow_delegation=False` and `verbose=True`. `max_iter=3` stops a small local model from looping.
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
| `screenshots/` | Verbose output and final plan for both runs |

## Results
<!-- FILL AFTER RUNNING: copy the numbers from outputs/run_summary*.json -->
| Process | Time (s) | Total tokens | Plan file | Notes |
|---|---|---|---|---|
| Sequential | _fill_ | _fill_ | `outputs/riya_plan.md` | _fill_ |
| Hierarchical | _fill_ | _fill_ | `outputs/riya_plan_hierarchical.md` | _fill_ |

### Screenshots
<!-- FILL: add your own screenshots, they must show your username or a timestamp -->
- `screenshots/sequential_verbose.png`
- `screenshots/sequential_plan.png`
- `screenshots/hierarchical_delegation.png`
- `screenshots/hierarchical_plan.png`

## Comparison of the two processes
<!-- FILL AFTER RUNNING: 150 to 200 words. Answer from what you saw:
1. Which process gave the better plan? (all 14 days present? gaps covered in priority order?)
2. Which took longer? (seconds and tokens from the table above)
3. Where did you see delegation? (STEP lines for the Placement Officer, "Delegate work to coworker" in the verbose output)
4. Any problems with llama3.2 as a manager (looping, skipping a worker, answering itself) -->

## Learnings
<!-- FILL: two or three points from your own runs -->
