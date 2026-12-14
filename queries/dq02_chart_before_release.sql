-- DQ2. Бізнес-правило: трек не може бути в чарті раніше дати релізу альбому
SELECT t.title, ar.name AS artist, al.title AS album, al.release_date,
       MIN(ce.chart_date)                    AS first_chart_day,
       al.release_date - MIN(ce.chart_date)  AS days_early
FROM chart_entries ce
JOIN tracks t   ON t.track_id   = ce.track_id
JOIN albums al  ON al.album_id  = t.album_id
JOIN artists ar ON ar.artist_id = t.artist_id
GROUP BY t.title, ar.name, al.title, al.release_date
HAVING MIN(ce.chart_date) < al.release_date
ORDER BY days_early DESC;
