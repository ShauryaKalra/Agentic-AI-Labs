# Lab 6 run guide (Mac)

Everything runs on your Mac. No API key is needed.

## 1. Install Ollama and the model (once)
1. Download Ollama for macOS from https://ollama.com/download, open the app and leave it running (it sits in the menu bar).
2. In Terminal:
   ```bash
   ollama pull llama3.2          # about 2 GB
   ollama run llama3.2 "Say hi"  # quick check, should print a reply
   ```

## 2. Python environment (once)
CrewAI needs Python 3.10 to 3.13. Check with `python3 --version`.
```bash
cd path/to/Agentic-AI-Labs/Lab6
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q          # 4 offline tests, should say "4 passed"
```

## 3. Run both crews
Before each run, type `whoami` so your username shows in the screenshot.
```bash
whoami && date
python lab6_crew.py --process sequential
```
Screenshot (Cmd + Shift + 4) the verbose agent output and the final plan. Save as `screenshots/sequential_verbose.png` and `screenshots/sequential_plan.png`.

```bash
whoami && date
python lab6_crew.py --process hierarchical
```
Screenshot the lines where the Placement Officer delegates ("Delegate work to coworker") and the final plan. Save as `screenshots/hierarchical_delegation.png` and `screenshots/hierarchical_plan.png`.

After both runs, `outputs/` holds riya_plan.md, riya_plan_hierarchical.md, crew_log.txt, crew_log_hierarchical.txt, run_summary.json, run_summary_hierarchical.json and callback_events.txt.

If llama3.2 loops or a run stops with an error, run it again. Small local models are not always steady, and a second run usually works.

## 4. Report and ZIP
1. Fill the report doc: paste the screenshots, the plan, the numbers from run_summary*.json, the comparison and the learnings.
2. Download it as PDF to `report/24215223_Shaurya_Lab6_Report.pdf`.
3. Build the ZIP:
   ```bash
   python make_submission_zip.py
   ```
   This makes `24215223_Shaurya_Lab6.zip` with lab6_crew.py, outputs/ and the report.
4. Fill the `_fill_` spots in README.md with the same numbers and text, then push the Lab6 folder to GitHub. `.venv/` and the ZIP should not be pushed.
