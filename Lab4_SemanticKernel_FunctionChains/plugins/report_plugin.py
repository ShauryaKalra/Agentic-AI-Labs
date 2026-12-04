"""Plugin 3: turn the analysed data into a readable summary."""
from __future__ import annotations

import json
from typing import Annotated

from semantic_kernel.functions import kernel_function

from .common import DataError, unpack


class ReportPlugin:
    """Summaries of revenue by group and a final text report."""

    @kernel_function(name="revenue_by_group", description="Total revenue and order count per region, product or month.")
    def revenue_by_group(
        self,
        data: Annotated[str, "Data packet (JSON) with a revenue column"],
        group_by: Annotated[str, "'region', 'product' or 'month'"] = "region",
    ) -> Annotated[str, "JSON list of groups, highest revenue first"]:
        if group_by not in ("region", "product", "month"):
            raise DataError(f"group_by must be 'region', 'product' or 'month', got {group_by!r}")
        df, _, _ = unpack(data)
        if "revenue" not in df.columns:
            raise DataError("No revenue column. Run calculate_revenue first.")
        key = df["date"].str[:7] if group_by == "month" else df[group_by]
        grouped = df.groupby(key)["revenue"].agg(["sum", "count"]).sort_values("sum", ascending=False)
        return json.dumps([{group_by: str(i), "revenue": round(float(r["sum"]), 2), "orders": int(r["count"])} for i, r in grouped.iterrows()])

    @kernel_function(name="generate_summary", description="Write a plain text sales report from a data packet that has revenue.")
    def generate_summary(self, data: Annotated[str, "Data packet (JSON) with a revenue column"]) -> Annotated[str, "Text report"]:
        df, meta, notes = unpack(data)
        if "revenue" not in df.columns:
            raise DataError("No revenue column. Run calculate_revenue first.")
        if df.empty:
            raise DataError("No rows to summarise.")
        total = float(df["revenue"].sum())
        by_region = df.groupby("region")["revenue"].sum().sort_values(ascending=False)
        by_product = df.groupby("product")["revenue"].sum().sort_values(ascending=False)
        by_month = df.groupby(df["date"].str[:7])["revenue"].sum()
        lines = [
            "SALES REPORT",
            "=" * 40,
            f"Source file      : {meta.get('source', 'unknown')}",
            f"Orders analysed  : {len(df)}",
            f"Total revenue    : {total:,.2f}",
            f"Average order    : {df['revenue'].mean():,.2f}",
            f"Median order     : {df['revenue'].median():,.2f}",
            "",
            "Revenue by region:",
        ]
        lines += [f"  {name:<8} {value:>14,.2f}  ({value / total:.0%})" for name, value in by_region.items()]
        lines += ["", "Top products:"]
        lines += [f"  {name:<12} {value:>14,.2f}" for name, value in by_product.head(3).items()]
        lines += ["", f"Best month       : {by_month.idxmax()} ({by_month.max():,.2f})", f"Weakest month    : {by_month.idxmin()} ({by_month.min():,.2f})"]
        out = meta.get("outliers")
        if out:
            lines += ["", f"Outliers {'removed' if out['action'] == 'remove' else 'flagged'}: {out['count']} order(s) worth {out['revenue_in_outliers']:,.2f} outside the normal range for their product."]
        if notes:
            lines += ["", "Processing log:"] + [f"  - {n}" for n in notes]
        return "\n".join(lines)
