"""Generate the sample student dataset used by the API.

The data is synthetic (made up with a fixed random seed), not real students.
Run: python data/generate_students.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 120

study_hours = np.clip(rng.normal(14, 5, n), 1, 30).round(1)
attendance = np.clip(rng.normal(80, 12, n), 35, 100).round(1)
previous_score = np.clip(rng.normal(65, 14, n), 20, 100).round(1)
noise = rng.normal(0, 5, n)
final_marks = np.clip(
    0.9 * study_hours + 0.25 * attendance + 0.45 * previous_score + 6 + noise, 0, 100
).round(1)

df = pd.DataFrame(
    {
        "student_id": [f"S{i:03d}" for i in range(1, n + 1)],
        "name": [f"Student {i}" for i in range(1, n + 1)],
        "course": rng.choice(["Data Science", "Statistics", "Computer Science"], n),
        "study_hours_per_week": study_hours,
        "attendance_percent": attendance,
        "previous_score": previous_score,
        "final_marks": final_marks,
    }
)

# Plant a few problems on purpose so the quality endpoints have something to find.
df.loc[[7, 33, 71, 98], "attendance_percent"] = np.nan
df.loc[[15, 60], "previous_score"] = np.nan
df.loc[[22], "study_hours_per_week"] = 29.9   # unusually high but valid
df.loc[[45], "final_marks"] = 12.0            # unusually low
df.loc[[88], "final_marks"] = 99.0            # unusually high

out = Path(__file__).parent / "students.csv"
df.to_csv(out, index=False)
print(f"Wrote {len(df)} rows to {out}")
