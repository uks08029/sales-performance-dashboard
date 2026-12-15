# Sales Performance Dashboard

Interactive retail analytics for the Sample Superstore transaction dataset. Python, pandas, NumPy, Plotly and Streamlit power the analysis; Oracle SQL and Power BI assets are included.

## Quick start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m src.stdlib_pipeline
streamlit run app.py
```

Open `http://localhost:8501`. The dashboard reads `data/processed/superstore_clean.csv`, creating it from `data/raw/Sample-Superstore.csv` when needed. Use **Data Quality** for source validation and completeness details. For the pandas-based ETL/EDA path, run `python -m src.pipeline`; automated pipeline tests run with `pytest`.

## Project layout

- `data/raw/` source CSV; `data/processed/` cleaned CSV and reproducible summary outputs.
- `src/` reusable loading, cleaning, validation and EDA functions.
- `app.py` six-page interactive dashboard.
- `sql/` Oracle star-schema DDL, analytic query examples and ER diagram.
- `powerbi/` DAX measures and a model/visual implementation guide.
- `reports/` generated analysis report and figures.
- `.streamlit/config.toml` theme; `requirements.txt` and `packages.txt` support Community Cloud.

## Data and interpretation

The source is the public 9,994-row Sample Superstore dataset (2014–2017). Raw input is preserved. The pipeline standardizes column names, parses dates, converts numeric fields, removes exact duplicate records and flags missing values; it does not impute sales or profit. Inspection of this copy found zero duplicate records and zero missing cells. Metrics are recalculated from the included CSV at runtime. Profit margin is total profit divided by total sales. “Orders” counts distinct order IDs; transaction rows are not orders.

Validated totals: sales **$2,297,200.86**, profit **$286,397.02**, profit margin **12.47%**, **5,009** distinct orders, **793** customers and **37,873** units. The West has the most sales (**$725,457.82**) and profit (**$108,418.45**). The Tables sub-category has the lowest profit (**-$17,725.48**). These are full-dataset totals from the provided CSV.

Data provenance: [public source repository](https://github.com/Sonu1747/E-commerce-sales-analysis). Dataset is supplied for demonstration and should be checked for licensing/fitness before commercial use.

## Deploy to Streamlit Community Cloud

Push this repository to your own GitHub account, then create an app in Streamlit Community Cloud with `app.py` as the entry point. Ensure the raw CSV is committed (or configure a private data source), and keep `requirements.txt` at repository root. No deployment URL is claimed until you deploy it. Never commit secrets.

## Power BI

Import `data/processed/superstore_clean.csv` using the steps in `powerbi/README.md`; measures are in `powerbi/measures.dax`.

## Oracle SQL

Run `sql/schema.sql`, load dimensions before `FACT_SALES`, then consult `sql/analysis_queries.sql`. The CSV load procedure varies by Oracle client and is documented in `sql/README.md`.

## Report

`reports/sales_performance_report.pdf` is generated from the actual source data by `python -m src.standalone_report`. Rebuild after replacing the CSV. It includes vector charts and verified dataset totals.

## Validation

`python -m unittest tests.test_source_validation -v` checks source row count, required columns, date parsing, unique row IDs and reconciled sales/profit totals using Python's standard library. `pytest -q` additionally runs the pandas cleaning and summary reconciliation tests when analytics dependencies are available.
