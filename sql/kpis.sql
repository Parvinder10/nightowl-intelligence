-- NightOwl Intelligence: Core Challenge KPI Queries (Q1-Q5, Q8-Q11)
-- Executed against tables created by sql/cleaning.sql

-- Q1: Total delivered orders after cleaning (all 16 weeks)
-- name: q1_total_delivered_orders
SELECT COUNT(*) AS total_delivered_orders
FROM orders_delivered_enriched;

-- Q2: Net GMV by city since launch, ranked highest to lowest
-- name: q2_net_gmv_by_city
SELECT
    city,
    COUNT(*) AS delivered_orders,
    ROUND(SUM(gmv), 2) AS gross_gmv,
    ROUND(SUM(refunded_gmv), 2) AS refunded_gmv,
    ROUND(SUM(net_gmv), 2) AS net_gmv,
    RANK() OVER (ORDER BY SUM(net_gmv) DESC) AS city_rank
FROM orders_delivered_enriched
WHERE is_post_launch
GROUP BY city
ORDER BY net_gmv DESC;

-- Q3: Night order share since launch (%)
-- name: q3_night_order_share
SELECT
    COUNT(*) FILTER (WHERE is_night) AS night_delivered_orders,
    COUNT(*) AS total_delivered_orders,
    ROUND(COUNT(*) FILTER (WHERE is_night) * 100.0 / COUNT(*), 4) AS night_order_share_pct
FROM orders_delivered_enriched
WHERE is_post_launch;

-- Q4: Night vs Day Average Order Value (GMV / Delivered Orders) since launch
-- name: q4_aov_night_vs_day
SELECT
    daypart,
    COUNT(*) AS delivered_orders,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(AVG(gmv), 2) AS aov_gmv
FROM orders_delivered_enriched
WHERE is_post_launch
GROUP BY daypart
ORDER BY daypart DESC;

-- Q5: Night vs Day On-Time Delivery % since launch (delivered_minutes <= promised_minutes)
-- name: q5_ontime_night_vs_day
SELECT
    daypart,
    COUNT(*) AS delivered_orders,
    COUNT(*) FILTER (WHERE is_on_time) AS on_time_orders,
    ROUND(COUNT(*) FILTER (WHERE is_on_time) * 100.0 / COUNT(*), 4) AS on_time_pct
FROM orders_delivered_enriched
WHERE is_post_launch
GROUP BY daypart
ORDER BY daypart DESC;

-- Q8: Night Repeat Rate since launch
-- name: q8_night_repeat_rate
WITH customer_night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM orders_delivered_enriched
    WHERE is_post_launch AND is_night
    GROUP BY customer_id
)
SELECT
    COUNT(*) FILTER (WHERE night_orders >= 2) AS repeat_night_customers,
    COUNT(*) AS total_night_customers,
    ROUND(COUNT(*) FILTER (WHERE night_orders >= 2) * 100.0 / COUNT(*), 4) AS night_repeat_rate_pct
FROM customer_night_orders;

-- Q9: Refund rate (Refunded GMV / GMV * 100) for night vs day since launch
-- name: q9_refund_rate_night_vs_day
SELECT
    daypart,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(SUM(refunded_gmv), 2) AS refunded_gmv,
    ROUND(SUM(refunded_gmv) * 100.0 / SUM(gmv), 4) AS refund_rate_pct
FROM orders_delivered_enriched
WHERE is_post_launch
GROUP BY daypart
ORDER BY daypart DESC;

-- Q10 & Q11: Audit counts
-- name: q10_q11_audit_counts
SELECT
    duplicate_rows_removed AS q10_duplicate_rows_removed,
    raw_utc_rows AS q11_raw_utc_rows
FROM cleaning_audit;
