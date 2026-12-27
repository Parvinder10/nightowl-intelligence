-- NightOwl Intelligence: Data Cleaning & Audit Queries (DuckDB SQL)
-- Source tables expected: raw_orders, raw_customers, raw_stores, raw_riders, raw_experiment_assignment, raw_cost_rider_by_hour, raw_cost_sheet

CREATE OR REPLACE TABLE orders_normalized AS
SELECT
    order_id,
    customer_id,
    store_id,
    rider_id,
    CASE LOWER(TRIM(city))
        WHEN 'bengaluru' THEN 'Bengaluru'
        WHEN 'bangalore' THEN 'Bengaluru'
        WHEN 'blr' THEN 'Bengaluru'
        WHEN 'mumbai' THEN 'Mumbai'
        WHEN 'bombay' THEN 'Mumbai'
        WHEN 'gurugram' THEN 'Gurugram'
        WHEN 'gurgaon' THEN 'Gurugram'
        WHEN 'hyderabad' THEN 'Hyderabad'
        WHEN 'hyd' THEN 'Hyderabad'
        ELSE TRIM(city)
    END AS city,
    created_at AS raw_created_at,
    source_system,
    ENDS_WITH(created_at, 'Z') AS is_raw_utc,
    CASE
        WHEN ENDS_WITH(created_at, 'Z')
            THEN strptime(REPLACE(created_at, 'Z', ''), '%Y-%m-%dT%H:%M:%S') + INTERVAL '5 hours 30 minutes'
        ELSE strptime(created_at, '%Y-%m-%d %H:%M:%S')
    END AS created_at_ist,
    UPPER(TRIM(status)) AS status,
    CAST(gmv AS DOUBLE) AS gmv,
    CAST(discount AS DOUBLE) AS discount,
    CAST(delivery_fee AS DOUBLE) AS delivery_fee,
    NULLIF(TRIM(promo_code), '') AS promo_code,
    CAST(promised_minutes AS INTEGER) AS promised_minutes,
    TRY_CAST(NULLIF(TRIM(CAST(delivered_minutes AS VARCHAR)), '') AS DOUBLE) AS delivered_minutes,
    CAST(is_test AS BOOLEAN) AS is_test
FROM raw_orders;

-- Deduplicate on order_id deterministically (verified zero true financial conflicts after normalization)
CREATE OR REPLACE TABLE orders_deduplicated AS
SELECT * EXCLUDE (rn)
FROM (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY order_id
            ORDER BY
                CASE WHEN source_system = 'app' THEN 0 ELSE 1 END,
                created_at_ist ASC,
                city ASC
        ) AS rn
    FROM orders_normalized
) t
WHERE rn = 1;

CREATE OR REPLACE TABLE orders_non_test AS
SELECT *
FROM orders_deduplicated
WHERE is_test = FALSE;

-- Parent-linked refunds: each REFUNDED row (Oxxxxxx-R) maps 1:1 to its parent order_id (Oxxxxxx)
CREATE OR REPLACE TABLE refunds_linked AS
SELECT
    REGEXP_REPLACE(order_id, '-R$', '') AS parent_order_id,
    order_id AS refund_row_id,
    created_at_ist AS refund_created_at_ist,
    ABS(gmv) AS refunded_gmv,
    discount AS refund_discount,
    delivery_fee AS refund_delivery_fee
FROM orders_non_test
WHERE status = 'REFUNDED';

-- Enriched analytical table for delivered orders with cost & dimension joins
CREATE OR REPLACE TABLE orders_delivered_enriched AS
SELECT
    o.order_id,
    o.customer_id,
    o.store_id,
    o.rider_id,
    o.city,
    o.created_at_ist,
    CAST(o.created_at_ist AS DATE) AS order_date_ist,
    CAST(EXTRACT(HOUR FROM o.created_at_ist) AS INTEGER) AS order_hour_ist,
    CAST(EXTRACT(ISODOW FROM o.created_at_ist) AS INTEGER) AS day_of_week_num,
    strftime(o.created_at_ist, '%a') AS day_of_week,
    CAST(FLOOR(DATE_DIFF('day', DATE '2026-08-03', CAST(o.created_at_ist AS DATE)) / 7) + 1 AS INTEGER) AS week_number,
    (EXTRACT(HOUR FROM o.created_at_ist) >= 0 AND EXTRACT(HOUR FROM o.created_at_ist) < 4) AS is_night,
    CASE
        WHEN EXTRACT(HOUR FROM o.created_at_ist) >= 0 AND EXTRACT(HOUR FROM o.created_at_ist) < 4 THEN 'Night'
        ELSE 'Day'
    END AS daypart,
    (o.created_at_ist >= TIMESTAMP '2026-09-28 00:00:00') AS is_post_launch,
    o.gmv,
    o.discount,
    o.delivery_fee,
    o.promo_code,
    o.promised_minutes,
    o.delivered_minutes,
    (o.delivered_minutes <= o.promised_minutes) AS is_on_time,
    COALESCE(r.refunded_gmv, 0.0) AS refunded_gmv,
    (r.parent_order_id IS NOT NULL) AS is_refunded,
    r.refund_created_at_ist,
    (o.gmv - COALESCE(r.refunded_gmv, 0.0)) AS net_gmv,
    CAST(s.night_enabled AS BOOLEAN) AS store_night_enabled,
    c.signup_date AS customer_signup_date,
    e.experiment_group,
    CAST(rc.rider_cost_per_order AS DOUBLE) AS rider_cost_inr,
    CAST(cs.packaging_cost_per_order AS DOUBLE) AS packaging_cost_inr,
    (CAST(cs.gross_margin_on_goods AS DOUBLE) * (o.gmv - COALESCE(r.refunded_gmv, 0.0) - o.discount) + o.delivery_fee) AS net_revenue_method_a,
    (CAST(cs.gross_margin_on_goods AS DOUBLE) * (o.gmv - o.discount) + o.delivery_fee - COALESCE(r.refunded_gmv, 0.0)) AS net_revenue_method_b
FROM orders_non_test o
CROSS JOIN raw_cost_sheet cs
LEFT JOIN refunds_linked r
    ON o.order_id = r.parent_order_id
JOIN raw_stores s
    ON o.store_id = s.store_id
JOIN raw_customers c
    ON o.customer_id = c.customer_id
JOIN raw_experiment_assignment e
    ON o.customer_id = e.customer_id
JOIN raw_cost_rider_by_hour rc
    ON CAST(EXTRACT(HOUR FROM o.created_at_ist) AS INTEGER) = CAST(rc.hour AS INTEGER)
WHERE o.status = 'DELIVERED'
  AND o.gmv > 0
  AND o.delivered_minutes IS NOT NULL;

-- Cleaning audit summary
CREATE OR REPLACE TABLE cleaning_audit AS
SELECT
    (SELECT COUNT(*) FROM raw_orders) AS raw_rows,
    (SELECT COUNT(*) FROM orders_deduplicated) AS unique_order_id_rows,
    (SELECT COUNT(*) FROM raw_orders) - (SELECT COUNT(*) FROM orders_deduplicated) AS duplicate_rows_removed,
    (SELECT COUNT(*) FROM orders_normalized WHERE is_raw_utc) AS raw_utc_rows,
    (SELECT COUNT(*) FROM orders_deduplicated WHERE is_test) AS unique_test_orders_removed,
    (SELECT COUNT(*) FROM orders_non_test WHERE status = 'CANCELLED') AS cancelled_orders_excluded,
    (SELECT COUNT(*) FROM orders_non_test WHERE status = 'REFUNDED') AS refund_adjustment_rows_linked,
    (SELECT COUNT(*) FROM orders_delivered_enriched) AS cleaned_delivered_orders_16w,
    (SELECT COUNT(*) FROM orders_delivered_enriched WHERE is_post_launch) AS cleaned_delivered_orders_post_launch;
