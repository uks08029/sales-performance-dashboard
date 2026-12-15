import csv
from pathlib import Path
from src.csv_loader import load_rows

ROOT = Path(__file__).resolve().parents[1]


def test_dashboard_loader_reads_project_csv_and_reconciles_totals():
    rows = load_rows(ROOT)
    assert len(rows) == 9994
    assert round(sum(row['Sales'] for row in rows), 2) == 2297200.86
    assert round(sum(row['Profit'] for row in rows), 2) == 286397.02
    assert len({row['Order ID'] for row in rows}) == 5009


def test_preferred_processed_export_is_the_project_file():
    from src.csv_loader import find_dataset, PROCESSED_RELATIVE
    assert find_dataset(ROOT) == ROOT / PROCESSED_RELATIVE


def test_processed_region_summary_reconciles():
    summary = ROOT / 'data' / 'processed' / 'region_summary.csv'
    with summary.open(encoding='utf-8', newline='') as handle:
        rows = list(csv.DictReader(handle))
    assert round(sum(float(row['Sales']) for row in rows), 2) == 2297200.86
    assert round(sum(float(row['Profit']) for row in rows), 2) == 286397.02
