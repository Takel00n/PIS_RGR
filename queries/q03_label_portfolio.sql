-- Q3. Портфель лейблів: лише лейбли з кількома треками в чарті
-- Роль: керівник лейблу. GROUP BY + HAVING.
SELECT lb.name                                  AS label,
       COUNT(DISTINCT t.track_id)               AS tracks_in_chart,
       COUNT(DISTINCT al.artist_id)             AS artists,
       SUM(ce.streams)                          AS total_streams,
       ROUND(AVG(ce.position), 1)               AS avg_position,
       MIN(ce.position)                         AS best_position
FROM chart_entries ce
JOIN tracks t   ON t.track_id  = ce.track_id
JOIN albums al  ON al.album_id = t.album_id
JOIN labels lb  ON lb.label_id = al.label_id
WHERE ce.region = :region
GROUP BY lb.name
HAVING COUNT(DISTINCT t.track_id) >= :min_tracks
ORDER BY total_streams DESC;
