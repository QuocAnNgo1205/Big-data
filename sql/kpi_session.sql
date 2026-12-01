-- Session-month, same user and product, ordered funnel. Equal timestamps allowed.
WITH first_view AS (
 SELECT year,month,user_id,user_session,product_id,MIN(event_time) AS view_time
 FROM events WHERE user_session IS NOT NULL AND event_type='view'
 GROUP BY year,month,user_id,user_session,product_id
), first_cart AS (
 SELECT v.year,v.month,v.user_id,v.user_session,v.product_id,MIN(e.event_time) AS cart_time
 FROM first_view v JOIN events e ON v.year=e.year AND v.month=e.month AND v.user_id=e.user_id AND v.user_session=e.user_session AND v.product_id=e.product_id
 WHERE e.event_type='cart' AND e.event_time>=v.view_time
 GROUP BY v.year,v.month,v.user_id,v.user_session,v.product_id
), first_buy AS (
 SELECT c.year,c.month,c.user_id,c.user_session,c.product_id
 FROM first_cart c JOIN events e ON c.year=e.year AND c.month=e.month AND c.user_id=e.user_id AND c.user_session=e.user_session AND c.product_id=e.product_id
 WHERE e.event_type='purchase' AND e.event_time>=c.cart_time
 GROUP BY c.year,c.month,c.user_id,c.user_session,c.product_id
), session_flags AS (
 SELECT year,month,user_id,user_session,MAX(v) AS viewed,MAX(c) AS carted,MAX(p) AS bought FROM (
 SELECT year,month,user_id,user_session,0 AS v,0 AS c,0 AS p FROM events WHERE user_session IS NOT NULL GROUP BY year,month,user_id,user_session
 UNION ALL SELECT year,month,user_id,user_session,1,0,0 FROM first_view
 UNION ALL SELECT year,month,user_id,user_session,1,1,0 FROM first_cart
 UNION ALL SELECT year,month,user_id,user_session,1,1,1 FROM first_buy
 ) flags GROUP BY year,month,user_id,user_session
)
SELECT year,month,COUNT(*) AS sessions,SUM(viewed) AS view_sessions,SUM(carted) AS cart_sessions,SUM(bought) AS purchase_sessions,
CASE WHEN SUM(viewed)>0 THEN SUM(bought)*1.0/SUM(viewed) END AS view_to_purchase
FROM session_flags GROUP BY year,month
