import csv
from pathlib import Path
import pytest
from src.csv_loader import find_dataset, load_rows, PROCESSED_RELATIVE, RAW_RELATIVE


def test_loader_falls_back_to_raw_if_processed_file_is_absent(tmp_path):
    raw = tmp_path / RAW_RELATIVE
    raw.parent.mkdir(parents=True)
    with raw.open('w', encoding='latin-1', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=['Order Date','Order ID','Region','Category','Sales','Profit','Quantity','Discount'])
        writer.writeheader()
        writer.writerow({'Order Date':'1/2/2017','Order ID':'A-1','Region':'West','Category':'Office Supplies','Sales':'10','Profit':'2','Quantity':'1','Discount':'0'})
    assert find_dataset(tmp_path) == raw
    assert load_rows(tmp_path)[0]['_year'] == '2017'


def test_loader_reports_both_expected_case_sensitive_paths(tmp_path):
    with pytest.raises(FileNotFoundError) as exc:
        load_rows(tmp_path)
    message = str(exc.value)
    assert PROCESSED_RELATIVE.as_posix() in message
    assert RAW_RELATIVE.as_posix() in message
    assert str(tmp_path.resolve()) in message
