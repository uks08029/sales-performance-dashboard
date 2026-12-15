# Oracle implementation

`schema.sql` defines a transaction fact and five dimensions. `row_id` identifies source lines; order count must use `COUNT(DISTINCT order_id)`. Dates use `YYYYMMDD` integer keys. Before loading, generate distinct dimensions and map source keys to surrogate keys. SQL*Loader or SQL Developer Import Data can load the generated CSV; stage source values first, then use `MERGE` for dimensions and insert facts. Set Oracle `NLS_DATE_FORMAT` explicitly for staging dates. Check the CSV header/encoding and use UTF-8. The included DDL uses Oracle identity columns (12c+).

```mermaid
erDiagram
 DIM_DATE ||--o{ FACT_SALES : order_date
 DIM_DATE ||--o{ FACT_SALES : ship_date
 DIM_CUSTOMER ||--o{ FACT_SALES : places
 DIM_PRODUCT ||--o{ FACT_SALES : contains
 DIM_GEOGRAPHY ||--o{ FACT_SALES : occurs_in
 DIM_SHIPPING ||--o{ FACT_SALES : ships_via
```
