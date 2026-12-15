import csv
import unittest
from pathlib import Path

SOURCE=Path(__file__).parents[1]/'data/raw/Sample-Superstore.csv'

class SourceValidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with SOURCE.open(encoding='latin-1',newline='') as f:
            cls.rows=list(csv.DictReader(f))
    def test_row_count_and_fields(self):
        self.assertEqual(len(self.rows),9994)
        self.assertTrue({'Order ID','Order Date','Customer ID','Product ID','Sales','Profit','Quantity'} <= set(self.rows[0]))
    def test_actual_dataset_totals(self):
        sales=sum(float(r['Sales']) for r in self.rows)
        profit=sum(float(r['Profit']) for r in self.rows)
        self.assertAlmostEqual(sales,2297200.86,places=2)
        self.assertAlmostEqual(profit,286397.02,places=2)
    def test_row_ids_unique_and_dates_parse(self):
        self.assertEqual(len({r['Row ID'] for r in self.rows}),len(self.rows))
        from datetime import datetime
        for row in self.rows:
            datetime.strptime(row['Order Date'],'%m/%d/%Y')
    def test_processed_csv_and_summary_reconcile(self):
        processed=SOURCE.parents[1]/'processed/superstore_clean.csv'
        with processed.open(encoding='utf-8',newline='') as f: clean=list(csv.DictReader(f))
        self.assertEqual(len(clean),len(self.rows))
        self.assertAlmostEqual(sum(float(r['Sales']) for r in clean),2297200.86,places=2)
        summary=processed.parent/'region_summary.csv'
        with summary.open(encoding='utf-8',newline='') as f: regions=list(csv.DictReader(f))
        self.assertAlmostEqual(sum(float(r['Sales']) for r in regions),2297200.86,places=2)

if __name__=='__main__': unittest.main()
