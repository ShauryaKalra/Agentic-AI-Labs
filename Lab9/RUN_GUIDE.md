# Lab 9 run guide (Mac)

Needs your Gemini API key in `Lab9/.env` (Git ignores it). The embedding model runs on your Mac and downloads once (about 90 MB).

## 1. Setup (once)
```bash
cd ~/Agentic-AI-Labs && git pull
cd Lab9
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
pytest -q                       # 9 offline tests, should say 9 passed
cp .env.example .env && open -e .env
python download_docs.py         # the three public PDFs into docs/
```
In TextEdit replace `your-key-here` with your key and save. If a PDF does not download, open its link from the README in your browser and save it into `Lab9/docs/` with the file name the script printed.

## 2. Tasks 1 and 2: load, split, embed, persist
```bash
whoami && date && python lab9_rag.py build
```
Screenshot the page and chunk counts, the sample chunk and the top 3 results. Run it a second time to show "Reloaded ... no re-embedding".

## 3. Task 3: one question
```bash
python lab9_rag.py ask "What is the fine for returning a library book late?"
```

## 4. Task 4: evaluation
```bash
python lab9_rag.py evaluate
```
Writes `outputs/evaluation.md`. Open each cited page and check the answer, then fix any Y or N the script got wrong.

## 5. Task 5: experiments
```bash
python lab9_rag.py experiments --pause 5
```
This makes 60 model calls, so it takes a while on the free tier. If you hit the daily limit, run part of it with `--only "chunk"` and the rest later with `--only "k ="` and `--only "MMR"`.

## 6. Fill and push
1. Copy the tables from `outputs/evaluation.md` and `outputs/experiments.md` into README.md, plus the build numbers.
2. Write the 150 to 200 word paragraph from your own results.
3. Push:
```bash
git add README.md outputs screenshots && git commit -m "Lab 9 run results" && git push
```
`git status` should not list `.env`, `chroma_db/` or the PDFs.

Then paste https://github.com/ShauryaKalra/Agentic-AI-Labs/tree/main/Lab9 in Classroom and turn it in.
