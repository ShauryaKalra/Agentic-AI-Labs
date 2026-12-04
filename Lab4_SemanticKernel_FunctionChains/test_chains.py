"""Tests for the plugins, the service wrapper and the chains. Run: pytest -q"""
import json
from pathlib import Path

import pytest

from chains import full_sales_chain, quick_chain
from plugins import AnalysisPlugin, DataPrepPlugin, ReportPlugin
from plugins.common import DataError
from service_wrapper import ChainStep, SemanticKernelService

DATA = Path(__file__).parent / "data"
SALES = str(DATA / "sales.csv")
TINY = str(DATA / "tiny_sales.csv")


@pytest.fixture()
def service(tmp_path):
    return SemanticKernelService(output_dir=tmp_path)


# ---------------------------------------------------------------- functions on their own
def test_load_data_counts_rows():
    packet = json.loads(DataPrepPlugin().load_data(SALES))
    assert packet["meta"]["rows_loaded"] == 307


@pytest.mark.parametrize("path,fragment", [
    ("data/nope.csv", "not found"),
    (str(DATA / "empty.csv"), "empty"),
    (__file__, "Only .csv"),
])
def test_load_data_rejects_bad_files(path, fragment):
    with pytest.raises(DataError, match=fragment):
        DataPrepPlugin().load_data(path)


def test_validate_finds_the_planted_problems():
    prep = DataPrepPlugin()
    report = json.loads(prep.validate_data(prep.load_data(SALES)))["meta"]["validation"]
    assert report["duplicate_order_ids"] == 7
    assert report["missing_quantity"] == 8
    assert report["missing_unit_price"] == 6
    assert report["non_positive_quantity"] == 5
    assert report["invalid_dates"] == 3


def test_validate_rejects_missing_columns():
    prep = DataPrepPlugin()
    with pytest.raises(DataError, match="unit_price"):
        prep.validate_data(prep.load_data(str(DATA / "bad_columns.csv")))


def test_clean_fixes_everything_it_should():
    prep = DataPrepPlugin()
    packet = json.loads(prep.clean_data(prep.load_data(SALES)))
    rows = packet["records"]
    assert len(rows) == 292
    assert all(r["quantity"] is not None and r["quantity"] > 0 for r in rows)
    assert all(r["unit_price"] is not None and r["unit_price"] > 0 for r in rows)
    assert {r["region"] for r in rows} == {"North", "South", "East", "West"}
    assert len({r["order_id"] for r in rows}) == len(rows)


def test_clean_drop_removes_instead_of_filling():
    prep = DataPrepPlugin()
    rows = json.loads(prep.clean_data(prep.load_data(SALES), "drop"))["records"]
    assert len(rows) == 278  # 292 cleaned rows minus 8 missing quantity and 6 missing price


def test_clean_rejects_bad_option():
    prep = DataPrepPlugin()
    with pytest.raises(DataError, match="impute"):
        prep.clean_data(prep.load_data(SALES), "average")


def test_revenue_requires_clean_data():
    prep, ana = DataPrepPlugin(), AnalysisPlugin()
    with pytest.raises(DataError, match="clean_data"):
        ana.calculate_revenue(prep.load_data(SALES))


def test_revenue_is_quantity_times_price():
    prep, ana = DataPrepPlugin(), AnalysisPlugin()
    rows = json.loads(ana.calculate_revenue(prep.clean_data(prep.load_data(TINY))))["records"]
    first = rows[0]
    assert first["revenue"] == round(first["quantity"] * first["unit_price"], 2)


def test_outliers_find_exactly_the_four_planted_orders():
    prep, ana = DataPrepPlugin(), AnalysisPlugin()
    data = ana.calculate_revenue(prep.clean_data(prep.load_data(SALES)))
    meta = json.loads(ana.detect_outliers(data))["meta"]["outliers"]
    assert sorted(meta["order_ids"]) == ["O0023", "O0112", "O0206", "O0282"]


def test_outlier_flag_keeps_rows_and_remove_drops_them():
    prep, ana = DataPrepPlugin(), AnalysisPlugin()
    data = ana.calculate_revenue(prep.clean_data(prep.load_data(SALES)))
    flagged = json.loads(ana.detect_outliers(data, "1.5", "flag"))["records"]
    removed = json.loads(ana.detect_outliers(data, "1.5", "remove"))["records"]
    assert len(flagged) == len(removed) + 4
    assert sum(r["is_outlier"] for r in flagged) == 4


@pytest.mark.parametrize("factor,action", [("abc", "remove"), ("-1", "remove"), ("1.5", "delete")])
def test_outlier_bad_arguments(factor, action):
    prep, ana = DataPrepPlugin(), AnalysisPlugin()
    data = ana.calculate_revenue(prep.clean_data(prep.load_data(SALES)))
    with pytest.raises(DataError):
        ana.detect_outliers(data, factor, action)


def test_report_rejects_garbage():
    with pytest.raises(DataError, match="not valid JSON"):
        ReportPlugin().generate_summary("not json")
    with pytest.raises(DataError):
        ReportPlugin().generate_summary("")


# ---------------------------------------------------------------- the kernel and wrapper
def test_plugins_are_registered_with_semantic_kernel(service):
    found = {(f["plugin"], f["function"]) for f in service.list_functions()}
    assert {("DataPrep", "load_data"), ("DataPrep", "validate_data"), ("DataPrep", "clean_data"),
            ("Analysis", "calculate_revenue"), ("Analysis", "detect_outliers"),
            ("Report", "generate_summary"), ("Report", "revenue_by_group")} <= found


def test_run_single_function_through_kernel(service):
    r = service.run_function_sync("DataPrep", "load_data", path=TINY)
    assert r.ok and json.loads(r.output)["meta"]["rows_loaded"] == 6


def test_wrapper_returns_failure_instead_of_raising(service):
    r = service.run_function_sync("DataPrep", "load_data", path="data/nope.csv")
    assert not r.ok and "not found" in r.error


def test_unknown_function_and_plugin(service):
    assert "no function" in service.run_function_sync("DataPrep", "cleanx").error
    assert "Unknown plugin" in service.run_function_sync("Nope", "x").error


# ---------------------------------------------------------------- chains
def test_full_chain_runs_six_steps(service):
    r = service.run_chain_sync("t", full_sales_chain(SALES))
    assert r.ok and len(r.steps) == 6
    assert r.final_output.startswith("SALES REPORT")
    assert "Outliers removed: 4" in r.final_output


def test_each_step_receives_the_previous_steps_output(service):
    r = service.run_chain_sync("t", full_sales_chain(SALES))
    # replay step 3 by hand using step 2's recorded output, it must match step 3's output
    replay = service.run_function_sync("DataPrep", "clean_data", data=r.steps[1].output, impute="median")
    assert replay.output == r.steps[2].output


def test_chain_matches_manual_execution(service):
    prep, ana, rep = DataPrepPlugin(), AnalysisPlugin(), ReportPlugin()
    data = prep.clean_data(prep.validate_data(prep.load_data(SALES)), "median")
    data = ana.detect_outliers(ana.calculate_revenue(data), "1.5", "remove")
    manual = rep.generate_summary(data)
    assert service.run_chain_sync("t", full_sales_chain(SALES)).final_output == manual


def test_chain_stops_at_first_failure_and_names_the_step(service):
    r = service.run_chain_sync("t", full_sales_chain(SALES, impute="average"))
    assert not r.ok
    assert r.failed_step == "DataPrep.clean_data"
    assert len(r.steps) == 3  # load, validate, clean (failed); nothing after it ran


def test_chain_with_unknown_step_fails_before_running_anything(service):
    r = service.run_chain_sync("t", [ChainStep("DataPrep", "load_data", {"path": TINY}), ChainStep("DataPrep", "oops")])
    assert not r.ok and r.steps == []


def test_empty_chain_is_rejected(service):
    assert not service.run_chain_sync("t", []).ok


def test_quick_chain_on_different_dataset(service):
    r = service.run_chain_sync("t", quick_chain(TINY))
    assert r.ok and "Orders analysed  : 6" in r.final_output


def test_intermediate_and_final_outputs_are_saved(tmp_path):
    svc = SemanticKernelService(output_dir=tmp_path)
    r = svc.run_chain_sync("demo", full_sales_chain(SALES))
    svc.save_report("demo", r)
    files = {p.name for p in (tmp_path / "demo").iterdir()}
    assert "step_01_load_data.json" in files and "step_06_generate_summary.txt" in files
    assert "final_report.txt" in files and "run_log.json" in files


def test_failed_step_writes_an_error_file(tmp_path):
    svc = SemanticKernelService(output_dir=tmp_path)
    svc.run_chain_sync("bad", full_sales_chain("data/nope.csv"))
    assert (tmp_path / "bad" / "step_01_load_data_ERROR.txt").exists()
