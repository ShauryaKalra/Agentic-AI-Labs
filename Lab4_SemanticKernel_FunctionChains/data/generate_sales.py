"""Generate the messy sample sales dataset used by the function chains.

The data is synthetic (fixed random seed). Problems are planted on purpose so the
cleaning and outlier steps have real work to do.
Run: python data/generate_sales.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
n = 300

products = {"Laptop": 55000, "Phone": 22000, "Tablet": 18000, "Headphones": 2500, "Keyboard": 1500, "Monitor": 12000}
names = rng.choice(list(products), n, p=[0.12, 0.2, 0.1, 0.25, 0.18, 0.15])
price = np.array([products[p] for p in names]) * rng.uniform(0.95, 1.05, n)
quantity = rng.integers(1, 9, n).astype(float)
dates = pd.to_datetime("2024-01-01") + pd.to_timedelta(rng.integers(0, 180, n), unit="D")

df = pd.DataFrame(
    {
        "order_id": [f"O{i:04d}" for i in range(1, n + 1)],
        "date": dates.strftime("%Y-%m-%d"),
        "region": rng.choice(["North", "South", "East", "West"], n),
        "product": names,
        "quantity": quantity,
        "unit_price": price.round(2),
    }
)

# Planted problems
df.loc[[5, 41, 77, 120, 188, 230, 250, 271], "quantity"] = np.nan         # missing quantity
df.loc[[12, 66, 140, 199, 260, 288], "unit_price"] = np.nan               # missing price
df.loc[[30, 90, 150, 210, 270], "quantity"] = -3                          # impossible quantity
df.loc[[18, 99, 177], "date"] = ["not a date", "2024-13-45", ""]          # bad dates
df.loc[[3, 55, 130], "region"] = ["north ", "SOUTH", " East"]             # messy text
df.loc[[22, 111, 205, 281], "quantity"] = [400, 350, 500, 420]            # extreme quantities
df = pd.concat([df, df.iloc[[8, 44, 100, 160, 222, 290, 295]]], ignore_index=True)  # duplicates

out = Path(__file__).parent / "sales.csv"
df.to_csv(out, index=False)
print(f"Wrote {len(df)} rows to {out}")
