-- Q2. Частка жанрів у прослуховуваннях по регіонах
-- Роль: A&R-менеджер. JOIN genres → albums → tracks → chart_entries, віконна функція.
SELECT ce.region,
       g.name                                   AS genre,
       SUM(ce.streams)                          AS streams,
       COUNT(DISTINCT t.track_id)               AS tracks,
       ROUND(100.0 * SUM(ce.streams)
             / SUM(SUM(ce.streams)) OVER (PARTITION BY ce.region), 1) AS share_pct
FROM chart_entries ce
JOIN tracks t  ON t.track_id  = ce.track_id
JOIN albums al ON al.album_id = t.album_id
JOIN genres g  ON g.genre_id  = al.genre_id
WHERE ce.chart_date BETWEEN :date_from AND :date_to
GROUP BY ce.region, g.name
ORDER BY ce.region, streams DESC;
