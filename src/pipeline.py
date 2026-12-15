from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/Sample-Superstore.csv"
OUT = ROOT / "data/processed"
DATE_COLS = ["Order Date", "Ship Date"]
NUMERIC = ["Row ID", "Postal Code", "Sales", "Quantity", "Discount", "Profit"]

def load_and_clean(path=RAW):
    df = pd.read_csv(path, encoding="latin-1")
    df.columns = [c.strip() for c in df.columns]
    required = {"Order ID", "Order Date", "Ship Date", "Customer ID", "Product ID", "Sales", "Profit", "Quantity", "Discount", "Region", "Category", "Sub-Category"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Dataset missing required columns: {sorted(missing)}")
    df = df.drop_duplicates().copy()
    for c in DATE_COLS:
        df[c] = pd.to_datetime(df[c], errors="coerce")
    for c in NUMERIC:
        if c in df:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    df["Order Year"] = df["Order Date"].dt.year.astype("Int64")
    df["Order Month"] = df["Order Date"].dt.to_period("M").astype("string")
    df["Shipping Days"] = (df["Ship Date"] - df["Order Date"]).dt.days
    return df

def quality_report(raw_path=RAW, clean=None):
    raw = pd.read_csv(raw_path, encoding="latin-1")
    clean = clean if clean is not None else load_and_clean(raw_path)
    return {"source_rows": int(len(raw)), "clean_rows": int(len(clean)), "duplicates_removed": int(len(raw)-len(clean)),
            "columns": int(len(clean.columns)), "missing_by_column": {k:int(v) for k,v in clean.isna().sum().items()},
            "invalid_order_dates": int(clean["Order Date"].isna().sum()), "negative_sales_rows": int(clean["Sales"].lt(0).sum()),
            "negative_profit_rows": int(clean["Profit"].lt(0).sum()), "date_min": str(clean["Order Date"].min().date()),
            "date_max": str(clean["Order Date"].max().date())}

def summary_tables(df):
    return {"monthly": df.groupby("Order Month", dropna=False).agg(Sales=("Sales","sum"),Profit=("Profit","sum"),Orders=("Order ID","nunique")).reset_index(),
            "region": df.groupby("Region").agg(Sales=("Sales","sum"),Profit=("Profit","sum"),Orders=("Order ID","nunique")).sort_values("Sales",ascending=False).reset_index(),
            "product": df.groupby(["Category","Sub-Category"]).agg(Sales=("Sales","sum"),Profit=("Profit","sum"),Quantity=("Quantity","sum")).sort_values("Sales",ascending=False).reset_index()}

def run():
    OUT.mkdir(parents=True, exist_ok=True)
    df=load_and_clean()
    df.to_csv(OUT/"superstore_clean.csv",index=False)
    for name,table in summary_tables(df).items(): table.to_csv(OUT/f"{name}_summary.csv",index=False)
    (OUT/"quality_report.json").write_text(json.dumps(quality_report(clean=df),indent=2),encoding="utf-8")
    return df

if __name__ == "__main__":
    data=run()
    print(f"Clean rows: {len(data):,}; sales: ${data.Sales.sum():,.2f}; profit: ${data.Profit.sum():,.2f}")
