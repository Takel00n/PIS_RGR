-- DQ4. Повнота метаданих: скільки записів без зіставлення з Deezer
SELECT 'Треки без альбому (не знайдені в Deezer)' AS check_name,
       COUNT(*) FILTER (WHERE album_id IS NULL) AS problems, COUNT(*) AS total
FROM tracks
UNION ALL
SELECT 'Альбоми без жанру', COUNT(*) FILTER (WHERE genre_id IS NULL), COUNT(*) FROM albums
UNION ALL
SELECT 'Альбоми без лейблу', COUNT(*) FILTER (WHERE label_id IS NULL), COUNT(*) FROM albums
UNION ALL
SELECT 'Артисти без кількості фанів', COUNT(*) FILTER (WHERE nb_fans IS NULL), COUNT(*) FROM artists
UNION ALL
SELECT 'Записи чарту без прослуховувань', COUNT(*) FILTER (WHERE streams IS NULL), COUNT(*) FROM chart_entries;
