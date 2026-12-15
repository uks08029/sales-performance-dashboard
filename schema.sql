-- Oracle star schema for Sample Superstore. Load dimensions before FACT_SALES.
CREATE TABLE dim_date (date_key NUMBER(8) PRIMARY KEY, full_date DATE NOT NULL, calendar_year NUMBER(4), quarter_no NUMBER(1), month_no NUMBER(2), month_name VARCHAR2(12));
CREATE TABLE dim_customer (customer_key NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY, customer_id VARCHAR2(20) UNIQUE, customer_name VARCHAR2(120), segment VARCHAR2(30));
CREATE TABLE dim_product (product_key NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY, product_id VARCHAR2(30) UNIQUE, product_name VARCHAR2(300), category VARCHAR2(50), sub_category VARCHAR2(50));
CREATE TABLE dim_geography (geo_key NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY, country VARCHAR2(80), region VARCHAR2(30), state VARCHAR2(80), city VARCHAR2(100), postal_code VARCHAR2(20));
CREATE TABLE dim_shipping (shipping_key NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY, ship_mode VARCHAR2(40));
CREATE TABLE fact_sales (row_id NUMBER PRIMARY KEY, order_id VARCHAR2(30) NOT NULL, order_date_key NUMBER(8) REFERENCES dim_date(date_key), ship_date_key NUMBER(8) REFERENCES dim_date(date_key), customer_key NUMBER REFERENCES dim_customer(customer_key), product_key NUMBER REFERENCES dim_product(product_key), geo_key NUMBER REFERENCES dim_geography(geo_key), shipping_key NUMBER REFERENCES dim_shipping(shipping_key), sales NUMBER(14,2), quantity NUMBER(10), discount NUMBER(7,4), profit NUMBER(14,2));
CREATE INDEX ix_fact_order ON fact_sales(order_id);
CREATE INDEX ix_fact_date ON fact_sales(order_date_key);
