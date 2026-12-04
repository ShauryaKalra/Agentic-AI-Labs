"""Chain definitions. A chain is just an ordered list of ChainStep objects."""
from __future__ import annotations

from service_wrapper import ChainStep


def full_sales_chain(path: str, impute: str = "median", factor: str = "1.5", action: str = "remove") -> list[ChainStep]:
    """Load -> validate -> clean -> revenue -> outliers -> summary (6 sequential functions)."""
    return [
        ChainStep("DataPrep", "load_data", {"path": path}),
        ChainStep("DataPrep", "validate_data"),
        ChainStep("DataPrep", "clean_data", {"impute": impute}),
        ChainStep("Analysis", "calculate_revenue"),
        ChainStep("Analysis", "detect_outliers", {"factor": factor, "action": action}),
        ChainStep("Report", "generate_summary"),
    ]


def quick_chain(path: str) -> list[ChainStep]:
    """Load -> clean -> revenue -> summary, skipping validation and outlier handling."""
    return [
        ChainStep("DataPrep", "load_data", {"path": path}),
        ChainStep("DataPrep", "clean_data"),
        ChainStep("Analysis", "calculate_revenue"),
        ChainStep("Report", "generate_summary"),
    ]
