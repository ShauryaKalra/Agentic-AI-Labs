"""Plugin 1: get the data in and make it trustworthy (load, validate, clean)."""
from __future__ import annotations

from pathlib import Path
from typing import Annotated

import pandas as pd
from semantic_kernel.functions import kernel_function

from .common import REQUIRED_COLUMNS, DataError, pack, unpack


class DataPrepPlugin:
    """Load, validate and clean raw sales records."""

    @kernel_function(name="load_data", description="Load a sales CSV file and return it as a data packet.")
    def load_data(self, path: Annotated[str, "Path to a CSV file"]) -> Annotated[str, "Data packet (JSON)"]:
        file = Path(path)
        if file.suffix.lower() != ".csv":
            raise DataError(f"Only .csv files are supported, got '{file.suffix or 'no extension'}'")
        if not file.is_file():
            raise DataError(f"File not found: {path}")
        try:
            df = pd.read_csv(file)
        except pd.errors.EmptyDataError as exc:
            raise DataError(f"File is empty: {file.name}") from exc
        except pd.errors.ParserError as exc:
            raise DataError(f"Could not parse {file.name}: {exc}") from exc
        if df.empty:
            raise DataError(f"File has a header but no rows: {file.name}")
        return pack(df, meta={"source": file.name, "rows_loaded": len(df)}, notes=[f"Loaded {len(df)} rows from {file.name}"])

    @kernel_function(name="validate_data", description="Check required columns and count data quality problems without changing the data.")
    def validate_data(self, data: Annotated[str, "Data packet (JSON)"]) -> Annotated[str, "Data packet (JSON)"]:
        df, meta, notes = unpack(data)
        missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
        if missing_cols:
            raise DataError(f"Missing required columns: {missing_cols}")
        qty = pd.to_numeric(df["quantity"], errors="coerce")
        price = pd.to_numeric(df["unit_price"], errors="coerce")
        dates = pd.to_datetime(df["date"], errors="coerce", format="%Y-%m-%d")
        report = {
            "rows": int(len(df)),
            "duplicate_order_ids": int(df["order_id"].duplicated().sum()),
            "missing_quantity": int(qty.isna().sum()),
            "missing_unit_price": int(price.isna().sum()),
            "non_positive_quantity": int((qty <= 0).sum()),
            "non_positive_price": int((price <= 0).sum()),
            "invalid_dates": int(dates.isna().sum()),
        }
        problems = sum(v for k, v in report.items() if k != "rows")
        meta["validation"] = report
        notes.append(f"Validation found {problems} problem cells across {report['rows']} rows: " + ", ".join(f"{k}={v}" for k, v in report.items() if k != "rows" and v))
        return pack(df, meta, notes)

    @kernel_function(
        name="clean_data",
        description="Remove duplicates, fix text, drop bad dates and impossible values, and fill missing numbers.",
    )
    def clean_data(
        self,
        data: Annotated[str, "Data packet (JSON)"],
        impute: Annotated[str, "'median' to fill missing quantity and price by product median, or 'drop' to remove those rows"] = "median",
    ) -> Annotated[str, "Data packet (JSON)"]:
        if impute not in ("median", "drop"):
            raise DataError(f"impute must be 'median' or 'drop', got {impute!r}")
        df, meta, notes = unpack(data)
        for col in REQUIRED_COLUMNS:
            if col not in df.columns:
                raise DataError(f"Missing required column: {col}")
        start = len(df)
        stats: dict[str, int] = {}

        df = df.drop_duplicates().copy()
        stats["exact_duplicates_removed"] = start - len(df)
        before = len(df)
        df = df.drop_duplicates(subset="order_id", keep="first").copy()
        stats["repeated_order_ids_removed"] = before - len(df)

        df["region"] = df["region"].astype(str).str.strip().str.title()
        df["product"] = df["product"].astype(str).str.strip().str.title()

        df["date"] = pd.to_datetime(df["date"], errors="coerce", format="%Y-%m-%d")
        before = len(df)
        df = df[df["date"].notna()].copy()
        stats["invalid_dates_removed"] = before - len(df)
        df["date"] = df["date"].dt.strftime("%Y-%m-%d")

        df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
        df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
        before = len(df)
        df = df[~((df["quantity"] <= 0) | (df["unit_price"] <= 0))].copy()
        stats["non_positive_rows_removed"] = before - len(df)

        missing_q, missing_p = int(df["quantity"].isna().sum()), int(df["unit_price"].isna().sum())
        if impute == "median":
            df["quantity"] = df["quantity"].fillna(df.groupby("product")["quantity"].transform("median")).fillna(df["quantity"].median())
            df["unit_price"] = df["unit_price"].fillna(df.groupby("product")["unit_price"].transform("median")).fillna(df["unit_price"].median())
            stats["quantity_filled"], stats["price_filled"] = missing_q, missing_p
        else:
            before = len(df)
            df = df.dropna(subset=["quantity", "unit_price"]).copy()
            stats["missing_rows_dropped"] = before - len(df)
        if df.empty:
            raise DataError("No usable rows left after cleaning.")
        df = df.reset_index(drop=True)
        meta["cleaning"] = stats
        meta["rows_after_cleaning"] = int(len(df))
        notes.append(f"Cleaning ({impute}): {start} rows -> {len(df)} rows. " + ", ".join(f"{k}={v}" for k, v in stats.items() if v))
        return pack(df, meta, notes)
