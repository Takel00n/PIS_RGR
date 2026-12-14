-- DQ1. Дублікати записів чарту: один трек двічі в один день в одному регіоні
SELECT ce.track_id, t.title, ce.chart_date, ce.region,
       COUNT(*)                     AS copies,
       STRING_AGG(ce.position::text, ', ' ORDER BY ce.entry_id) AS positions
FROM chart_entries ce
JOIN tracks t ON t.track_id = ce.track_id
GROUP BY ce.track_id, t.title, ce.chart_date, ce.region
HAVING COUNT(*) > 1
ORDER BY copies DESC, ce.chart_date;
