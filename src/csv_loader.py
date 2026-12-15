"""Case-sensitive, project-root-relative CSV discovery and parsing."""
import csv
from datetime import datetime
from pathlib import Path

PROCESSED_RELATIVE = Path("data") / "processed" / "superstore_clean.csv"
RAW_RELATIVE = Path("data") / "raw" / "Sample-Superstore.csv"


def find_dataset(project_root: Path) -> Path:
    """Prefer the cleaned export, falling back to the preserved source CSV."""
    root = Path(project_root).resolve()
    processed = root / PROCESSED_RELATIVE
    raw = root / RAW_RELATIVE
    if processed.is_file():
        return processed
    if raw.is_file():
        return raw
    raise FileNotFoundError(
        "Sales dataset not found. Expected either "
        f"'{PROCESSED_RELATIVE.as_posix()}' or '{RAW_RELATIVE.as_posix()}' "
        f"under the project root: {root}. Make sure the CSV is committed to "
        "GitHub with the exact filename capitalization."
    )


def load_rows(project_root: Path):
    """Load and normalize the selected CSV without relying on the process CWD."""
    path = find_dataset(project_root)
    encoding = "utf-8" if path.name == PROCESSED_RELATIVE.name else "latin-1"
    with path.open(encoding=encoding, newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError(f"Sales dataset is empty: {path}")

    required = {"Order Date", "Order ID", "Region", "Category", "Sales", "Profit", "Quantity", "Discount"}
    missing = required.difference(rows[0])
    if missing:
        raise ValueError(f"Sales dataset at {path} is missing columns: {', '.join(sorted(missing))}")

    for row in rows:
        row["Sales"] = float(row["Sales"])
        row["Profit"] = float(row["Profit"])
        row["Quantity"] = int(float(row["Quantity"]))
        row["Discount"] = float(row["Discount"])
        date = row["Order Date"]
        row["_date"] = datetime.strptime(date, "%Y-%m-%d" if "-" in date else "%m/%d/%Y")
        row["_year"] = str(row["_date"].year)
    return rows
