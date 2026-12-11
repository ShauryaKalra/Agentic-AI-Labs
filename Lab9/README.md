# Lab 9: Building a RAG System with LangChain and a Vector Database

Subject: Agentic AI (BDA403-6N)  
Student: Shaurya Kalra  
Registration number: 24215223

## Application: CampusBot document assistant
Students ask the same questions about library rules, exam rules and internships again and again, and the answers are buried in long PDFs. CampusBot answers from those documents only, cites the file and page for every fact, and says "I could not find this in the documents" when the answer is not there.

## Documents
Three official public PDFs. None of them holds any student's personal data.

| File | What it is | Source |
|---|---|---|
| `christ_student_handbook_2024_25.pdf` | CHRIST University student handbook: library, attendance, conduct, academic rules | [wpcu.christuniversity.in](https://wpcu.christuniversity.in/wp-content/uploads/2025/01/student-handbook_20241010121954.pdf) |
| `christ_ese_instructions_march_2026.pdf` | Instructions to students for the end semester exams | [christuniversity.in](https://christuniversity.in/uploads/userfiles/file/Instruction%20to%20students%20ESE%20-%20MARCH%202026%20(1).pdf) |
| `aicte_internship_policy.pdf` | AICTE internship policy: credits, hours, activity points | [aicte.gov.in](https://aicte.gov.in/sites/default/files/AICTE%20Internship%20Policy.pdf) |

`python download_docs.py` saves them in `docs/`. The PDFs are not committed (they belong to the publishers), so `docs/*.pdf` is in `.gitignore`.

## Pipeline
![RAG pipeline](pipeline.png)

| Step | What the code does | Function |
|---|---|---|
| Load | `PyPDFLoader` makes one Document per page. Metadata is cut down to the file name and a 1-based page number, for citations | `load_documents` |
| Split | `RecursiveCharacterTextSplitter`, chunk_size 800, chunk_overlap 100. It tries paragraph breaks first, then lines, sentences and words | `split_documents` |
| Embed | `sentence-transformers/all-MiniLM-L6-v2` through `HuggingFaceEmbeddings`. Free, runs on the laptop, 384 numbers per chunk | `make_embeddings` |
| Store | Chroma saved in `chroma_db/`, cosine distance. If the collection already has vectors it is reused without embedding again | `get_store` |
| Retrieve | `store.as_retriever(search_type="similarity", k=4)`, or MMR with fetch_k = 4k | `make_retriever` |
| Generate | retriever, then prompt, then Gemini (temperature 0), then `StrOutputParser` | `make_chain` |

The prompt tells the model to answer only from the context, to cite every fact as [file name, page N], and to reply exactly "I could not find this in the documents." when the context has no answer. Each chunk goes into the prompt with its file and page in front of it, which is how the model knows what to cite.

## Installation and execution
Python 3.10 to 3.13. Works the same in Google Colab.
```bash
cd Lab9
pip install -r requirements.txt
cp .env.example .env          # then put your Gemini key in .env (never commit it)
python download_docs.py       # the three PDFs into docs/
python lab9_rag.py build      # Tasks 1 and 2: pages, chunks, sample chunk, embed, save, reload, top 3 search
python lab9_rag.py ask "What is the fine for a late library book?"
python lab9_rag.py evaluate   # Task 4: the 10 questions and 2 without RAG
python lab9_rag.py experiments   # Task 5: chunk size, k and MMR (60 model calls, use --pause on the free tier)
pytest -q                     # 9 offline tests, no key or download needed
```
The first `build` downloads the MiniLM model (about 90 MB) once. Later runs work offline until the Gemini call.

## Task 1 and 2 output
<!-- FILL from `python lab9_rag.py build`: -->
- Pages loaded: _fill_
- Chunks (800 / 100): _fill_
- Sample chunk: see `screenshots/build.png`
- Top 3 for "How many books can an undergraduate student borrow from the library?": _fill_ (file, page and distance for each)
- Second run printed "Reloaded ... no re-embedding": _fill_ (yes / no)

## Task 4: evaluation
`outputs/evaluation.md` is written by `python lab9_rag.py evaluate`. Paste its table here and check every Correct? value by hand: the script marks an answer correct when it holds the expected number or word and does not say "not found", and marks an out-of-document question correct only when it says "not found".

<!-- FILL: paste the table from outputs/evaluation.md -->
| # | Question | Expected answer | RAG answer | Source cited | Correct? (Y/N) |
|---|---|---|---|---|---|
| 1 | How many books can an undergraduate student borrow from the library at a time? | Two books (postgraduates four) | _fill_ | _fill_ | _fill_ |
| 2 | What is the fine for returning a library book late? | Rs. 5 per day | _fill_ | _fill_ | _fill_ |
| 3 | For how many days can a borrowed library book be kept? | 14 days | _fill_ | _fill_ | _fill_ |
| 4 | What are the library timings? | Monday to Saturday, 8 am to 9 pm | _fill_ | _fill_ | _fill_ |
| 5 | How early should students report before an end semester exam? | 15 minutes | _fill_ | _fill_ | _fill_ |
| 6 | When is a student not allowed to leave the exam hall? | First 45 and last 15 minutes | _fill_ | _fill_ | _fill_ |
| 7 | AICTE: how many hours of work make one credit? | At least 40 to 45 hours | _fill_ | _fill_ | _fill_ |
| 8 | What is the campus Wi-Fi password? | Not in the documents | _fill_ | _fill_ | _fill_ |
| 9 | Which company gave the highest placement package in 2025? | Not in the documents | _fill_ | _fill_ | _fill_ |
| 10 | What is on the canteen menu on Friday? | Not in the documents | _fill_ | _fill_ | _fill_ |

**Accuracy: _fill_ / 10**

The expected answers come from the PDFs. Check each one against the page the model cites before you submit, since a newer version of a PDF can change a number.

### Without RAG
<!-- FILL from the second table in outputs/evaluation.md -->
| Question | With RAG | Gemini alone |
|---|---|---|
| How many books can an undergraduate borrow? | _fill_ | _fill_ |
| What are the library timings? | _fill_ | _fill_ |

## Task 5: retrieval experiments
<!-- FILL: paste outputs/experiments.md -->
| Setting | chunk_size | k | Search | Accuracy | Questions wrong |
|---|---|---|---|---|---|
| chunk 400 | 400 | 4 | similarity | _fill_ | _fill_ |
| chunk 800 (baseline) | 800 | 4 | similarity | _fill_ | _fill_ |
| chunk 1500 | 1500 | 4 | similarity | _fill_ | _fill_ |
| k = 2 | 800 | 2 | similarity | _fill_ | _fill_ |
| k = 8 | 800 | 8 | similarity | _fill_ | _fill_ |
| MMR, k = 4 | 800 | 4 | mmr | _fill_ | _fill_ |

Each chunk size has its own Chroma collection (`campus_docs_cs400`, `cs800`, `cs1500`), so changing the size never mixes old and new chunks.

## Why RAG reduces hallucination
<!-- FILL: 150 to 200 words in your own words, using your results. Points to cover:
1. Without RAG, what did Gemini say for the two questions? Did it guess a number for this college?
2. With RAG the answer has to come from retrieved text, and the citation lets you check it on the page.
3. The not-found rule: what happened on questions 8 to 10?
4. What still goes wrong: a fact split across two chunks, a table PyPDF reads badly, a wrong chunk retrieved. Use your experiment table: which setting failed which question and why. -->

## Files
| File | What it holds |
|---|---|
| `lab9_rag.py` | Loading, splitting, embeddings, Chroma, the chain, evaluation and experiments |
| `download_docs.py` | Downloads the three public PDFs into `docs/` |
| `eval_questions.json` | The 10 test questions, expected answers and grading keywords |
| `test_lab9.py` | 9 offline tests with a fake embedding and a fake chat model |
| `pipeline.png`, `pipeline.dot` | Pipeline diagram |
| `outputs/` | evaluation and experiment tables (made by your run) |
| `screenshots/` | build, ask, evaluate and experiment runs |
| `.env.example` | The two settings; copy to `.env` |

## Security
`.env` and `chroma_db/` are in `.gitignore`. No key is written in any file. The documents are public and hold no personal data.

## Limitations
- PyPDF reads tables as plain text, so a fact inside a table can lose its row and column.
- The automatic grade is a first pass by keyword. It is checked by hand.
- MiniLM is small and English-only. A larger embedding model would retrieve better but needs more memory.
