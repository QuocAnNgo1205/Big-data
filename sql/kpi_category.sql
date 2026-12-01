SELECT COALESCE(CAST(category_id AS STRING),'(unknown)') AS category_id,COUNT(*) AS events,
SUM(CASE WHEN event_type='purchase' THEN 1 ELSE 0 END) AS purchases,
SUM(CASE WHEN event_type='purchase' THEN price ELSE 0 END) AS purchase_value
FROM events GROUP BY COALESCE(CAST(category_id AS STRING),'(unknown)')
