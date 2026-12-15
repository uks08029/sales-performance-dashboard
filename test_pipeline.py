import pandas as pd
from src.pipeline import load_and_clean, summary_tables

def test_dataset_shape_and_required_fields():
    df=load_and_clean()
    assert len(df)==9994
    assert df['Order ID'].nunique()>0
    assert df['Order Date'].notna().all()

def test_financial_totals_reconcile_to_source():
    raw=pd.read_csv('data/raw/Sample-Superstore.csv',encoding='latin-1')
    clean=load_and_clean()
    assert abs(raw.Sales.sum()-clean.Sales.sum())<0.01
    assert abs(raw.Profit.sum()-clean.Profit.sum())<0.01

def test_summaries_reconcile():
    df=load_and_clean(); tables=summary_tables(df)
    assert abs(tables['region'].Sales.sum()-df.Sales.sum())<0.01
    assert abs(tables['product'].Profit.sum()-df.Profit.sum())<0.01
