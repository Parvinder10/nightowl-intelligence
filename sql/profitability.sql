-- NightOwl Intelligence: Contribution Margin & Store-Night Cost Allocation (Q6 & Q7)
-- Explicitly includes every night-enabled store x every post-launch night (even zero-order store-nights)

CREATE OR REPLACE TABLE post_launch_store_nights AS
WITH date_bounds AS (
    SELECT
        DATE '2026-09-28' AS launch_date,
        MAX(order_date_ist) AS max_date
    FROM orders_delivered_enriched
    WHERE is_post_launch
),
night_dates AS (
    SELECT CAST(UNNEST(generate_series(launch_date, max_date, INTERVAL 1 DAY)) AS DATE) AS night_date
    FROM date_bounds
),
night_stores AS (
    SELECT store_id, city
    FROM raw_stores
    WHERE CAST(night_enabled AS BOOLEAN) = TRUE
),
store_night_orders AS (
    SELECT
        store_id,
        order_date_ist AS night_date,
        COUNT(*) AS order_count,
        SUM(gmv) AS gmv,
        SUM(refunded_gmv) AS refunded_gmv,
        SUM(net_gmv) AS net_gmv,
        SUM(discount) AS discount,
        SUM(delivery_fee) AS delivery_fee,
        SUM(net_revenue_method_a) AS net_revenue_a,
        SUM(net_revenue_method_b) AS net_revenue_b,
        SUM(rider_cost_inr) AS rider_cost_inr,
        SUM(packaging_cost_inr) AS packaging_cost_inr
    FROM orders_delivered_enriched
    WHERE is_post_launch AND is_night
    GROUP BY store_id, order_date_ist
)
SELECT
    ns.store_id,
    ns.city,
    nd.night_date,
    COALESCE(o.order_count, 0) AS order_count,
    COALESCE(o.gmv, 0.0) AS gmv,
    COALESCE(o.refunded_gmv, 0.0) AS refunded_gmv,
    COALESCE(o.net_gmv, 0.0) AS net_gmv,
    COALESCE(o.discount, 0.0) AS discount,
    COALESCE(o.delivery_fee, 0.0) AS delivery_fee,
    COALESCE(o.net_revenue_a, 0.0) AS net_revenue_a,
    COALESCE(o.net_revenue_b, 0.0) AS net_revenue_b,
    COALESCE(o.rider_cost_inr, 0.0) AS rider_cost_inr,
    COALESCE(o.packaging_cost_inr, 0.0) AS packaging_cost_inr,
    CAST(cs.night_store_cost_per_store_per_night_inr AS DOUBLE) AS night_store_cost_inr
FROM night_stores ns
CROSS JOIN night_dates nd
CROSS JOIN raw_cost_sheet cs
LEFT JOIN store_night_orders o
    ON ns.store_id = o.store_id AND nd.night_date = o.night_date;

-- Q6: Night vs Day Contribution Margin & Per-Order Decomposition
-- name: q6_contribution_margin_night_vs_day
WITH night_agg AS (
    SELECT
        'Night' AS daypart,
        SUM(order_count) AS delivered_orders,
        SUM(gmv) AS gmv,
        SUM(refunded_gmv) AS refunded_gmv,
        SUM(net_gmv) AS net_gmv,
        SUM(discount) AS discount,
        SUM(delivery_fee) AS delivery_fee,
        SUM(net_revenue_a) AS net_revenue_a,
        SUM(net_revenue_b) AS net_revenue_b,
        SUM(rider_cost_inr) AS rider_cost_inr,
        SUM(packaging_cost_inr) AS packaging_cost_inr,
        SUM(night_store_cost_inr) AS night_store_cost_inr,
        COUNT(*) AS total_store_nights,
        COUNT(*) FILTER (WHERE order_count = 0) AS zero_order_store_nights
    FROM post_launch_store_nights
),
day_agg AS (
    SELECT
        'Day' AS daypart,
        COUNT(*) AS delivered_orders,
        SUM(gmv) AS gmv,
        SUM(refunded_gmv) AS refunded_gmv,
        SUM(net_gmv) AS net_gmv,
        SUM(discount) AS discount,
        SUM(delivery_fee) AS delivery_fee,
        SUM(net_revenue_method_a) AS net_revenue_a,
        SUM(net_revenue_method_b) AS net_revenue_b,
        SUM(rider_cost_inr) AS rider_cost_inr,
        SUM(packaging_cost_inr) AS packaging_cost_inr,
        0.0 AS night_store_cost_inr,
        0 AS total_store_nights,
        0 AS zero_order_store_nights
    FROM orders_delivered_enriched
    WHERE is_post_launch AND NOT is_night
),
combined AS (
    SELECT * FROM night_agg
    UNION ALL
    SELECT * FROM day_agg
)
SELECT
    daypart,
    delivered_orders,
    ROUND(gmv, 2) AS gmv,
    ROUND(refunded_gmv, 2) AS refunded_gmv,
    ROUND(net_gmv, 2) AS net_gmv,
    ROUND(discount, 2) AS discount,
    ROUND(delivery_fee, 2) AS delivery_fee,
    ROUND(net_revenue_a, 2) AS net_revenue_a,
    ROUND(net_revenue_b, 2) AS net_revenue_b,
    ROUND(rider_cost_inr, 2) AS rider_cost_inr,
    ROUND(packaging_cost_inr, 2) AS packaging_cost_inr,
    ROUND(night_store_cost_inr, 2) AS night_store_cost_inr,
    ROUND(net_revenue_a - rider_cost_inr - packaging_cost_inr - night_store_cost_inr, 2) AS contribution_margin_a,
    ROUND((net_revenue_a - rider_cost_inr - packaging_cost_inr - night_store_cost_inr) / delivered_orders, 2) AS cm_per_order_a,
    ROUND(net_revenue_b - rider_cost_inr - packaging_cost_inr - night_store_cost_inr, 2) AS contribution_margin_b,
    ROUND((net_revenue_b - rider_cost_inr - packaging_cost_inr - night_store_cost_inr) / delivered_orders, 2) AS cm_per_order_b,
    total_store_nights,
    zero_order_store_nights
FROM combined
ORDER BY daypart DESC;

-- Q7: Night Contribution Margin per Order by City (ranked most negative first)
-- name: q7_city_night_contribution_margin
SELECT
    city,
    SUM(order_count) AS night_orders,
    COUNT(*) AS store_nights,
    COUNT(*) FILTER (WHERE order_count = 0) AS zero_order_store_nights,
    ROUND(SUM(gmv) / SUM(order_count), 2) AS night_aov,
    ROUND(SUM(net_revenue_a), 2) AS net_revenue_a,
    ROUND(SUM(rider_cost_inr), 2) AS rider_cost_inr,
    ROUND(SUM(packaging_cost_inr), 2) AS packaging_cost_inr,
    ROUND(SUM(night_store_cost_inr), 2) AS night_store_cost_inr,
    ROUND(SUM(net_revenue_a) - SUM(rider_cost_inr) - SUM(packaging_cost_inr) - SUM(night_store_cost_inr), 2) AS total_cm_a,
    ROUND((SUM(net_revenue_a) - SUM(rider_cost_inr) - SUM(packaging_cost_inr) - SUM(night_store_cost_inr)) / SUM(order_count), 2) AS cm_per_order_a,
    ROUND((SUM(net_revenue_b) - SUM(rider_cost_inr) - SUM(packaging_cost_inr) - SUM(night_store_cost_inr)) / SUM(order_count), 2) AS cm_per_order_b
FROM post_launch_store_nights
GROUP BY city
ORDER BY cm_per_order_a ASC;
