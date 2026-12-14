-- Q1. Топ треків регіону за сумою прослуховувань за період
-- Роль: маркетолог. JOIN 4 таблиць, GROUP BY.
SELECT t.track_id,
       t.title,
       ar.name                         AS artist,
       COALESCE(al.title, '—')         AS album,
       SUM(ce.streams)                 AS total_streams,
       COUNT(*)                        AS days_in_chart,
       MIN(ce.position)                AS best_position
FROM chart_entries ce
JOIN tracks  t  ON t.track_id   = ce.track_id
JOIN artists ar ON ar.artist_id = t.artist_id
LEFT JOIN albums al ON al.album_id = t.album_id
WHERE ce.region = :region
  AND ce.chart_date BETWEEN :date_from AND :date_to
GROUP BY t.track_id, t.title, ar.name, al.title
ORDER BY total_streams DESC
LIMIT :limit;
