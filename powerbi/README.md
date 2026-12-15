# Power BI implementation

Import `data/processed/superstore_clean.csv` with Get Data → Text/CSV. Set Order Date and Ship Date to Date; Sales and Profit to Fixed decimal; Discount to Decimal Number; Quantity and Row ID to Whole Number. Use the DAX measures in `measures.dax` (create each measure separately). For a production model, create a marked calendar table and relate it to Order Date; use an inactive relationship for Ship Date.

Suggested report pages: Executive (sales/profit/order cards, monthly line, category mix); Product (category/sub-category matrix and profit bars); Geography (state/region map or treemap); Profit (margin and discount scatter); Quality (missing postal codes, negative-profit rows). Add year, region, segment, and category slicers. Use distinct order count; row count is not order count. Format sales/profit as currency and margin as percentage.
