# Lab 10 run guide (Mac)

Due Dec 21. Commits after the due date do not count, so push before then. About an hour in total: half an hour of the script running, plus your own scoring.

## 1. Gemini key (once)
1. Go to aistudio.google.com, sign in, click **Get API key** and create a free key.
2. While you are there, copy the exact name of a free Flash model from the model list (for example `gemini-3.6-flash`).

## 2. Python environment (once)
```bash
cd path/to/Agentic-AI-Labs
git pull                      # get the Lab10 folder
cd Lab10
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q                     # should say "18 passed"
cp .env.example .env
open -e .env                  # paste your key after GEMINI_API_KEY=, and set GEMINI_MODEL if the name differs
```
`.env` is ignored by Git, so the key never gets pushed. Check with `git status`: `.env` must not show up.

## 3. Task 3: the 75 runs
```bash
python lab10_prompts.py run
```
It prints one line per output, `[12/75] v1 | ... | run 3: 2140 chars`, and saves each one to `results.csv` straight away. If it stops (quota, Wi-Fi, laptop sleep), run the same command again and it carries on. If the free daily quota runs out, try again the next day, or switch `GEMINI_MODEL` to a Flash-Lite model.

Then:
```bash
python lab10_prompts.py check
```
This prints the pass rate per version. Take a screenshot.

## 4. Task 4: scoring
1. Make the score sheet:
   ```bash
   python lab10_prompts.py score-sheet
   ```
2. Open `outputs/to_score.md` and `rubric.md` side by side. For each of the 25 quizzes, give 1 to 5 on the five criteria and type the numbers into `human_scores.csv` (Numbers or Excel is fine, but save it as CSV). Use the `notes` column for anything you notice, like "Q3 has two right answers". Score before you look at the judge's scores, so you are not influenced.
3. Run the judge and the comparison:
   ```bash
   python lab10_prompts.py judge      # 25 calls
   python lab10_prompts.py compare
   ```
4. `compare` prints how many outputs differ by more than 1 point, and the three biggest disagreements with the judge's reason. Open those quizzes in `outputs/to_score.md`, pick one where the judge was clearly wrong, and write it into the Task 4 section of README.md.

## 5. Task 5: table, chart, analysis
```bash
python lab10_prompts.py report
```
This writes the results table into README.md and saves `score_by_version.png`. Then write the 200 to 250 word analysis in README.md where it says `_fill_`, and fill the Task 4 numbers from `outputs/human_vs_judge_summary.json`.

## 6. Push and submit
```bash
cd ..                          # back to the repo root
git status                     # .env and .venv must NOT be listed
git add Lab10
git commit -m "Lab 10: results, scores and analysis"
git push
```
Open the repo on GitHub, go into the Lab10 folder, copy that page's link, paste it in Classroom and click Turn in.
