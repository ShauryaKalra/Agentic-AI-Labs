"""Automated tests for the API. Run: pytest -q"""
import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_home():
    r = client.get("/")
    assert r.status_code == 200
    assert "Welcome" in r.json()["message"]


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_list_students_default_limit():
    r = client.get("/students")
    assert r.status_code == 200
    assert r.json()["returned"] == 10


def test_missing_values_become_null_not_nan():
    r = client.get("/students", params={"limit": 200})
    assert r.status_code == 200  # NaN would break JSON encoding
    assert any(s["attendance_percent"] is None for s in r.json()["students"])


def test_filter_by_course_and_marks():
    r = client.get("/students", params={"course": "statistics", "min_marks": 70, "limit": 200})
    body = r.json()
    assert all(s["course"] == "Statistics" and s["final_marks"] >= 70 for s in body["students"])


def test_unknown_course_is_404():
    assert client.get("/students", params={"course": "Astrology"}).status_code == 404


def test_min_greater_than_max_is_400():
    assert client.get("/students", params={"min_marks": 80, "max_marks": 40}).status_code == 400


def test_limit_out_of_range_is_422():
    assert client.get("/students", params={"limit": 0}).status_code == 422


def test_get_student_found_case_insensitive():
    r = client.get("/students/s001")
    assert r.status_code == 200 and r.json()["student_id"] == "S001"


def test_get_student_not_found():
    assert client.get("/students/S999").status_code == 404


def test_stats_all_and_one_column():
    assert set(client.get("/stats").json()["statistics"]) == {
        "study_hours_per_week", "attendance_percent", "previous_score", "final_marks"}
    one = client.get("/stats", params={"column": "final_marks"}).json()["statistics"]
    assert list(one) == ["final_marks"]


def test_stats_bad_column():
    assert client.get("/stats", params={"column": "name"}).status_code == 400


def test_quality_finds_planted_problems():
    body = client.get("/quality").json()
    assert body["missing_values"]["attendance_percent"] == 4
    assert body["missing_values"]["previous_score"] == 2
    assert "S046" in body["outliers_iqr"]["final_marks"]["student_ids"]


def test_correlations_sorted_strongest_first():
    values = list(client.get("/correlations").json()["correlations"].values())
    assert [abs(v) for v in values] == sorted([abs(v) for v in values], reverse=True)


def test_analyze_marks_ok():
    r = client.post("/analyze/marks", json={"marks": [90, 80, 70, 40], "pass_mark": 50})
    body = r.json()
    assert r.status_code == 200
    assert body["mean"] == 70.0
    assert body["pass_rate_percent"] == 75.0
    assert body["grade_distribution"]["F"] == 1


@pytest.mark.parametrize("payload", [
    {"marks": []},
    {"marks": [50, 120]},
    {"marks": [50, -1]},
    {"marks": ["abc"]},
    {"pass_mark": 50},
    {"marks": [50], "pass_mark": 200},
])
def test_analyze_marks_rejects_bad_input(payload):
    assert client.post("/analyze/marks", json=payload).status_code == 422


def test_outliers_iqr_finds_the_spike():
    r = client.post("/detect/outliers", json={"values": [52, 55, 58, 61, 60, 57, 59, 140]})
    assert r.json()["outlier_values"] == [140.0]


def test_outliers_zscore():
    values = [10] * 20 + [100]
    r = client.post("/detect/outliers", json={"values": values, "method": "zscore"})
    assert r.json()["outlier_values"] == [100.0]


def test_outliers_zscore_constant_is_400():
    r = client.post("/detect/outliers", json={"values": [5, 5, 5, 5], "method": "zscore"})
    assert r.status_code == 400


def test_outliers_needs_four_values_and_valid_method():
    assert client.post("/detect/outliers", json={"values": [1, 2, 3]}).status_code == 422
    assert client.post("/detect/outliers", json={"values": [1, 2, 3, 4], "method": "magic"}).status_code == 422


def test_predict_sensible_and_monotonic():
    low = client.post("/predict", json={"study_hours_per_week": 3, "attendance_percent": 50, "previous_score": 40}).json()
    high = client.post("/predict", json={"study_hours_per_week": 20, "attendance_percent": 95, "previous_score": 85}).json()
    assert 0 <= low["predicted_final_marks"] < high["predicted_final_marks"] <= 100
    assert high["model_r_squared"] > 0.5


def test_predict_validation():
    assert client.post("/predict", json={"study_hours_per_week": -1, "attendance_percent": 50, "previous_score": 40}).status_code == 422
    assert client.post("/predict", json={"study_hours_per_week": 5}).status_code == 422


def test_openapi_lists_all_routes():
    paths = client.get("/openapi.json").json()["paths"]
    for p in ["/", "/students", "/students/{student_id}", "/stats", "/quality", "/analyze/marks", "/detect/outliers", "/predict"]:
        assert p in paths


def test_docs_pages_load():
    assert client.get("/docs").status_code == 200
    assert client.get("/redoc").status_code == 200
