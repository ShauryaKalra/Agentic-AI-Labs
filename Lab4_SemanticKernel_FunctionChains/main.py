"""Lab 4: Sales data function chains with Semantic Kernel.

Run everything:        python main.py
Run one chain on a file: python main.py --file data/tiny_sales.csv
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import time
from pathlib import Path

from chains import full_sales_chain, quick_chain
from plugins import AnalysisPlugin, DataPrepPlugin, ReportPlugin
from service_wrapper import ChainResult, SemanticKernelService

DATA = Path(__file__).parent / "data"


def rel(path: Path | str) -> str:
    """Path relative to where the program was started, so messages never show a full home path."""
    return os.path.relpath(path)


def heading(text: str) -> None:
    print(f"\n{'=' * 70}\n{text}\n{'=' * 70}")


def preview(text: str, width: int = 110) -> str:
    one_line = " ".join(text.split())
    return one_line if len(one_line) <= width else one_line[: width - 3] + "..."


def show_chain(result: ChainResult) -> None:
    for i, step in enumerate(result.steps, 1):
        status = "OK  " if step.ok else "FAIL"
        print(f"  step {i} [{status}] {step.label:<28} {step.seconds * 1000:7.1f} ms")
        print(f"          -> {preview(step.output if step.ok else step.error)}")
    if result.ok:
        print(f"  chain finished in {result.seconds * 1000:.1f} ms")
    else:
        print(f"  chain STOPPED at {result.failed_step}: {result.error}")


async def demo(service: SemanticKernelService) -> None:
    heading("1. Registered plugins and functions")
    for row in service.list_functions():
        print(f"  {row['plugin']}.{row['function']:<18} {row['description']}")

    heading("2. Individual functions, run one at a time")
    loaded = await service.run_function("DataPrep", "load_data", path=rel(DATA / "sales.csv"))
    print(f"  load_data      -> {preview(loaded.output)}")
    validated = await service.run_function("DataPrep", "validate_data", data=loaded.output)
    report = json.loads(validated.output)["meta"]["validation"]
    print(f"  validate_data  -> {report}")
    cleaned = await service.run_function("DataPrep", "clean_data", data=validated.output, impute="median")
    print(f"  clean_data     -> {json.loads(cleaned.output)['meta']['cleaning']}")
    revenue = await service.run_function("Analysis", "calculate_revenue", data=cleaned.output)
    by_region = await service.run_function("Report", "revenue_by_group", data=revenue.output, group_by="region")
    print(f"  revenue_by_group(region, before outlier removal) -> {by_region.output}")

    heading("3. Full function chain on data/sales.csv (6 steps, output of each feeds the next)")
    full = await service.run_chain("sales_full_chain", full_sales_chain(rel(DATA / "sales.csv")))
    show_chain(full)
    service.save_report("sales_full_chain", full)
    print("\n" + full.final_output)

    heading("4. Same chain, different settings")
    for label, kwargs in [
        ("impute=drop", {"impute": "drop"}),
        ("outliers flagged, not removed", {"action": "flag"}),
        ("strict outliers (factor 0.5)", {"factor": "0.5"}),
    ]:
        r = await service.run_chain(f"sales_variant_{label.split()[0].replace('=', '_')}", full_sales_chain(rel(DATA / "sales.csv"), **kwargs), save=False)
        first_lines = [ln.strip() for ln in r.final_output.splitlines() if ln.startswith(("Orders analysed", "Total revenue", "Outliers"))]
        print(f"  {label:<32} -> " + " | ".join(first_lines))

    heading("5. Different dataset: data/tiny_sales.csv with the shorter quick chain")
    tiny = await service.run_chain("tiny_sales_chain", quick_chain(rel(DATA / "tiny_sales.csv")))
    show_chain(tiny)
    service.save_report("tiny_sales_chain", tiny)

    heading("6. Bad inputs: the wrapper reports the failure instead of crashing")
    cases = [
        ("file does not exist", full_sales_chain(rel(DATA / "nope.csv"))),
        ("empty file", full_sales_chain(rel(DATA / "empty.csv"))),
        ("missing a required column", full_sales_chain(rel(DATA / "bad_columns.csv"))),
        ("wrong file type", full_sales_chain(rel(Path(__file__)))),
        ("bad impute option", full_sales_chain(rel(DATA / "sales.csv"), impute="average")),
        ("bad outlier factor", full_sales_chain(rel(DATA / "sales.csv"), factor="abc")),
    ]
    for label, steps in cases:
        r = await service.run_chain(f"error_{label.split()[0]}", steps, save=False)
        print(f"  {label:<28} ok={r.ok!s:<5} failed_at={r.failed_step or '-':<28} {r.error}")
    from service_wrapper import ChainStep
    r = await service.run_chain("bad_plugin", [ChainStep("Nope", "load_data")], save=False)
    print(f"  {'unknown plugin':<28} ok={r.ok!s:<5} {r.error}")
    r = await service.run_function("Report", "generate_summary", data="this is not json")
    print(f"  {'garbage passed as data':<28} ok={r.ok!s:<5} {r.error}")

    heading("7. Manual execution versus the automated chain")
    manual_out, manual_ms = manual_run(rel(DATA / "sales.csv"))
    chain_start = time.perf_counter()
    auto = await service.run_chain("compare", full_sales_chain(rel(DATA / "sales.csv")), save=False)
    chain_ms = (time.perf_counter() - chain_start) * 1000
    print(f"  manual (direct calls, no kernel) : {manual_ms:7.1f} ms")
    print(f"  chain through Semantic Kernel    : {chain_ms:7.1f} ms")
    print(f"  identical final report           : {manual_out == auto.final_output}")


def manual_run(path: str) -> tuple[str, float]:
    """The same six steps called by hand, with the data passed along manually."""
    start = time.perf_counter()
    prep, analysis, report = DataPrepPlugin(), AnalysisPlugin(), ReportPlugin()
    data = prep.load_data(path)
    data = prep.validate_data(data)
    data = prep.clean_data(data, "median")
    data = analysis.calculate_revenue(data)
    data = analysis.detect_outliers(data, "1.5", "remove")
    text = report.generate_summary(data)
    return text, (time.perf_counter() - start) * 1000


def run_file(path: str, quick: bool) -> int:
    service = SemanticKernelService()
    steps = quick_chain(path) if quick else full_sales_chain(path)
    result = service.run_chain_sync("custom_run", steps)
    show_chain(result)
    if result.ok:
        service.save_report("custom_run", result)
        print("\n" + result.final_output)
        return 0
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Semantic Kernel sales function chains")
    parser.add_argument("--file", help="run one chain on this CSV instead of the full demo")
    parser.add_argument("--quick", action="store_true", help="with --file: use the shorter 4 step chain")
    args = parser.parse_args()
    if args.file:
        return run_file(args.file, args.quick)
    asyncio.run(demo(SemanticKernelService()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
