-- Q10. Охоплення регіонів: артисти, присутні в чартах кількох країн
-- Ролі: A&R-менеджер, керівник лейблу. JOIN 3 таблиць, HAVING, скалярний підзапит.
SELECT ar.artist_id,
       ar.name                                       AS artist,
       (SELECT g.name
          FROM tracks t2
          JOIN albums al ON al.album_id = t2.album_id
          JOIN genres g  ON g.genre_id  = al.genre_id
         WHERE t2.artist_id = ar.artist_id
         GROUP BY g.name ORDER BY COUNT(*) DESC, g.name LIMIT 1) AS main_genre,
       COUNT(DISTINCT ce.region)                     AS regions,
       STRING_AGG(DISTINCT ce.region, ', ')          AS region_list,
       SUM(ce.streams)                               AS total_streams
FROM chart_entries ce
JOIN tracks t   ON t.track_id   = ce.track_id
JOIN artists ar ON ar.artist_id = t.artist_id
WHERE ce.region <> 'Global'
GROUP BY ar.artist_id, ar.name
HAVING COUNT(DISTINCT ce.region) >= :min_regions
ORDER BY regions DESC, total_streams DESC
LIMIT :limit;
