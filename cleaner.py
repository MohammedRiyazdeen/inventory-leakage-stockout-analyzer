from pathlib import Path
import pandas as pd


def clean_catalog(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Clean and normalize the SKU catalog DataFrame."""
    cleaned = df.copy()
    initial_rows = len(cleaned)

    cleaned["sku_id"] = cleaned["sku_id"].astype("string").str.strip().str.upper()
    cleaned["category"] = cleaned["category"].astype("string").str.strip()
    cleaned["unit_cost"] = pd.to_numeric(cleaned["unit_cost"], errors="coerce")
    cleaned["reorder_point"] = pd.to_numeric(cleaned["reorder_point"], errors="coerce")

    cleaned = cleaned.dropna(subset=["sku_id", "unit_cost", "reorder_point"])
    cleaned = cleaned[cleaned["unit_cost"] > 0]
    cleaned = cleaned.drop_duplicates(subset=["sku_id"], keep="first").reset_index(drop=True)

    report = {
        "catalog_initial_rows": initial_rows,
        "catalog_final_rows": len(cleaned),
        "catalog_dropped_rows": initial_rows - len(cleaned),
    }
    return cleaned, report


def clean_orders(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Clean order records, parse timestamps, and remove invalid or duplicate rows."""
    cleaned = df.copy()
    initial_rows = len(cleaned)

    cleaned["order_id"] = cleaned["order_id"].astype("string").str.strip().str.upper()
    cleaned["sku_id"] = cleaned["sku_id"].astype("string").str.strip().str.upper()
    cleaned["status"] = cleaned["status"].astype("string").str.strip().str.upper()

    cleaned["order_date"] = pd.to_datetime(cleaned["order_date"], errors="coerce")
    cleaned["qty"] = pd.to_numeric(cleaned["qty"], errors="coerce")

    valid_mask = (
        cleaned["order_id"].notna()
        & cleaned["sku_id"].notna()
        & cleaned["order_date"].notna()
        & cleaned["qty"].notna()
        & (cleaned["qty"] > 0)
    )
    cleaned = cleaned[valid_mask].copy()

    before_dedup = len(cleaned)
    cleaned = cleaned.drop_duplicates(subset=["order_id"], keep="first").reset_index(drop=True)
    duplicates_removed = before_dedup - len(cleaned)

    report = {
        "orders_initial_rows": initial_rows,
        "orders_final_rows": len(cleaned),
        "orders_invalid_or_missing_dropped": initial_rows - before_dedup,
        "orders_duplicates_removed": duplicates_removed,
    }
    return cleaned, report


def run_cleaning(data_dir: Path = Path("data")) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, int]]:
    """Load raw CSVs, run cleaning steps, and save cleaned outputs."""
    raw_orders = pd.read_csv(data_dir / "raw_orders.csv")
    raw_catalog = pd.read_csv(data_dir / "raw_sku_catalog.csv")

    cleaned_catalog, catalog_report = clean_catalog(raw_catalog)
    cleaned_orders, orders_report = clean_orders(raw_orders)

    cleaned_catalog.to_csv(data_dir / "clean_sku_catalog.csv", index=False)
    cleaned_orders.to_csv(data_dir / "clean_orders.csv", index=False)

    summary_report = {**catalog_report, **orders_report}
    return cleaned_orders, cleaned_catalog, summary_report


if __name__ == "__main__":
    orders_df, catalog_df, report = run_cleaning()
    print("Cleaning Summary:", report)
    print("\nCleaned Orders Sample:")
    print(orders_df.head(5))