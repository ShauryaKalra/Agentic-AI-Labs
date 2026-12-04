"""Plugin 2: analyse the cleaned data (revenue and outliers)."""
from __future__ import annotations

from typing import Annotated

from semantic_kernel.functions import kernel_function

from .common import DataError, pack, to_float, unpack


class AnalysisPlugin:
    """Revenue calculation and outlier handling."""

    @kernel_function(name="calculate_revenue", description="Add a revenue column (quantity times unit_price) to every row.")
    def calculate_revenue(self, data: Annotated[str, "Data packet (JSON)"]) -> Annotated[str, "Data packet (JSON)"]:
        df, meta, notes = unpack(data)
        for col in ("quantity", "unit_price"):
            if col not in df.columns:
                raise DataError(f"Missing required column: {col}")
        if df[["quantity", "unit_price"]].isna().any().any():
            raise DataError("quantity or unit_price still has missing values. Run clean_data first.")
        df["revenue"] = (df["quantity"] * df["unit_price"]).round(2)
        notes.append(f"Calculated revenue for {len(df)} rows, total {df['revenue'].sum():,.2f}")
        return pack(df, meta, notes)

    @kernel_function(
        name="detect_outliers",
        description="Find unusually large or small order revenue within each product using the IQR rule, then flag or remove them.",
    )
    def detect_outliers(
        self,
        data: Annotated[str, "Data packet (JSON) that already has a revenue column"],
        factor: Annotated[str, "IQR multiplier, usually 1.5 (smaller flags more)"] = "1.5",
        action: Annotated[str, "'flag' keeps rows and adds is_outlier, 'remove' drops them"] = "remove",
    ) -> Annotated[str, "Data packet (JSON)"]:
        # Outliers are judged within each product. A 55,000 laptop is normal for laptops but
        # would look extreme next to keyboards, so one global fence would remove real sales.
        k = to_float(factor, "factor", minimum=0.1, maximum=10)
        if action not in ("flag", "remove"):
            raise DataError(f"action must be 'flag' or 'remove', got {action!r}")
        df, meta, notes = unpack(data)
        if "revenue" not in df.columns:
            raise DataError("No revenue column. Run calculate_revenue first.")
        if len(df) < 4:
            raise DataError("Need at least 4 rows to detect outliers.")
        grouped = df.groupby("product")["revenue"]
        q1, q3 = grouped.transform(lambda s: s.quantile(0.25)), grouped.transform(lambda s: s.quantile(0.75))
        low, high = q1 - k * (q3 - q1), q3 + k * (q3 - q1)
        enough = grouped.transform("count") >= 4  # tiny groups are not judged
        mask = enough & ((df["revenue"] < low) | (df["revenue"] > high))
        outliers = df[mask]
        meta["outliers"] = {
            "method": "IQR within each product",
            "factor": k,
            "count": int(mask.sum()),
            "order_ids": outliers["order_id"].tolist(),
            "revenue_in_outliers": round(float(outliers["revenue"].sum()), 2),
            "action": action,
        }
        if action == "remove":
            df = df[~mask].reset_index(drop=True)
        else:
            df = df.assign(is_outlier=mask.values)
        notes.append(f"Outliers ({action}): {int(mask.sum())} rows outside the per-product IQR fences (factor {k:g}): {outliers['order_id'].tolist()[:8]}")
        return pack(df, meta, notes)
