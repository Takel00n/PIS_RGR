-- DQ3. Бізнес-правила промо-кампаній: дати, бюджет, прив'язка до релізу
SELECT pc.campaign_id, al.title AS album, pc.channel, pc.start_date, pc.end_date, pc.budget_usd,
       CASE WHEN pc.end_date < pc.start_date                       THEN 'кінець раніше початку'
            WHEN pc.budget_usd <= 0                                 THEN 'бюджет ≤ 0'
            WHEN pc.start_date < al.release_date - INTERVAL '60 day' THEN 'старт > 60 днів до релізу'
       END AS violation
FROM promo_campaigns pc
JOIN albums al ON al.album_id = pc.album_id
WHERE pc.end_date < pc.start_date
   OR pc.budget_usd <= 0
   OR pc.start_date < al.release_date - INTERVAL '60 day';
