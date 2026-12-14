-- Q7. Ефективність каналів просування: вартість 1000 прослуховувань
-- Ролі: маркетолог, керівник лейблу. CTE, JOIN 4 таблиць, GROUP BY + HAVING.
WITH campaign_streams AS (
    SELECT pc.campaign_id, pc.channel, pc.budget_usd,
           COALESCE(SUM(ce.streams), 0) AS streams
    FROM promo_campaigns pc
    JOIN albums al ON al.album_id = pc.album_id
    JOIN tracks t  ON t.album_id  = al.album_id
    LEFT JOIN chart_entries ce
           ON ce.track_id = t.track_id
          AND ce.region   = pc.target_region
          AND ce.chart_date BETWEEN pc.start_date AND pc.end_date
    GROUP BY pc.campaign_id, pc.channel, pc.budget_usd
)
SELECT channel,
       COUNT(*)                                                    AS campaigns,
       SUM(budget_usd)                                             AS budget_usd,
       SUM(streams)                                                AS streams,
       ROUND(1000 * SUM(budget_usd) / NULLIF(SUM(streams), 0), 3)  AS cost_per_1000,
       COUNT(*) FILTER (WHERE streams = 0)                         AS no_chart_effect
FROM campaign_streams
GROUP BY channel
HAVING COUNT(*) >= :min_campaigns
ORDER BY cost_per_1000 NULLS LAST;
