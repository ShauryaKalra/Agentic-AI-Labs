# Lab 3: Creating a FastAPI Service with Custom Actions and OpenAPI Specification

Subject: Agentic AI  
Student: Shaurya Kalra  
Registration number: 24215223

## Problem statement
Teachers and analysts often have a table of student records but no easy way to ask it questions. This lab turns a student performance dataset into a small REST API that serves the data, describes it, checks its quality and predicts a final mark from study habits.

## Objectives
- Build a RESTful API with FastAPI for a data science application.
- Implement custom actions for data processing and analysis.
- Explore the automatically generated OpenAPI specification and Swagger UI.
- Validate input, handle errors, and test valid and invalid requests.
- Manage the work in GitHub with meaningful commits.

## Dataset
`data/students.csv`: 120 rows, **synthetic** (made up with a fixed random seed by `data/generate_students.py`, not real students).

| Column | Meaning |
|---|---|
| `student_id`, `name`, `course` | Identifier, label, one of Data Science / Statistics / Computer Science |
| `study_hours_per_week` | Hours of study per week |
| `attendance_percent` | Attendance, 0 to 100 |
| `previous_score` | Earlier score, 0 to 100 |
| `final_marks` | Final marks, 0 to 100 (the value we predict) |

A few problems were planted on purpose so the data quality endpoint has something to find: 4 missing `attendance_percent`, 2 missing `previous_score`, and two extreme final marks (12 and 99).

## Installation and execution
Needs Python 3.11 or newer.
```bash
cd Lab3_FastAPI_DataScience
pip install -r requirements.txt
uvicorn main:app --reload
```
Then open:
- http://127.0.0.1:8000/docs for Swagger UI (try every endpoint here)
- http://127.0.0.1:8000/redoc for ReDoc
- http://127.0.0.1:8000/openapi.json for the raw specification

Other commands:
```bash
pytest -q                    # 29 automated tests
python export_openapi.py     # regenerate openapi.json
python data/generate_students.py   # regenerate the dataset
```

## API endpoints
| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Welcome message and links to the docs |
| GET | `/health` | Health check |
| GET | `/students` | List students. Filters: `course`, `min_marks`, `max_marks`, `limit`, `offset` |
| GET | `/students/{student_id}` | One student plus a letter grade |
| GET | `/stats` | Descriptive statistics, optionally one `column` or one `course` |
| GET | `/quality` | Missing values and IQR outliers per column |
| GET | `/correlations` | Correlation of each feature with `final_marks`, strongest first |
| GET | `/model` | Coefficients, R squared and RMSE of the prediction model |
| POST | `/analyze/marks` | **Custom action 1.** Statistics, pass rate, grade distribution and a summary for a list of marks |
| POST | `/detect/outliers` | **Custom action 2.** Outliers in your own numbers, by IQR or z-score |
| POST | `/predict` | **Custom action 3.** Predicts final marks with linear regression |

### Custom actions in detail
- **`/analyze/marks`**: takes a list of marks and a pass mark, returns count, mean, median, standard deviation, min, max, pass rate, how many students fall in each grade band (A+ to F) and a one line summary.
- **`/detect/outliers`**: takes at least 4 numbers. `iqr` flags values outside Q1 minus 1.5 IQR and Q3 plus 1.5 IQR. `zscore` flags values more than 3 standard deviations from the mean. The threshold can be changed.
- **`/predict`**: ordinary least squares regression (NumPy `lstsq`) trained at startup on `study_hours_per_week`, `attendance_percent` and `previous_score`. Rows with missing values are skipped, and the two extreme final marks are left out of training because they cut R squared from about 0.59 to 0.37. They are still reported by `/quality`.

### Validation and error handling
| Situation | Response |
|---|---|
| Marks outside 0 to 100, empty list, wrong type, missing field | 422 with the field and reason (Pydantic) |
| `limit` outside 1 to 200 | 422 |
| Unknown student or unknown course | 404 with a helpful message |
| `min_marks` greater than `max_marks` | 400 |
| `/stats` asked for a non numeric column | 400 |
| z-score on identical values (standard deviation 0) | 400 |
| Missing values in the dataset | returned as `null`, never `NaN`, so the JSON stays valid |

## Sample inputs and outputs
These were produced by running the server and calling it with `curl`.

**`GET /stats?column=final_marks`**
```json
{"rows_used": 120, "statistics": {"final_marks": {"count": 120, "mean": 67.6, "median": 67.3, "std_dev": 9.86, "min": 12.0, "max": 99.0}}}
```

**`POST /analyze/marks`** with `{"marks": [78, 92, 45, 67, 88, 54, 39, 71], "pass_mark": 50}`
```json
{"count": 8, "mean": 66.75, "median": 69.0, "std_dev": 19.42, "minimum": 39.0, "maximum": 92.0,
 "pass_rate_percent": 75.0,
 "grade_distribution": {"A+": 1, "A": 1, "B": 2, "C": 1, "D": 1, "F": 2},
 "performance_summary": "Class performance looks satisfactory: mean 66.8, 75% at or above the pass mark of 50."}
```

**`POST /predict`** with `{"study_hours_per_week": 15, "attendance_percent": 85, "previous_score": 70}`
```json
{"predicted_final_marks": 71.3, "predicted_grade": "B", "model_r_squared": 0.592, "model_rmse": 5.08,
 "note": "Linear regression trained on a synthetic dataset. An estimate, not a guarantee."}
```

**`POST /detect/outliers`** with `{"values": [52, 55, 58, 61, 60, 57, 59, 140], "method": "iqr"}`
```json
{"method": "iqr", "factor": 1.5, "n": 8, "q1": 56.5, "q3": 60.25, "lower_fence": 50.88, "upper_fence": 65.88, "outlier_indices": [7], "outlier_values": [140.0]}
```

**`POST /analyze/marks`** with `{"marks": [50, 120]}` gives HTTP 422: `Value error, marks must be between 0 and 100, got [120.0]`.

**`GET /students/S999`** gives HTTP 404: `{"detail": "Student 'S999' not found"}`.

**`GET /correlations`**: `previous_score` 0.511, `attendance_percent` 0.222, `study_hours_per_week` 0.102.

## Results and learning outcomes
- All 29 automated tests in `test_api.py` pass (valid inputs, every error path, and the OpenAPI and docs pages).
- The model explains about 59 percent of the variation in final marks (R squared 0.592, RMSE about 5.1 marks). `previous_score` is the strongest single predictor.
- FastAPI turns type hints and Pydantic models into validation and a live OpenAPI specification without extra code.
- A few extreme values can badly distort a regression, which is why data quality checks come before modelling.
- JSON cannot represent `NaN`, so missing values have to be converted to `null` before returning them.

## Screenshots
Captured from the running API with a headless Chrome browser driving Swagger UI at `/docs`. The 200 and 422 responses are real responses from the server.

**Swagger UI overview** (`screenshots/docs_overview.png`)

![Swagger UI overview](screenshots/docs_overview.png)

**`POST /analyze/marks` executed, 200 OK** (`screenshots/analyze_marks.png`)

![analyze marks](screenshots/analyze_marks.png)

**`POST /predict` executed** (`screenshots/predict.png`)

![predict](screenshots/predict.png)

**A 422 validation error for marks `[50, 120]`** (`screenshots/validation_error.png`)

![validation error](screenshots/validation_error.png)

## Repository files
| File | What it holds |
|---|---|
| `main.py` | The FastAPI application |
| `openapi.json` | The generated OpenAPI specification |
| `test_api.py` | Automated tests |
| `export_openapi.py` | Writes `openapi.json` from the app |
| `requirements.txt` | Dependencies |
| `data/` | `students.csv` and the script that generates it |
| `screenshots/` | Your Swagger UI screenshots |
| `reflection.md` | Learning reflection |
