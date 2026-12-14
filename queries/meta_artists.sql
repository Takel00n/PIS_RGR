-- Довідник артистів для фільтра дашборду (пошук за частиною імені)
SELECT ar.artist_id, ar.name, ar.nb_fans, SUM(ce.streams) AS total_streams
FROM artists ar
JOIN tracks t         ON t.artist_id = ar.artist_id
JOIN chart_entries ce ON ce.track_id = t.track_id
WHERE ar.name ILIKE '%' || :q || '%'
GROUP BY ar.artist_id, ar.name, ar.nb_fans
ORDER BY total_streams DESC
LIMIT :limit;
