# Lab 9: Building a RAG System with LangChain and a Vector Database

Subject: Agentic AI (BDA403-6N)  
Student: Shaurya Kalra  
Registration number: 24215223

## Application: CampusBot document assistant
Students ask the same questions about library rules and exam rules again and again, and the answers are buried in long PDFs. CampusBot answers from those documents only, cites the file and page for every fact, and says "I could not find this in the documents" when the answer is not there.

## Documents
Two official public PDFs. None of them holds any student's personal data.

| File | What it is | Source |
|---|---|---|
| `christ_student_handbook_2022_23.pdf` | CHRIST University student handbook 2022-23 (249 pages): campuses, library, attendance, conduct, academic rules | [christuniversity.in](https://christuniversity.in/uploads/centers/IQAC/handbook_22_23_20220915103252.pdf) |
| `christ_ese_instructions_march_2026.pdf` | Instructions to students for the end semester exams | [christuniversity.in](https://christuniversity.in/uploads/userfiles/file/Instruction%20to%20students%20ESE%20-%20MARCH%202026%20(1).pdf) |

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
python download_docs.py       # the two PDFs into docs/
python lab9_rag.py build      # Tasks 1 and 2: pages, chunks, sample chunk, embed, save, reload, top 3 search
python lab9_rag.py ask "What is the fine for a late library book?"
python lab9_rag.py evaluate   # Task 4: the 10 questions and 2 without RAG
python lab9_rag.py experiments   # Task 5: chunk size, k and MMR (60 model calls, use --pause on the free tier)
pytest -q                     # 9 offline tests, no key or download needed
```
The first `build` downloads the MiniLM model (about 90 MB) once. Later runs work offline until the Gemini call.

## Task 1 and 2 output
Run in Google Colab on Dec 12, 2026 (screenshots `screenshots/build_1.jpg` and `screenshots/build_2.jpg`).
- Pages loaded: 250 from 2 files (249 handbook pages and 1 exam instruction page)
- Chunks (800 / 100): 608
- Sample chunk: handbook page 135, see `screenshots/build_1.jpg`
- Top 3 for "How many books can an undergraduate student borrow from the library?": handbook page 57 (distance 0.432), handbook page 58 (0.510), handbook page 27 (0.561)
- Second run printed "Reloaded 608 vectors from chroma_db/ (chunk size 800), no re-embedding.": yes

## Task 4: evaluation
`outputs/evaluation.md` is written by `python lab9_rag.py evaluate`. Paste its table here and check every Correct? value by hand: the script marks an answer correct when it holds the expected number or word and does not say "not found", and marks an out-of-document question correct only when it says "not found".

Model: gemini-3.1-flash-lite, chunk_size 800, overlap 100, k 4, similarity search (screenshot `screenshots/evaluation.jpg`).

| # | Question | Expected answer | RAG answer | Source cited | Correct? (Y/N) |
|---|---|---|---|---|---|
| 1 | How many books can an undergraduate student borrow from the library at a time? | Two books (postgraduates can borrow four). | Undergraduate students can borrow two books at a time [christ_student_handbook_2022_23.pdf, page 57]. | christ_student_handbook_2022_23.pdf p57 | Y |
| 2 | What is the fine for returning a library book late? | Rs. 5 per day. | For all late return of books, a fine of Rs.5/- per day is charged [christ_student_handbook_2022_23.pdf, page 57]. | christ_student_handbook_2022_23.pdf p57 | Y |
| 3 | For how many days can a borrowed library book be kept? | 14 days for undergraduates and postgraduates. | The reading time for borrowed books is as follows: * Undergraduate and postgraduate students: 14 days [christ_student_handbook_2022_23.pdf, page 57] * Law students: 7 days [christ_student_handbook_2022_23.pdf, page 57] * MPhil, PhD, and Postdoctoral scholar... | christ_student_handbook_2022_23.pdf p57 | Y |
| 4 | What are the library timings? | Monday to Saturday, 8:00 am to 9:00 pm. | The library circulation timings are from 08.30 am to 08.30 pm, Monday through Saturday [christ_student_handbook_2022_23.pdf, page 57]. | christ_student_handbook_2022_23.pdf p57 | N |
| 5 | How early should students report to the hall before an end semester exam? | 15 minutes before the exam starts. | Students must report to the Examination Hall 15 minutes before the commencement of the examinations [christ_ese_instructions_march_2026.pdf, page 1]. | christ_ese_instructions_march_2026.pdf p1 | Y |
| 6 | When is a student not allowed to leave the exam hall? | In the first 45 minutes and the last 15 minutes of the exam. | You are not permitted to leave the Examination Hall during the first 45 minutes and the last 15 minutes of the examination [christ_ese_instructions_march_2026.pdf, page 1]. | christ_ese_instructions_march_2026.pdf p1 | Y |
| 7 | For how many days can MPhil and PhD scholars keep borrowed library books? | 21 days. | MPhil and PhD scholars can borrow books for 21 days only [christ_student_handbook_2022_23.pdf, page 57]. | christ_student_handbook_2022_23.pdf p57 | Y |
| 8 | What is the campus Wi-Fi password? | Not in the documents. | I could not find this in the documents. | none | Y |
| 9 | Which company gave the highest placement package in 2025? | Not in the documents. | I could not find this in the documents. | none | Y |
| 10 | What is on the canteen menu on Friday? | Not in the documents. | I could not find this in the documents. | none | Y |

**Accuracy: 9 / 10**

Checked by hand. Question 4 is wrong: the model answered with the circulation desk hours on page 57 (08.30 am to 08.30 pm), but the hours of the library itself are on page 43 (08.00 am to 09.00 pm, Monday to Saturday). The retriever never brought back page 43.

The expected answers come from the PDFs. Check each one against the page the model cites before you submit, since a newer version of a PDF can change a number.

### Without RAG
| Question | With RAG | Gemini alone |
|---|---|---|
| How many books can an undergraduate borrow? | Two books at a time [handbook, page 57] | Did not give a number. It asked which university or library was meant and listed how policies differ between kinds of library. |
| What are the library timings? | 08.30 am to 08.30 pm, Monday to Saturday [handbook, page 57] (circulation hours, see above) | Did not give a time. It asked which library, in which city, and what kind of library. |

## Task 5: retrieval experiments
Model: gemini-3.1-flash-lite (screenshot `screenshots/experiments.jpg`).

| Setting | chunk_size | k | Search | Accuracy | Questions wrong |
|---|---|---|---|---|---|
| chunk 400 | 400 | 4 | similarity | 9/10 | 4 |
| chunk 800 (baseline) | 800 | 4 | similarity | 9/10 | 4 |
| chunk 1500 | 1500 | 4 | similarity | 8/10 | 4, 5 |
| k = 2 | 800 | 2 | similarity | 8/10 | 4, 5 |
| k = 8 | 800 | 8 | similarity | 9/10 | 4 |
| MMR, k = 4 | 800 | 4 | mmr | 8/10 | 4, 5 |

Question 4 failed in every setting because page 43 never ranked high enough. Question 5 failed with chunk 1500, k = 2 and MMR: the one-page exam instructions file was retrieved, but next to long handbook chunks (page 90 and others), and the model then said it could not find the answer.

Each chunk size has its own Chroma collection (`campus_docs_cs400`, `cs800`, `cs1500`), so changing the size never mixes old and new chunks.

## Why RAG reduces hallucination
<!-- DRAFT for Shaurya to check and put in his own words before submitting. -->
Without RAG, Gemini had no way to know which college I meant. For both test questions it did not invent a number; it asked which university or library I was talking about. That is safer than guessing, but it is still no answer. With RAG, the model can only use the chunks the retriever returns, and every fact comes with a file and page, so I could open page 57 and check that undergraduates really borrow two books. The not-found rule also worked: for the Wi-Fi password, the placement package and the canteen menu, the model said "I could not find this in the documents" instead of making something up. RAG does not remove every error. Question 4 failed in all six settings because the retriever picked the circulation desk hours on page 57 instead of the library hours on page 43, and the model gave a faithful answer from the wrong chunk. Question 5 failed with large chunks, k = 2 and MMR, where the short exam instructions page was pushed down by long handbook chunks. So RAG moves the risk from the model to retrieval, and retrieval settings need testing.

## Files
| File | What it holds |
|---|---|
| `lab9_rag.py` | Loading, splitting, embeddings, Chroma, the chain, evaluation and experiments |
| `download_docs.py` | Downloads the two public PDFs into `docs/` |
| `eval_questions.json` | The 10 test questions, expected answers and grading keywords |
| `test_lab9.py` | 9 offline tests with a fake embedding and a fake chat model |
| `pipeline.png`, `pipeline.dot` | Pipeline diagram |
| `outputs/` | evaluation and experiment tables (made by your run) |
| `screenshots/` | build, evaluate and experiment runs from Colab |
| `.env.example` | The two settings; copy to `.env` |

## Security
`.env` and `chroma_db/` are in `.gitignore`. No key is written in any file. The documents are public and hold no personal data.

## Limitations
- PyPDF reads tables as plain text, so a fact inside a table can lose its row and column.
- The automatic grade is a first pass by keyword. It is checked by hand.
- MiniLM is small and English-only. A larger embedding model would retrieve better but needs more memory.
