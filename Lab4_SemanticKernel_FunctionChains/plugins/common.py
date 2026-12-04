"""Shared helpers for passing data between chained functions.

Every function takes and returns a JSON string (a "packet"):
    {"records": [ {...row...}, ... ], "meta": {...}, "notes": ["what happened", ...]}
JSON strings are used because Semantic Kernel passes arguments between functions as
plain values, so a DataFrame cannot travel directly.
"""
from __future__ import annotations

import json
from typing import Any

import pandas as pd

REQUIRED_COLUMNS = ["order_id", "date", "region", "product", "quantity", "unit_price"]


class DataError(ValueError):
    """Raised when input data is missing, malformed or unusable."""


def pack(df: pd.DataFrame, meta: dict | None = None, notes: list[str] | None = None) -> str:
    # to_json turns NaN into null, which is valid JSON
    records = json.loads(df.to_json(orient="records"))
    return json.dumps({"records": records, "meta": meta or {}, "notes": notes or []})


def unpack(data: str) -> tuple[pd.DataFrame, dict, list[str]]:
    if not isinstance(data, str) or not data.strip():
        raise DataError("No data received. The previous step returned nothing.")
    try:
        packet = json.loads(data)
    except json.JSONDecodeError as exc:
        raise DataError(f"Input is not valid JSON: {exc.msg}") from exc
    if not isinstance(packet, dict) or "records" not in packet:
        raise DataError("Input is not a data packet (missing 'records').")
    df = pd.DataFrame(packet["records"])
    return df, dict(packet.get("meta", {})), list(packet.get("notes", []))


def to_float(value: Any, name: str, minimum: float | None = None, maximum: float | None = None) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise DataError(f"'{name}' must be a number, got {value!r}") from exc
    if minimum is not None and number < minimum:
        raise DataError(f"'{name}' must be at least {minimum}, got {number}")
    if maximum is not None and number > maximum:
        raise DataError(f"'{name}' must be at most {maximum}, got {number}")
    return number
