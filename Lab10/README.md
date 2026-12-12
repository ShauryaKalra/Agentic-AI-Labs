# Lab 10: Systematic Prompt Engineering with Evaluation Rubrics

Subject: Agentic AI (BDA403-6N)  
Student: Shaurya Kalra  
Registration number: 24215223

## Application: CampusBot quiz generator
CampusBot writes a 5-question MCQ quiz on any syllabus topic for 6th-semester students. Every question needs 4 options, exactly one correct answer, a one-line explanation and a difficulty level, and the whole quiz has to come back as JSON so another program can use it.

Instead of judging the prompt by feel, I wrote five prompt versions that each add one technique, ran every version on the same test set, and measured the outputs three ways: Python checks, my own rubric scores and an LLM-as-judge.

Models: Groq's free tier through its OpenAI compatible endpoint. The quizzes come from `openai/gpt-oss-120b` at temperature 0.7, and the judge is a different model, `openai/gpt-oss-20b`, at temperature 0, so it isn't marking its own work. Both run with low reasoning effort and 20 seconds between calls to stay inside the free tokens-per-minute limit. `GROQ_MODEL` and `JUDGE_MODEL` change them, and a Gemini key still works as a fallback.

## Task 1: test set and rubric

### Test topics
Five topics from Units 3 to 5, each one something I built in an earlier lab, so I can check the answers myself.

| # | Topic | Why it is a good test |
|---|---|---|
| 1 | CrewAI sequential and hierarchical processes | Two processes that are easy to mix up, good for distractors (Lab 6) |
| 2 | Behaviour trees: selectors, sequences and decorators | Exact rules (what a selector returns on failure), so wrong answers are clear (Lab 7) |
| 3 | Retrieval-augmented generation (RAG) with a vector database | A pipeline with many steps and parameters (chunk size, k, MMR) (Lab 9) |
| 4 | Control barrier functions for safe agent actions | Has maths (h(x) >= 0), so the model can get it subtly wrong (Lab 8) |
| 5 | Multi-agent group chat in AutoGen | Speaker selection and termination rules, easy to make vague questions on (Lab 5) |

### Evaluation rubric
Each criterion is scored 1 to 5. Scores of 2 and 4 sit between the descriptions. The same text is in `rubric.md`, which is also pasted into the judge prompt, so the judge and I use exactly the same rubric.

| Criterion | 1 | 3 | 5 |
|---|---|---|---|
| **Correctness**: is the marked answer right and the explanation true? | Two or more questions have a wrong answer key or a false explanation | One wrong or arguable answer, or an explanation that does not match its answer | Every answer is right and every explanation agrees with it |
| **One correct option and good distractors** | Several questions have two defensible answers, or silly off-topic wrong options | One answer each, but some wrong options can be ruled out without knowing the topic | One answer each, and every wrong option is a mistake a student could really make |
| **Clarity** | Questions are vague, ambiguous or full of errors | Mostly clear, one or two need rereading | Every question is short, precise and unambiguous |
| **Difficulty matches the label** | Labels missing, or most do not match the question | Labels present but two clearly wrong, or all five at one level | Every label fits and the quiz has a sensible mix |
| **Format**: valid JSON, all fields present | Not JSON (for example a plain-text quiz) or cannot be parsed | Parses, but a field is missing or renamed, or it has extra text or code fences | Exact schema: 5 questions, options A to D, one-letter answer, explanation, difficulty |

## Task 2: prompt versions
All five are in `prompts/`. `{topic}` is replaced by each test topic. Each version is the previous one plus one technique, so any change in the scores comes from that technique.

| Version | Technique added | What changed in the prompt | Why |
|---|---|---|---|
| v1 | Baseline (zero-shot) | One plain sentence: "Create a 5-question multiple-choice quiz on {topic}." | Starting point to measure everything against |
| v2 | + Role and audience | "You are a university examiner ..." and who the students are and what they already know | Should set the level and tone of the questions |
| v3 | + Constraints and output format | Rules (exactly 5 questions, 4 options A to D, one correct answer, believable distractors, a mix of difficulties) and the exact JSON schema, with "only JSON, no code fences" | v1 and v2 give no format, so nothing checks automatically; the rules also target the distractor and difficulty criteria |
| v4 | + Few-shot example | One complete sample question in the exact format, on a different topic (PEAS) so it cannot leak an answer | A worked example shows field names, answer style and explanation length better than a description |
| v5 | + Self-check | Five checks the model goes through silently before replying: one correct option, answer letter matches, real distractors, honest difficulty labels, valid JSON | Targets the errors that remained in v4: wrong answer keys and broken JSON |

## Task 3: runs and automatic checks
`python lab10_prompts.py run` runs every version on every topic 3 times: 5 x 5 x 3 = 75 outputs at temperature 0.7, saved one row at a time to `results.csv` (`version, topic, run, output`, plus model, temperature, time taken and timestamp). If a call fails or the free quota runs out, running the command again continues from where it stopped.

`python lab10_prompts.py check` scores every output with Python (`check_output` in `lab10_prompts.py`):

| Check | Passes when |
|---|---|
| Valid JSON | `json.loads` works. A ```json code fence around the JSON is stripped first (a program reading the quiz would do the same), but it is recorded in the `code_fence` column |
| Exactly 5 questions | the `questions` list has 5 items |
| 4 options each | every question has 4 options, none blank, none repeated |
| Exactly one answer that matches an option | `answer` is a single value (not a list) and matches one option, by letter or by its exact text |
| All fields (extra) | every question also has question text, an explanation and a difficulty of easy, medium or hard |

An output **passes** when the first four checks (the ones in the brief) all pass. Per-output results are in `outputs/auto_checks.csv`.

## Task 4: human scoring and LLM-as-judge
- **4a, my scores.** `python lab10_prompts.py score-sheet` writes `outputs/to_score.md` with run 1 of every version and topic (25 outputs). I scored each one with the rubric in `human_scores.csv`.
- **4b, the judge.** `prompts/judge.txt` gives the model the full rubric, tells it to work out each answer itself instead of trusting the quiz's answer key, and asks for a score from 1 to 5 and a one-sentence reason for every criterion, as JSON. `python lab10_prompts.py judge` scores the same 25 outputs at temperature 0 and saves `outputs/judge_scores.csv`.
- **4c, comparison.** `python lab10_prompts.py compare` lines up my scores with the judge's and saves `outputs/human_vs_judge.csv`, sorted by the biggest disagreement.

- Outputs where the judge and I differ by more than 1 point on at least one criterion: 16 of 25
- Outputs where our average scores differ by more than 1 point: 5 of 25
- Judge minus my score, on average: +0.37, so the judge is a bit more generous. We gave the exact same score on 44.8% of criterion scores.
- Example where the judge was wrong: v3, CrewAI, run 1. The judge gave correctness 5 and said "All answers and explanations are accurate." But q2's `sub_crew` field, q3's `RouterAgent`, q4's `continue_on_error` and q5's `parallel=True` are not CrewAI features. Real CrewAI uses `Process.sequential` or `Process.hierarchical` with a `manager_llm` or `manager_agent`. I gave it 1.

## Task 5: results and analysis

### Results table
Filled in by `python lab10_prompts.py report` from `results.csv`, `human_scores.csv` and `outputs/judge_scores.csv`. Consistency is the number of topics where all 3 runs got the same pass or fail result, and the spread is the average standard deviation of the number of checks passed (0 to 5) across the 3 runs, so 0 means the 3 runs behaved the same.

<!-- RESULTS_TABLE:START -->
| Version | Technique | Auto-check pass rate | Avg human score (1-5) | Avg judge score (1-5) | Consistency across 3 runs |
|---|---|---|---|---|---|
| v1 | Baseline | 0% (15 outputs) | 2.32 | 3.24 | 5/5 topics same result in all 3 runs, spread 0.00 |
| v2 | + Role and audience | 0% (15 outputs) | 2.56 | 2.92 | 5/5 topics same result in all 3 runs, spread 0.00 |
| v3 | + Constraints and JSON schema | 100% (15 outputs) | 4.08 | 4.52 | 5/5 topics same result in all 3 runs, spread 0.00 |
| v4 | + Few-shot example | 100% (15 outputs) | 3.80 | 3.56 | 5/5 topics same result in all 3 runs, spread 0.00 |
| v5 | + Self-check | 100% (15 outputs) | 3.76 | 4.12 | 5/5 topics same result in all 3 runs, spread 0.00 |
<!-- RESULTS_TABLE:END -->

### Chart
![Average score per version](score_by_version.png)

Left: average rubric score per version, mine and the judge's. Right: share of the 15 outputs per version that pass all four automatic checks.

### Analysis
The biggest jump came from v3, the constraints and JSON schema. The pass rate went from 0% to 100% and my average went from 2.56 to 4.08. v1 and v2 never returned JSON, so they scored 1 on format and difficulty every time.

The role in v2 barely helped: 2.32 to 2.56 for me, and the judge's average actually dropped from 3.24 to 2.92. The few-shot example (v4) and the self-check (v5) didn't help either. Both kept the 100% pass rate, but my average slipped to 3.80 and 3.76. A self-check can't fix facts the model doesn't know.

Two failures kept coming up. First, no structure: v1, RAG, run 1 came back as a markdown table with a separate answer key, so a program can't read it. Second, invented APIs: v5, CrewAI, run 1 is valid JSON, but every answer is a made-up feature like TaskScheduler or output_to_child. The format got better, the facts didn't.

I'd use v3. It has the best human and judge scores (4.08 and 4.52), a 100% pass rate, the same result in all 3 runs, and at 182 words it is half the length of v5 (370), so fewer tokens per call. For CrewAI and AutoGen it still needs the real docs in the prompt.

The judge, gpt-oss-20b, is from the same family as the quiz model and was 0.37 points more generous than me on average. It gave v3 CrewAI a 5 for correctness even though most answers are invented.

## Installation and execution
Python 3.10 or later. Works the same in Google Colab. Step by step instructions are in [RUN_GUIDE.md](RUN_GUIDE.md).
```bash
cd Lab10
pip install -r requirements.txt
cp .env.example .env                     # then put your Groq key in .env (never commit it)
python lab10_prompts.py run              # Task 3: 75 calls, roughly half an hour with the 20 s pause
python lab10_prompts.py check            # Task 3: pass rate per version
python lab10_prompts.py score-sheet      # Task 4a: outputs/to_score.md, then fill human_scores.csv
python lab10_prompts.py judge            # Task 4b: 25 judge calls
python lab10_prompts.py compare          # Task 4c
python lab10_prompts.py report           # Task 5: table into this README, score_by_version.png
pytest -q                                # 21 offline tests with a fake model, no key needed
```

## Files
| File | What it holds |
|---|---|
| `lab10_prompts.py` | Topics, runs, automatic checks, judge, comparison, results table and chart |
| `lab10_colab.ipynb` | The same steps in Google Colab, with the key from Colab secrets |
| `prompts/v1.txt` to `prompts/v5.txt` | The five prompt versions |
| `prompts/judge.txt` | The LLM-as-judge prompt (the rubric is inserted from `rubric.md`) |
| `rubric.md` | The 5-criterion rubric with level descriptions |
| `results.csv` | All 75 outputs: version, topic, run, output |
| `human_scores.csv` | My rubric scores for the 25 scored outputs |
| `score_by_version.png` | Task 5 chart |
| `outputs/auto_checks.csv` | Every check for every output |
| `outputs/to_score.md` | The 25 outputs laid out for hand scoring |
| `outputs/judge_scores.csv` | Judge scores, reasons and raw replies |
| `outputs/human_vs_judge.csv` | Side by side scores and differences |
| `outputs/summary.csv`, `outputs/results_table.md` | The results table |
| `test_lab10.py` | Offline tests: prompt files, every check, resumable runs, retries, judge parsing, the full pipeline on mock outputs |

## Security
The key is read from `GROQ_API_KEY` in `.env`, which is in `.gitignore` here and at the repository root. It is never printed or written to any output file.
