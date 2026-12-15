-- Executive totals
SELECT SUM(sales) total_sales, SUM(profit) total_profit, SUM(profit)/NULLIF(SUM(sales),0) profit_margin, COUNT(DISTINCT order_id) orders FROM fact_sales;
-- Annual trend
SELECT d.calendar_year, d.month_no, SUM(f.sales) sales, SUM(f.profit) profit FROM fact_sales f JOIN dim_date d ON d.date_key=f.order_date_key GROUP BY d.calendar_year,d.month_no ORDER BY 1,2;
-- Regional performance
SELECT g.region, SUM(f.sales) sales, SUM(f.profit) profit, COUNT(DISTINCT f.order_id) orders FROM fact_sales f JOIN dim_geography g ON g.geo_key=f.geo_key GROUP BY g.region ORDER BY sales DESC;
-- Product groups at a loss
SELECT p.category,p.sub_category,SUM(f.sales) sales,SUM(f.profit) profit FROM fact_sales f JOIN dim_product p ON p.product_key=f.product_key GROUP BY p.category,p.sub_category HAVING SUM(f.profit)<0 ORDER BY profit;
-- Discount and profit (descriptive)
SELECT discount, COUNT(*) rows_count, SUM(sales) sales, SUM(profit) profit FROM fact_sales GROUP BY discount ORDER BY discount;
