SELECT event_dow,event_hour,COUNT(*) AS events FROM events GROUP BY event_dow,event_hour
