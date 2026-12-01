SELECT year,month,event_type,COUNT(*) AS events, COUNT(DISTINCT user_id) AS users
FROM events GROUP BY year,month,event_type
