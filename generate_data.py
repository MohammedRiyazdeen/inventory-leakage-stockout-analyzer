from pathlib import Path
import numpy as np
import pandas as pd

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

rng = np.random.default_rng(42)


catalog = pd.DataFrame({
    "sku_id": ["SKU-101", " sku-102 ", "SKU-103", "SKU-104", "SKU-105"],
    "category": ["Dairy", "Beverages", "Snacks", "Staples", "Personal Care"],
    "unit_cost": [45.0, 30.0, 20.0, 85.0, 120.0],
    "reorder_point": [25, 40, 30, 20, 15],
})
catalog.to_csv(DATA_DIR / "raw_sku_catalog.csv", index=False)


n_rows = 120
sku_choices = ["SKU-101", " sku-102 ", "SKU-103", "SKU-104", "SKU-105", "SKU-999_UNKNOWN"]
statuses = ["DELIVERED", "CANCELLED", "RETURNED", "STOCKOUT_FAIL"]

df = pd.DataFrame({
    "order_id": [f"ORD-{1000 + i}" for i in range(n_rows)],
    "order_date": pd.date_range("2026-11-01", periods=n_rows, freq="3h").astype(str),
    "sku_id": rng.choice(sku_choices, size=n_rows, p=[0.22, 0.22, 0.20, 0.18, 0.13, 0.05]),
    "qty": rng.integers(1, 8, size=n_rows),
    "status": rng.choice(statuses, size=n_rows, p=[0.70, 0.12, 0.08, 0.10]),
})


df.loc[3, "qty"] = -2                     
df.loc[7, "order_date"] = "not-a-date"      
df.loc[12, "sku_id"] = None                 
df = pd.concat([df, df.iloc[[0, 1]]], ignore_index=True)  

df.to_csv(DATA_DIR / "raw_orders.csv", index=False)
print(f"Wrote {len(df)} order rows and {len(catalog)} catalog rows to {DATA_DIR}/")