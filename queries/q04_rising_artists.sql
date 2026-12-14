-- Q4. Перспективні артисти: швидке зростання прослуховувань за невеликої фан-бази
-- Роль: A&R-менеджер. CTE, умовна агрегація FILTER, HAVING.
WITH halves AS (
    SELECT t.artist_id,
           SUM(ce.streams) FILTER (WHERE ce.chart_date <  :split_date) AS streams_before,
           SUM(ce.streams) FILTER (WHERE ce.chart_date >= :split_date) AS streams_after,
           SUM(ce.streams)                                             AS streams_total
    FROM chart_entries ce
    JOIN tracks t ON t.track_id = ce.track_id
    WHERE ce.region = :region
    GROUP BY t.artist_id
    HAVING SUM(ce.streams) FILTER (WHERE ce.chart_date >= :split_date) > 0
)
SELECT ar.name                                             AS artist,
       ar.nb_fans,
       h.streams_before,
       h.streams_after,
       ROUND(h.streams_after::numeric / NULLIF(h.streams_before, 0), 2) AS growth_x,
       ROUND(h.streams_total::numeric / NULLIF(ar.nb_fans, 0), 1)       AS streams_per_fan
FROM halves h
JOIN artists ar ON ar.artist_id = h.artist_id
WHERE ar.nb_fans <= :max_fans
ORDER BY growth_x DESC NULLS FIRST, streams_per_fan DESC
LIMIT :limit;
