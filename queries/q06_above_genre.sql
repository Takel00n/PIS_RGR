-- Q6. Треки, чиї середньодобові прослуховування вищі за середнє свого жанру
-- Роль: A&R-менеджер. Підзапит у FROM + порівняння з показником жанру.
WITH track_avg AS (
    SELECT t.track_id, al.genre_id, AVG(ce.streams) AS avg_daily
    FROM chart_entries ce
    JOIN tracks t  ON t.track_id  = ce.track_id
    JOIN albums al ON al.album_id = t.album_id
    WHERE ce.region = :region
    GROUP BY t.track_id, al.genre_id
)
SELECT t.title, ar.name AS artist, g.name AS genre,
       ROUND(ta.avg_daily)                                   AS avg_daily_streams,
       ROUND(ga.genre_avg)                                   AS genre_avg_daily,
       ROUND(100.0 * (ta.avg_daily / ga.genre_avg - 1), 1)   AS above_pct
FROM track_avg ta
JOIN (SELECT genre_id, AVG(avg_daily) AS genre_avg FROM track_avg GROUP BY genre_id) ga
     ON ga.genre_id = ta.genre_id
JOIN tracks t   ON t.track_id   = ta.track_id
JOIN artists ar ON ar.artist_id = t.artist_id
JOIN genres g   ON g.genre_id   = ta.genre_id
WHERE ta.avg_daily > ga.genre_avg
ORDER BY above_pct DESC
LIMIT :limit;
