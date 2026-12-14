-- Довідник для фільтрів дашборду: регіони, межі дат, артисти
SELECT region, MIN(chart_date) AS date_from, MAX(chart_date) AS date_to, COUNT(*) AS entries
FROM chart_entries GROUP BY region ORDER BY entries DESC;
