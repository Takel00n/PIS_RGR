-- Q5. «Довгожителі» чарту: треки, що трималися в топі довше за середнє по своєму жанру
-- Роль: маркетолог. CTE + корельований підзапит.
WITH life AS (
    SELECT t.track_id, t.title, t.artist_id, al.genre_id,
           COUNT(*)            AS days_in_chart,
           MIN(ce.chart_date)  AS first_day,
           MAX(ce.chart_date)  AS last_day
    FROM chart_entries ce
    JOIN tracks t  ON t.track_id  = ce.track_id
    JOIN albums al ON al.album_id = t.album_id
    WHERE ce.region = :region
    GROUP BY t.track_id, t.title, t.artist_id, al.genre_id
)
SELECT l.title, ar.name AS artist, g.name AS genre, l.days_in_chart, l.first_day, l.last_day,
       ROUND((SELECT AVG(x.days_in_chart) FROM life x WHERE x.genre_id = l.genre_id), 1) AS genre_avg_days
FROM life l
JOIN artists ar ON ar.artist_id = l.artist_id
LEFT JOIN genres g ON g.genre_id = l.genre_id
WHERE l.days_in_chart > (SELECT AVG(x.days_in_chart) FROM life x WHERE x.genre_id = l.genre_id)
ORDER BY l.days_in_chart DESC
LIMIT :limit;
