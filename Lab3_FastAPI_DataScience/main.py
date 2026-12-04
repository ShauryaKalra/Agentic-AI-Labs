"""Lab 3: Student Performance Analysis API (FastAPI).

Run:  uvicorn main:app --reload
Docs: http://127.0.0.1:8000/docs   /redoc   /openapi.json
"""
from __future__ import annotations

from pathlib import Path
from typing import Literal, Optional

import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, field_validator

DATA_PATH = Path(__file__).parent / "data" / "students.csv"
NUMERIC_COLUMNS = ["study_hours_per_week", "attendance_percent", "previous_score", "final_marks"]
FEATURES = ["study_hours_per_week", "attendance_percent", "previous_score"]

app = FastAPI(
    title="Student Performance Analysis API",
    description=(
        "A small data science API: browse a student dataset, get descriptive statistics, "
        "find missing values and outliers, grade a list of marks, and predict final marks "
        "with a linear regression trained on the dataset.\n\n"
        "The dataset is synthetic (generated with a fixed seed), not real students."
    ),
    version="1.0.0",
    openapi_tags=[
        {"name": "General", "description": "Welcome and health check."},
        {"name": "Dataset", "description": "Read the student dataset (GET)."},
        {"name": "Custom actions", "description": "Data science actions (POST)."},
    ],
)


# ---------------------------------------------------------------- data loading
def load_students() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise RuntimeError(f"Dataset not found at {DATA_PATH}. Run data/generate_students.py")
    return pd.read_csv(DATA_PATH)


def fit_regression(df: pd.DataFrame) -> dict:
    """Ordinary least squares on complete rows, leaving out IQR outliers in final_marks.

    Two planted extreme marks (12 and 99) dragged R squared from about 0.59 down to 0.37,
    so they are excluded from training. They are still reported by GET /quality.
    """
    complete = df.dropna(subset=FEATURES + ["final_marks"])
    complete = complete.drop(index=iqr_outliers(complete["final_marks"])["outlier_indices"])
    X = np.column_stack([np.ones(len(complete)), complete[FEATURES].to_numpy(dtype=float)])
    y = complete["final_marks"].to_numpy(dtype=float)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    pred = X @ beta
    ss_res = float(((y - pred) ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    return {
        "intercept": float(beta[0]),
        "coefficients": dict(zip(FEATURES, (float(b) for b in beta[1:]))),
        "r_squared": 1 - ss_res / ss_tot,
        "rmse": float(np.sqrt(ss_res / len(y))),
        "training_rows": int(len(complete)),
        "excluded_outliers": True,
    }


# ------------------------------------------------------------------- helpers
def grade_for(marks: float) -> str:
    if marks >= 90:
        return "A+"
    if marks >= 80:
        return "A"
    if marks >= 70:
        return "B"
    if marks >= 60:
        return "C"
    if marks >= 50:
        return "D"
    return "F"


def iqr_outliers(values: pd.Series, factor: float = 1.5) -> dict:
    s = values.dropna().astype(float)
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    low, high = q1 - factor * iqr, q3 + factor * iqr
    flagged = s[(s < low) | (s > high)]
    return {
        "q1": round(float(q1), 2),
        "q3": round(float(q3), 2),
        "lower_fence": round(float(low), 2),
        "upper_fence": round(float(high), 2),
        "outlier_indices": [int(i) for i in flagged.index],
        "outlier_values": [round(float(v), 2) for v in flagged.values],
    }


def clean_record(row: pd.Series) -> dict:
    """Turn a DataFrame row into JSON-safe values (NaN becomes null)."""
    return {k: (None if pd.isna(v) else (v.item() if hasattr(v, "item") else v)) for k, v in row.items()}


STUDENTS = load_students()
MODEL = fit_regression(STUDENTS)


# ------------------------------------------------------------------- schemas
class MarksRequest(BaseModel):
    marks: list[float] = Field(..., min_length=1, max_length=1000, description="Marks out of 100.")
    pass_mark: float = Field(50, ge=0, le=100, description="Marks needed to pass.")

    @field_validator("marks")
    @classmethod
    def marks_in_range(cls, v: list[float]) -> list[float]:
        bad = [m for m in v if m < 0 or m > 100]
        if bad:
            raise ValueError(f"marks must be between 0 and 100, got {bad[:5]}")
        return v

    model_config = {"json_schema_extra": {"example": {"marks": [78, 92, 45, 67, 88, 54, 39, 71], "pass_mark": 50}}}


class MarksAnalysis(BaseModel):
    count: int
    mean: float
    median: float
    std_dev: float
    minimum: float
    maximum: float
    pass_rate_percent: float
    grade_distribution: dict[str, int]
    performance_summary: str


class OutlierRequest(BaseModel):
    values: list[float] = Field(..., min_length=4, max_length=10000, description="At least 4 numbers.")
    method: Literal["iqr", "zscore"] = Field("iqr", description="Detection method.")
    threshold: Optional[float] = Field(None, gt=0, description="IQR factor (default 1.5) or z-score cut (default 3).")

    model_config = {"json_schema_extra": {"example": {"values": [52, 55, 58, 61, 60, 57, 59, 140], "method": "iqr"}}}


class PredictRequest(BaseModel):
    study_hours_per_week: float = Field(..., ge=0, le=80)
    attendance_percent: float = Field(..., ge=0, le=100)
    previous_score: float = Field(..., ge=0, le=100)

    model_config = {
        "json_schema_extra": {
            "example": {"study_hours_per_week": 15, "attendance_percent": 85, "previous_score": 70}
        }
    }


class PredictResponse(BaseModel):
    predicted_final_marks: float
    predicted_grade: str
    model_r_squared: float
    model_rmse: float
    note: str


# ------------------------------------------------------------------ general
@app.get("/", tags=["General"], summary="Welcome")
def home() -> dict:
    return {
        "message": "Welcome to the Student Performance Analysis API",
        "docs": "/docs",
        "redoc": "/redoc",
        "openapi": "/openapi.json",
        "records_loaded": int(len(STUDENTS)),
    }


@app.get("/health", tags=["General"], summary="Health check")
def health() -> dict:
    return {"status": "ok", "records": int(len(STUDENTS)), "model_trained_on": MODEL["training_rows"]}


# ------------------------------------------------------------------ dataset (GET)
@app.get("/students", tags=["Dataset"], summary="List students with optional filters")
def list_students(
    course: Optional[str] = Query(None, description="Exact course name, e.g. Statistics"),
    min_marks: Optional[float] = Query(None, ge=0, le=100, description="Keep students with final marks >= this"),
    max_marks: Optional[float] = Query(None, ge=0, le=100, description="Keep students with final marks <= this"),
    limit: int = Query(10, ge=1, le=200),
    offset: int = Query(0, ge=0),
) -> dict:
    if min_marks is not None and max_marks is not None and min_marks > max_marks:
        raise HTTPException(status_code=400, detail="min_marks cannot be greater than max_marks")
    df = STUDENTS
    if course:
        df = df[df["course"].str.lower() == course.lower()]
        if df.empty:
            courses = sorted(STUDENTS["course"].unique())
            raise HTTPException(status_code=404, detail=f"No course named '{course}'. Available: {courses}")
    if min_marks is not None:
        df = df[df["final_marks"] >= min_marks]
    if max_marks is not None:
        df = df[df["final_marks"] <= max_marks]
    page = df.iloc[offset : offset + limit]
    return {"total_matches": int(len(df)), "returned": int(len(page)), "students": [clean_record(r) for _, r in page.iterrows()]}


@app.get("/students/{student_id}", tags=["Dataset"], summary="Get one student")
def get_student(student_id: str) -> dict:
    match = STUDENTS[STUDENTS["student_id"].str.upper() == student_id.upper()]
    if match.empty:
        raise HTTPException(status_code=404, detail=f"Student '{student_id}' not found")
    record = clean_record(match.iloc[0])
    record["grade"] = grade_for(record["final_marks"]) if record["final_marks"] is not None else None
    return record


@app.get("/stats", tags=["Dataset"], summary="Descriptive statistics")
def stats(
    column: Optional[str] = Query(None, description="One numeric column; leave empty for all"),
    course: Optional[str] = Query(None, description="Restrict to one course"),
) -> dict:
    df = STUDENTS
    if course:
        df = df[df["course"].str.lower() == course.lower()]
        if df.empty:
            raise HTTPException(status_code=404, detail=f"No course named '{course}'")
    cols = NUMERIC_COLUMNS
    if column:
        if column not in NUMERIC_COLUMNS:
            raise HTTPException(status_code=400, detail=f"'{column}' is not a numeric column. Choose from {NUMERIC_COLUMNS}")
        cols = [column]
    out = {}
    for c in cols:
        s = df[c].dropna()
        out[c] = {
            "count": int(s.count()),
            "mean": round(float(s.mean()), 2),
            "median": round(float(s.median()), 2),
            "std_dev": round(float(s.std()), 2),
            "min": round(float(s.min()), 2),
            "max": round(float(s.max()), 2),
        }
    return {"rows_used": int(len(df)), "statistics": out}


@app.get("/quality", tags=["Dataset"], summary="Missing values and outliers in the dataset")
def data_quality() -> dict:
    missing = {c: int(STUDENTS[c].isna().sum()) for c in NUMERIC_COLUMNS}
    outliers = {}
    for c in NUMERIC_COLUMNS:
        report = iqr_outliers(STUDENTS[c])
        report["student_ids"] = [STUDENTS.loc[i, "student_id"] for i in report.pop("outlier_indices")]
        outliers[c] = report
    return {
        "rows": int(len(STUDENTS)),
        "missing_values": missing,
        "rows_with_any_missing": int(STUDENTS[NUMERIC_COLUMNS].isna().any(axis=1).sum()),
        "outliers_iqr": outliers,
    }


@app.get("/correlations", tags=["Dataset"], summary="Correlation of each feature with final marks")
def correlations() -> dict:
    corr = STUDENTS[NUMERIC_COLUMNS].corr()["final_marks"].drop("final_marks")
    ranked = corr.abs().sort_values(ascending=False).index
    return {"target": "final_marks", "correlations": {c: round(float(corr[c]), 3) for c in ranked}}


# ------------------------------------------------------------ custom actions (POST)
@app.post("/analyze/marks", response_model=MarksAnalysis, tags=["Custom actions"], summary="Analyse a list of marks")
def analyze_marks(req: MarksRequest) -> MarksAnalysis:
    s = pd.Series(req.marks, dtype=float)
    grades = s.map(grade_for).value_counts().reindex(["A+", "A", "B", "C", "D", "F"], fill_value=0)
    pass_rate = float((s >= req.pass_mark).mean() * 100)
    std = float(s.std()) if len(s) > 1 else 0.0
    if s.mean() >= 75:
        level = "strong"
    elif s.mean() >= 60:
        level = "satisfactory"
    else:
        level = "needs support"
    summary = f"Class performance looks {level}: mean {s.mean():.1f}, {pass_rate:.0f}% at or above the pass mark of {req.pass_mark:g}."
    return MarksAnalysis(
        count=int(len(s)),
        mean=round(float(s.mean()), 2),
        median=round(float(s.median()), 2),
        std_dev=round(std, 2),
        minimum=float(s.min()),
        maximum=float(s.max()),
        pass_rate_percent=round(pass_rate, 1),
        grade_distribution={k: int(v) for k, v in grades.items()},
        performance_summary=summary,
    )


@app.post("/detect/outliers", tags=["Custom actions"], summary="Detect outliers in your own numbers")
def detect_outliers(req: OutlierRequest) -> dict:
    s = pd.Series(req.values, dtype=float)
    if req.method == "iqr":
        report = iqr_outliers(s, req.threshold or 1.5)
        return {"method": "iqr", "factor": req.threshold or 1.5, "n": int(len(s)), **report}
    std = float(s.std())
    if std == 0:
        raise HTTPException(status_code=400, detail="All values are identical, z-score is undefined")
    cut = req.threshold or 3.0
    z = (s - s.mean()) / std
    flagged = z[z.abs() > cut]
    return {
        "method": "zscore",
        "threshold": cut,
        "n": int(len(s)),
        "mean": round(float(s.mean()), 2),
        "std_dev": round(std, 2),
        "outlier_indices": [int(i) for i in flagged.index],
        "outlier_values": [float(s[i]) for i in flagged.index],
        "z_scores": [round(float(v), 2) for v in flagged.values],
    }


@app.post("/predict", response_model=PredictResponse, tags=["Custom actions"], summary="Predict final marks")
def predict(req: PredictRequest) -> PredictResponse:
    x = np.array([req.study_hours_per_week, req.attendance_percent, req.previous_score])
    coefs = np.array([MODEL["coefficients"][f] for f in FEATURES])
    value = float(np.clip(MODEL["intercept"] + x @ coefs, 0, 100))
    return PredictResponse(
        predicted_final_marks=round(value, 1),
        predicted_grade=grade_for(value),
        model_r_squared=round(MODEL["r_squared"], 3),
        model_rmse=round(MODEL["rmse"], 2),
        note="Linear regression trained on a synthetic dataset. An estimate, not a guarantee.",
    )


@app.get("/model", tags=["Dataset"], summary="Details of the prediction model")
def model_info() -> dict:
    return {
        "type": "ordinary least squares linear regression",
        "features": FEATURES,
        "intercept": round(MODEL["intercept"], 3),
        "coefficients": {k: round(v, 3) for k, v in MODEL["coefficients"].items()},
        "r_squared": round(MODEL["r_squared"], 3),
        "rmse": round(MODEL["rmse"], 2),
        "training_rows": MODEL["training_rows"],
    }
