-- NightOwl Intelligence: Intention-to-Treat (ITT) Free-Delivery Experiment Queries (Q12)
-- Denominator MUST be ALL eligible assigned users (including 0-order users)

CREATE OR REPLACE TABLE experiment_user_level AS
WITH post_night_by_user AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders,
        SUM(gmv) AS night_gmv,
        SUM(net_gmv) AS night_net_gmv,
        SUM(delivery_fee) AS night_delivery_fee,
        SUM(discount) AS night_discount,
        SUM(net_revenue_method_a - rider_cost_inr - packaging_cost_inr) AS night_variable_cm_a
    FROM orders_delivered_enriched
    WHERE is_post_launch AND is_night
    GROUP BY customer_id
),
post_day_by_user AS (
    SELECT
        customer_id,
        COUNT(*) AS post_day_orders
    FROM orders_delivered_enriched
    WHERE is_post_launch AND NOT is_night
    GROUP BY customer_id
),
pre_by_user AS (
    SELECT
        customer_id,
        COUNT(*) AS pre_launch_orders
    FROM orders_delivered_enriched
    WHERE NOT is_post_launch
    GROUP BY customer_id
)
SELECT
    e.customer_id,
    e.experiment_group,
    e.assigned_at,
    c.city,
    c.signup_date,
    COALESCE(pre.pre_launch_orders, 0) AS pre_launch_orders,
    COALESCE(pn.night_orders, 0) AS night_orders,
    (COALESCE(pn.night_orders, 0) > 0) AS converted_night,
    COALESCE(pn.night_gmv, 0.0) AS night_gmv,
    COALESCE(pn.night_net_gmv, 0.0) AS night_net_gmv,
    COALESCE(pn.night_delivery_fee, 0.0) AS night_delivery_fee,
    COALESCE(pn.night_discount, 0.0) AS night_discount,
    COALESCE(pn.night_variable_cm_a, 0.0) AS night_variable_cm_a,
    COALESCE(pd.post_day_orders, 0) AS post_day_orders
FROM raw_experiment_assignment e
JOIN raw_customers c
    ON e.customer_id = c.customer_id
LEFT JOIN pre_by_user pre
    ON e.customer_id = pre.customer_id
LEFT JOIN post_night_by_user pn
    ON e.customer_id = pn.customer_id
LEFT JOIN post_day_by_user pd
    ON e.customer_id = pd.customer_id;

-- Q12: ITT Primary Experiment Summary
-- name: q12_experiment_itt_summary
SELECT
    experiment_group,
    COUNT(*) AS assigned_users,
    SUM(night_orders) AS total_night_orders,
    ROUND(AVG(night_orders), 6) AS night_orders_per_user,
    ROUND(STDDEV_SAMP(night_orders), 6) AS sd_night_orders,
    COUNT(*) FILTER (WHERE converted_night) AS night_buyers,
    ROUND(AVG(CASE WHEN converted_night THEN 1.0 ELSE 0.0 END) * 100.0, 4) AS conversion_rate_pct,
    ROUND(AVG(pre_launch_orders), 4) AS pre_launch_orders_per_user,
    ROUND(AVG(post_day_orders), 4) AS post_day_orders_per_user,
    ROUND(SUM(night_variable_cm_a), 2) AS total_variable_cm_a,
    ROUND(AVG(night_variable_cm_a), 2) AS variable_cm_a_per_user
FROM experiment_user_level
GROUP BY experiment_group
ORDER BY experiment_group;
