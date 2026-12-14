-- Q9. Тижнева динаміка прослуховувань артиста по регіонах
-- Роль: маркетолог (вибір вікна для наступного релізу).
SELECT date_trunc('week', ce.chart_date)::date AS week,
       ce.region,
       SUM(ce.streams)                         AS streams,
       MIN(ce.position)                        AS best_position,
       COUNT(DISTINCT ce.track_id)             AS tracks
FROM chart_entries ce
JOIN tracks t   ON t.track_id   = ce.track_id
JOIN artists ar ON ar.artist_id = t.artist_id
WHERE ar.artist_id = :artist_id
GROUP BY 1, ce.region
ORDER BY 1, ce.region;
