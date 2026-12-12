"""Lab 9: CampusBot document assistant, a RAG system with LangChain and Chroma.

Pipeline:
    PDFs in docs/ -> PyPDFLoader -> RecursiveCharacterTextSplitter
      -> all-MiniLM-L6-v2 embeddings (local, free) -> Chroma (saved in chroma_db/)
      -> retriever (k chunks) -> prompt -> Gemini -> StrOutputParser -> answer with citations

Run:
    python download_docs.py          # once: fetch the public PDFs into docs/
    python lab9_rag.py build         # Tasks 1 and 2: load, split, embed, persist, reload, search
    python lab9_rag.py ask "How many books can an undergraduate borrow?"
    python lab9_rag.py evaluate      # Task 4: 10 questions + 2 without RAG
    python lab9_rag.py experiments   # Task 5: chunk size, k, MMR
"""
from __future__ import annotations

import argparse
import json
import os
import re
import time
from pathlib import Path

from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_text_splitters import RecursiveCharacterTextSplitter

HERE = Path(__file__).resolve().parent
DOCS_DIR = HERE / "docs"
DB_DIR = HERE / "chroma_db"          # in .gitignore: never committed
OUT = HERE / "outputs"
NOT_FOUND = "I could not find this in the documents"

# ---------------------------------------------------------------------------
# Task 1: load and split
# ---------------------------------------------------------------------------
def load_documents(folder: Path = DOCS_DIR) -> list[Document]:
    """One Document per PDF page (or one per .txt file), with file name and page number."""
    from langchain_community.document_loaders import PyPDFLoader, TextLoader

    pages: list[Document] = []
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() == ".pdf":
            loaded = PyPDFLoader(str(path)).load()
        elif path.suffix.lower() in (".txt", ".md"):
            loaded = TextLoader(str(path), encoding="utf-8").load()
        else:
            continue
        for i, doc in enumerate(loaded):
            # Keep only what we need for citations: the file name (not the full
            # path of my laptop) and a 1-based page number as people count pages.
            page = doc.metadata.get("page", i)
            doc.metadata = {"source": path.name, "page": int(page) + 1}
            if doc.page_content.strip():       # skip blank and image-only pages
                pages.append(doc)
    if not pages:
        raise SystemExit(f"No documents found in {folder}. Run: python download_docs.py")
    return pages


def split_documents(pages: list[Document], chunk_size: int = 800, chunk_overlap: int = 100) -> list[Document]:
    """Split pages into overlapping chunks. Each chunk keeps its page's metadata.
    The splitter tries paragraph breaks first, then lines, then sentences, then words,
    so chunks end at natural places where possible."""
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    chunks = splitter.split_documents(pages)
    for i, c in enumerate(chunks):
        c.metadata["chunk_id"] = f"{c.metadata['source']}|p{c.metadata['page']}|{i}"
    return chunks


# ---------------------------------------------------------------------------
# Task 2: embeddings and the vector store
# ---------------------------------------------------------------------------
def make_embeddings():
    """Runs on this computer. Downloads the 90 MB model once, then works offline."""
    from langchain_huggingface import HuggingFaceEmbeddings

    return HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")


def get_store(chunks: list[Document] | None, embeddings, chunk_size: int = 800,
              persist_dir: Path = DB_DIR, verbose: bool = True):
    """Open the saved Chroma collection for this chunk size. If it is empty,
    embed the chunks and save them. If it already has vectors, reuse them
    WITHOUT embedding again (this is the persistence check for Task 2)."""
    from langchain_chroma import Chroma

    store = Chroma(
        collection_name=f"campus_docs_cs{chunk_size}",   # one collection per chunk size
        embedding_function=embeddings,
        persist_directory=str(persist_dir),
        collection_metadata={"hnsw:space": "cosine"},     # distance = 1 - cosine similarity
    )
    existing = store._collection.count()
    if existing:
        if verbose:
            print(f"Reloaded {existing} vectors from {persist_dir.name}/ (chunk size {chunk_size}), no re-embedding.")
        return store
    if chunks is None:
        raise SystemExit("The vector store is empty. Run: python lab9_rag.py build")
    start = time.perf_counter()
    for i in range(0, len(chunks), 256):                  # add in batches
        batch = chunks[i:i + 256]
        store.add_documents(batch, ids=[c.metadata["chunk_id"] for c in batch])
    if verbose:
        print(f"Embedded and saved {len(chunks)} chunks in {time.perf_counter() - start:.1f} s.")
    return store


# ---------------------------------------------------------------------------
# Task 3: the RAG chain
# ---------------------------------------------------------------------------
PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You are CampusBot, a student help assistant. Answer ONLY from the context below, "
     "which comes from official documents. Do not use outside knowledge.\n"
     "Every answer must cite its source as [file name, page N] for each fact.\n"
     f"If the context does not contain the answer, reply exactly: \"{NOT_FOUND}.\" "
     "and nothing else.\n\nContext:\n{context}"),
    ("human", "{question}"),
])


def format_docs(docs: list[Document]) -> str:
    """Put each chunk in the prompt with its file and page, so the model can cite it."""
    return "\n\n".join(
        f"[{d.metadata['source']}, page {d.metadata['page']}]\n{d.page_content}" for d in docs
    )


def make_llm(temperature: float = 0):
    from langchain_google_genai import ChatGoogleGenerativeAI

    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise SystemExit("GEMINI_API_KEY is not set (put it in .env or Colab Secrets).")
    return ChatGoogleGenerativeAI(model=os.getenv("GEMINI_MODEL", "gemini-3.6-flash"),
                                  temperature=temperature, api_key=key, max_retries=6)


def make_retriever(store, k: int = 4, search_type: str = "similarity"):
    kwargs = {"k": k}
    if search_type == "mmr":
        # MMR: fetch 4k candidates, then pick k that are relevant AND different
        # from each other, so the context is less repetitive.
        kwargs["fetch_k"] = 4 * k
    return store.as_retriever(search_type=search_type, search_kwargs=kwargs)


def make_chain(retriever, llm):
    """retriever -> prompt -> LLM -> output parser.
    Returns a dict with the answer AND the chunks used, for the evaluation table."""
    answer_chain = PROMPT | llm | StrOutputParser()
    return (
        {"docs": retriever, "question": RunnablePassthrough()}
        | RunnableLambda(lambda x: {
            "docs": x["docs"],
            "answer": answer_chain.invoke({"context": format_docs(x["docs"]), "question": x["question"]}),
        })
    )


# ---------------------------------------------------------------------------
# Task 4 and 5: evaluation
# ---------------------------------------------------------------------------
def load_questions() -> list[dict]:
    return json.loads((HERE / "eval_questions.json").read_text(encoding="utf-8"))


def grade(q: dict, answer: str) -> bool:
    """Automatic first pass at the Correct? column. Check it by hand afterwards.
    In-document question: every expected keyword appears and it did not say 'not found'.
    Not-in-document question: it said it could not find it."""
    text = answer.lower()
    said_not_found = "could not find this in the documents" in text
    if not q["in_docs"]:
        return said_not_found
    # A keyword like "two|2" means either spelling is fine.
    return (not said_not_found) and all(
        any(alt.strip().lower() in text for alt in k.split("|")) for k in q["keywords"])


def cited(answer: str) -> str:
    """Pull the [file, page N] citations out of the answer."""
    found = re.findall(r"\[([^\[\]]+?),\s*page\s*(\d+)\]", answer, flags=re.I)
    return "; ".join(f"{f.strip()} p{p}" for f, p in dict.fromkeys(found)) or "none"


def run_questions(chain, questions: list[dict], pause: float = 4.0, verbose: bool = True) -> list[dict]:
    rows = []
    for q in questions:
        out = chain.invoke(q["question"])
        answer = out["answer"].strip()
        row = {"id": q["id"], "question": q["question"], "expected": q["expected"],
               "answer": answer, "cited": cited(answer), "correct": grade(q, answer),
               "retrieved": [f"{d.metadata['source']} p{d.metadata['page']}" for d in out["docs"]]}
        rows.append(row)
        if verbose:
            print(f"\nQ{q['id']}: {q['question']}\n  -> {answer}\n  correct: {'Y' if row['correct'] else 'N'}")
        time.sleep(pause)                 # stay under the free tier's requests per minute
    return rows


def text_of(content) -> str:
    """Some Gemini models return a list of parts instead of a string; keep only the text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in content)
    return str(content)


def cell(text: str, n: int = 180) -> str:
    text = " ".join(str(text).split()).replace("|", "/")
    return text if len(text) <= n else text[:n - 3] + "..."


def evaluate(pause: float) -> None:
    OUT.mkdir(exist_ok=True)
    store = get_store(None, make_embeddings(), 800)
    llm = make_llm()
    rows = run_questions(make_chain(make_retriever(store, 4), llm), load_questions(), pause)
    accuracy = sum(r["correct"] for r in rows)

    # Two questions straight to the LLM, with no documents.
    no_rag = []
    for qid in (1, 4):
        q = next(x for x in load_questions() if x["id"] == qid)
        reply = text_of(llm.invoke(q["question"]).content)
        no_rag.append({"question": q["question"], "expected": q["expected"], "llm_only": reply.strip()})
        time.sleep(pause)

    lines = ["# Task 4: evaluation (chunk_size 800, overlap 100, k 4, similarity)", "",
             f"Model: {os.getenv('GEMINI_MODEL', 'gemini-3.6-flash')}", "",
             "| # | Question | Expected answer | RAG answer | Source cited | Correct? (Y/N) |",
             "|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['id']} | {cell(r['question'])} | {cell(r['expected'])} | {cell(r['answer'], 260)} "
                     f"| {cell(r['cited'])} | {'Y' if r['correct'] else 'N'} |")
    lines += ["", f"**Accuracy: {accuracy} / {len(rows)}** (automatic grading, checked by hand)", "",
              "## Same questions without RAG", "", "| Question | Expected | LLM only |", "|---|---|---|"]
    for r in no_rag:
        lines.append(f"| {cell(r['question'])} | {cell(r['expected'])} | {cell(r['llm_only'], 300)} |")
    (OUT / "evaluation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (OUT / "evaluation.json").write_text(json.dumps({"rows": rows, "no_rag": no_rag}, indent=2), encoding="utf-8")
    print(f"\nAccuracy {accuracy}/{len(rows)}. Saved outputs/evaluation.md")


EXPERIMENTS = [  # (label, chunk_size, k, search_type)
    ("chunk 400", 400, 4, "similarity"),
    ("chunk 800 (baseline)", 800, 4, "similarity"),
    ("chunk 1500", 1500, 4, "similarity"),
    ("k = 2", 800, 2, "similarity"),
    ("k = 8", 800, 8, "similarity"),
    ("MMR, k = 4", 800, 4, "mmr"),
]


def experiments(pause: float, only: str | None = None) -> None:
    OUT.mkdir(exist_ok=True)
    emb, llm, questions = make_embeddings(), make_llm(), load_questions()
    pages = load_documents()
    partial = OUT / "experiments.partial.json"   # one entry per finished setting, so a stopped run can carry on
    results = json.loads(partial.read_text(encoding="utf-8")) if partial.exists() and not only else []
    for label, size, k, stype in EXPERIMENTS:
        if (only and only not in label) or any(r["setting"] == label for r in results):
            continue
        print(f"\n===== {label} =====")
        overlap = min(100, size // 8)                  # keep the overlap in proportion
        store = get_store(split_documents(pages, size, overlap), emb, size)
        rows = run_questions(make_chain(make_retriever(store, k, stype), llm), questions, pause, verbose=False)
        acc = sum(r["correct"] for r in rows)
        results.append({"setting": label, "chunk_size": size, "k": k, "search": stype,
                        "accuracy": acc, "wrong": [r["id"] for r in rows if not r["correct"]], "rows": rows})
        print(f"{label}: {acc}/10, wrong: {results[-1]['wrong']}")
        if not only:
            partial.write_text(json.dumps(results, indent=2), encoding="utf-8")
    lines = ["# Task 5: retrieval experiments", "",
             f"Model: {os.getenv('GEMINI_MODEL', 'gemini-3.6-flash')}", "",
             "| Setting | chunk_size | k | Search | Accuracy | Questions wrong |", "|---|---|---|---|---|---|"]
    for r in results:
        lines.append(f"| {r['setting']} | {r['chunk_size']} | {r['k']} | {r['search']} | {r['accuracy']}/10 "
                     f"| {', '.join(map(str, r['wrong'])) or 'none'} |")
    (OUT / "experiments.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (OUT / "experiments.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print("\nSaved outputs/experiments.md")


def build() -> None:
    pages = load_documents()
    files = sorted({p.metadata["source"] for p in pages})
    print(f"Loaded {len(pages)} pages from {len(files)} files: {', '.join(files)}")
    chunks = split_documents(pages, 800, 100)
    print(f"Split into {len(chunks)} chunks (chunk_size=800, chunk_overlap=100).")
    sample = chunks[len(chunks) // 2]
    print(f"\nSample chunk {sample.metadata}:\n{sample.page_content}\n")

    emb = make_embeddings()
    get_store(chunks, emb, 800)                         # first time: embeds and saves
    store = get_store(None, emb, 800)                   # second time: reloads from disk only

    query = "How many books can an undergraduate student borrow from the library?"
    print(f"\nTop 3 for: {query}")
    for doc, distance in store.similarity_search_with_score(query, k=3):
        print(f"  distance {distance:.3f} (lower = closer)  {doc.metadata['source']} page {doc.metadata['page']}")
        print(f"    {doc.page_content[:200].strip()}...")


def main() -> None:
    try:
        from dotenv import load_dotenv
        load_dotenv(HERE / ".env")
    except ImportError:
        pass
    parser = argparse.ArgumentParser(description="CampusBot RAG")
    parser.add_argument("command", choices=["build", "ask", "evaluate", "experiments"])
    parser.add_argument("question", nargs="?", default="")
    parser.add_argument("--pause", type=float, default=4.0, help="seconds between LLM calls")
    parser.add_argument("--only", help="run only experiments whose label contains this text")
    args = parser.parse_args()

    if args.command == "build":
        build()
    elif args.command == "ask":
        store = get_store(None, make_embeddings(), 800)
        out = make_chain(make_retriever(store, 4), make_llm()).invoke(args.question or "What is the library fine?")
        print(out["answer"])
    elif args.command == "evaluate":
        evaluate(args.pause)
    else:
        experiments(args.pause, args.only)


if __name__ == "__main__":
    main()
