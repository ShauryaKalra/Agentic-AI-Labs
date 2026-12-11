"""Offline tests for Lab 9. No internet, no API key, no model download.

A fake embedding (random but fixed vectors) and a scripted fake chat model
stand in for MiniLM and Gemini, so these tests check the plumbing: loading,
splitting with metadata, saving and reloading Chroma, the chain, and grading.
"""
import json

import pytest
from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.language_models.fake_chat_models import FakeListChatModel

import lab9_rag as rag

SAMPLE = """Library rules for the sample college.

Undergraduate students may borrow two books at a time. Postgraduate students may borrow four.
Books are issued for 14 days. A late book costs Rs. 5 for every day it is late.

Exam rules.

Students must reach the exam hall 15 minutes before the exam starts.
"""


@pytest.fixture
def docs_dir(tmp_path):
    d = tmp_path / "docs"
    d.mkdir()
    (d / "sample_rules.txt").write_text(SAMPLE * 5, encoding="utf-8")
    (d / "notes.csv").write_text("ignored,file\n", encoding="utf-8")   # not a document type we load
    return d


def test_load_keeps_file_name_and_page(docs_dir):
    pages = rag.load_documents(docs_dir)
    assert len(pages) == 1                                  # one .txt file, the .csv is skipped
    assert pages[0].metadata == {"source": "sample_rules.txt", "page": 1}


def test_split_respects_size_and_keeps_metadata(docs_dir):
    chunks = rag.split_documents(rag.load_documents(docs_dir), chunk_size=200, chunk_overlap=20)
    assert len(chunks) > 3
    assert all(len(c.page_content) <= 200 for c in chunks)
    assert all(c.metadata["source"] == "sample_rules.txt" for c in chunks)
    assert len({c.metadata["chunk_id"] for c in chunks}) == len(chunks)   # ids are unique


def test_store_persists_and_reloads_without_re_embedding(docs_dir, tmp_path):
    emb = DeterministicFakeEmbedding(size=32)
    chunks = rag.split_documents(rag.load_documents(docs_dir), 200, 20)
    db = tmp_path / "chroma_db"
    first = rag.get_store(chunks, emb, 200, persist_dir=db, verbose=False)
    count = first._collection.count()
    assert count == len(chunks)
    again = rag.get_store(None, emb, 200, persist_dir=db, verbose=False)   # no chunks given
    assert again._collection.count() == count                             # nothing embedded twice
    assert len(again.similarity_search_with_score("library fine", k=3)) == 3


def test_empty_store_without_chunks_stops(tmp_path):
    with pytest.raises(SystemExit):
        rag.get_store(None, DeterministicFakeEmbedding(size=8), 999, persist_dir=tmp_path / "x", verbose=False)


def test_chain_sends_cited_context_to_the_model(docs_dir, tmp_path):
    emb = DeterministicFakeEmbedding(size=32)
    store = rag.get_store(rag.split_documents(rag.load_documents(docs_dir), 200, 20), emb, 200,
                          persist_dir=tmp_path / "db", verbose=False)
    llm = FakeListChatModel(responses=["Two books [sample_rules.txt, page 1]."])
    out = rag.make_chain(rag.make_retriever(store, k=2), llm).invoke("How many books?")
    assert out["answer"].startswith("Two books")
    assert len(out["docs"]) == 2
    # the context the model sees carries the file and page for each chunk
    assert "[sample_rules.txt, page 1]" in rag.format_docs(out["docs"])


def test_mmr_retriever_returns_k(docs_dir, tmp_path):
    store = rag.get_store(rag.split_documents(rag.load_documents(docs_dir), 200, 20),
                          DeterministicFakeEmbedding(size=32), 200, persist_dir=tmp_path / "db", verbose=False)
    assert len(rag.make_retriever(store, k=3, search_type="mmr").invoke("exam")) == 3


def test_grading_rules():
    in_doc = {"in_docs": True, "keywords": ["two|2"]}
    out_doc = {"in_docs": False, "keywords": []}
    assert rag.grade(in_doc, "Undergraduates can borrow 2 books [handbook.pdf, page 40].")
    assert rag.grade(in_doc, "Two books.")
    assert not rag.grade(in_doc, "I could not find this in the documents.")
    assert rag.grade(out_doc, "I could not find this in the documents.")
    assert not rag.grade(out_doc, "The password is campus123.")     # a made-up answer is wrong


def test_citations_are_extracted():
    text = "Rs. 5 per day [handbook.pdf, page 41]. Renew once [handbook.pdf, page 41]."
    assert rag.cited(text) == "handbook.pdf p41"
    assert rag.cited("no sources") == "none"


def test_question_set_matches_the_brief():
    qs = json.loads((rag.HERE / "eval_questions.json").read_text(encoding="utf-8"))
    assert len(qs) == 10
    assert sum(not q["in_docs"] for q in qs) >= 2          # at least 2 answers not in the documents
