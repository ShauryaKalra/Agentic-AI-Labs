"""Download the three public PDFs this RAG system answers from, into docs/.

None of them holds any student's personal data. They are official public
documents: the CHRIST student handbook, the CHRIST end-semester exam
instructions, and the AICTE internship policy.

    python download_docs.py
"""
from pathlib import Path
from urllib.request import Request, urlopen

DOCS = Path(__file__).resolve().parent / "docs"

SOURCES = {
    "christ_student_handbook_2024_25.pdf":
        "https://wpcu.christuniversity.in/wp-content/uploads/2025/01/student-handbook_20241010121954.pdf",
    "christ_ese_instructions_march_2026.pdf":
        "https://christuniversity.in/uploads/userfiles/file/Instruction%20to%20students%20ESE%20-%20MARCH%202026%20(1).pdf",
    "aicte_internship_policy.pdf":
        "https://aicte.gov.in/sites/default/files/AICTE%20Internship%20Policy.pdf",
}


def main() -> None:
    DOCS.mkdir(exist_ok=True)
    for name, url in SOURCES.items():
        target = DOCS / name
        if target.exists() and target.stat().st_size > 0:
            print(f"already have {name}")
            continue
        req = Request(url, headers={"User-Agent": "Mozilla/5.0"})   # some sites refuse scripts without one
        with urlopen(req, timeout=60) as resp:
            data = resp.read()
        if not data.startswith(b"%PDF"):
            print(f"!! {name}: the link did not return a PDF. Download it in a browser from:\n   {url}")
            continue
        target.write_bytes(data)
        print(f"saved {name} ({len(data) / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
