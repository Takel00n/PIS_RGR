-- Q8. Як формат релізу впливає на результат: тип релізу, explicit, тривалість
-- Роль: маркетолог. CASE-групування, JOIN 3 таблиць, підзапит у FROM.
SELECT fmt.record_type,
       fmt.explicit_label,
       fmt.duration_group,
       COUNT(*)                          AS tracks,
       ROUND(AVG(fmt.best_position), 1)  AS avg_best_position,
       ROUND(AVG(fmt.days))              AS avg_days_in_chart,
       ROUND(AVG(fmt.avg_streams))       AS avg_daily_streams
FROM (
    SELECT t.track_id,
           al.record_type,
           CASE WHEN t.explicit THEN 'explicit' ELSE 'clean' END AS explicit_label,
           CASE WHEN t.duration_sec < 150 THEN '< 2:30'
                WHEN t.duration_sec < 210 THEN '2:30–3:30'
                ELSE '> 3:30' END                                AS duration_group,
           MIN(ce.position) AS best_position,
           COUNT(*)         AS days,
           AVG(ce.streams)  AS avg_streams
    FROM chart_entries ce
    JOIN tracks t  ON t.track_id  = ce.track_id
    JOIN albums al ON al.album_id = t.album_id
    WHERE ce.region = :region AND t.duration_sec IS NOT NULL
    GROUP BY t.track_id, al.record_type, t.explicit, t.duration_sec
) fmt
GROUP BY fmt.record_type, fmt.explicit_label, fmt.duration_group
HAVING COUNT(*) >= :min_tracks
ORDER BY avg_best_position;
