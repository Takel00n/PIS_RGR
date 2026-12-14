-- Перевірка існування артиста (для коду 404 в API)
SELECT artist_id, name, nb_fans FROM artists WHERE artist_id = :artist_id;
