"""Build the Classroom ZIP for Lab 6: 24215223_Shaurya_Lab6.zip

It holds lab6_crew.py, the outputs folder (riya_plan.md, crew_log.txt and the
rest) and the PDF report. Run it AFTER both crew runs and after exporting the
report to PDF as report/24215223_Shaurya_Lab6_Report.pdf.

    python make_submission_zip.py
"""
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAME = "24215223_Shaurya_Lab6"
REPORT = HERE / "report" / f"{NAME}_Report.pdf"

must_have = [HERE / "lab6_crew.py", HERE / "outputs" / "riya_plan.md",
             HERE / "outputs" / "crew_log.txt", REPORT]
missing = [str(p.relative_to(HERE)) for p in must_have if not p.exists()]
if missing:
    sys.exit("Not ready yet, these are missing: " + ", ".join(missing))

zip_path = HERE / f"{NAME}.zip"
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
    z.write(HERE / "lab6_crew.py", f"{NAME}/lab6_crew.py")
    for f in sorted((HERE / "outputs").iterdir()):
        if f.is_file() and f.name != ".gitkeep":
            z.write(f, f"{NAME}/outputs/{f.name}")
    z.write(REPORT, f"{NAME}/{REPORT.name}")

print(f"Made {zip_path.name}:")
for n in zipfile.ZipFile(zip_path).namelist():
    print("  ", n)
