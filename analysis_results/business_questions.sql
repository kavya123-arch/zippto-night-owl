
-- Q1

SELECT COUNT(*) AS total_delivered_orders
FROM delivered;


-- Q2

WITH city_gmv AS (
    SELECT
        city,
        SUM(gmv) AS delivered_gmv
    FROM since_launch
    GROUP BY city
),
city_refunds AS (
    SELECT
        city_original AS city,
        SUM(gmv) AS refund_gmv
    FROM matched_refunds
    GROUP BY city_original
)
SELECT
    g.city,
    ROUND(g.delivered_gmv + COALESCE(r.refund_gmv, 0), 2)
        AS net_gmv,
    RANK() OVER (
        ORDER BY g.delivered_gmv + COALESCE(r.refund_gmv, 0) DESC
    ) AS city_rank
FROM city_gmv g
LEFT JOIN city_refunds r
    ON g.city = r.city
ORDER BY city_rank;


-- Q3

SELECT
    COUNT(*) FILTER (
        WHERE EXTRACT(HOUR FROM created_ist_local) BETWEEN 0 AND 3
    ) AS night_orders,
    COUNT(*) AS total_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE EXTRACT(HOUR FROM created_ist_local) BETWEEN 0 AND 3
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS night_order_share_percent
FROM since_launch;


-- Q4

SELECT
    CASE
        WHEN EXTRACT(HOUR FROM created_ist_local) BETWEEN 0 AND 3
        THEN 'Night'
        ELSE 'Day'
    END AS period,
    COUNT(*) AS order_count,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM since_launch
GROUP BY period
ORDER BY period;


-- Q5

SELECT
    CASE
        WHEN EXTRACT(HOUR FROM created_ist_local) BETWEEN 0 AND 3
        THEN 'Night'
        ELSE 'Day'
    END AS period,
    COUNT(*) AS total_orders,
    SUM(
        CASE
            WHEN delivered_minutes <= promised_minutes THEN 1
            ELSE 0
        END
    ) AS on_time_orders,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN delivered_minutes <= promised_minutes THEN 1
                ELSE 0
            END
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS on_time_percent
FROM since_launch
GROUP BY period
ORDER BY period;


-- Q6

WITH period_totals AS (
    SELECT
        CASE WHEN is_night THEN 'Night' ELSE 'Day' END AS period,
        COUNT(*) AS order_count,
        SUM(variable_contribution) AS variable_contribution
    FROM delivered_since_launch
    GROUP BY period
),
fixed_cost AS (
    SELECT SUM(fixed_cost) AS total_fixed_cost
    FROM store_nights
)
SELECT
    p.period,
    p.order_count,
    ROUND(p.variable_contribution, 2) AS variable_contribution,
    ROUND(
        CASE
            WHEN p.period = 'Night'
            THEN f.total_fixed_cost
            ELSE 0
        END,
        2
    ) AS allocated_store_cost,
    ROUND(
        (
            p.variable_contribution
            - CASE
                WHEN p.period = 'Night'
                THEN f.total_fixed_cost
                ELSE 0
              END
        ) / NULLIF(p.order_count, 0),
        2
    ) AS contribution_margin_per_order
FROM period_totals p
CROSS JOIN fixed_cost f
ORDER BY p.period;


-- Q7

WITH city_night AS (
    SELECT
        city,
        COUNT(*) AS night_orders,
        SUM(variable_contribution) AS variable_contribution
    FROM delivered_since_launch
    WHERE is_night = TRUE
    GROUP BY city
),
city_fixed_cost AS (
    SELECT
        city,
        SUM(fixed_cost) AS total_fixed_cost
    FROM store_nights
    GROUP BY city
)
SELECT
    n.city,
    n.night_orders,
    ROUND(
        (
            n.variable_contribution
            - COALESCE(f.total_fixed_cost, 0)
        ) / NULLIF(n.night_orders, 0),
        2
    ) AS contribution_margin_per_night_order
FROM city_night n
LEFT JOIN city_fixed_cost f
    ON n.city = f.city
ORDER BY contribution_margin_per_night_order ASC;


-- Q8

WITH customer_nights AS (
    SELECT
        customer_id,
        COUNT(*) AS night_order_count
    FROM since_launch
    WHERE is_night = TRUE
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS customers_with_night_orders,
    COUNT(*) FILTER (
        WHERE night_order_count >= 2
    ) AS repeat_night_customers,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE night_order_count >= 2
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS night_repeat_rate_percent
FROM customer_nights;


-- Q9

WITH order_gmv AS (
    SELECT
        CASE WHEN is_night THEN 'Night' ELSE 'Day' END AS period,
        SUM(gmv) AS delivered_gmv
    FROM since_launch
    GROUP BY period
),
refund_gmv AS (
    SELECT
        CASE
            WHEN EXTRACT(HOUR FROM created_ist_local_original)
                 BETWEEN 0 AND 3
            THEN 'Night'
            ELSE 'Day'
        END AS period,
        ABS(SUM(gmv)) AS refunded_gmv
    FROM matched_refunds
    GROUP BY period
)
SELECT
    o.period,
    ROUND(o.delivered_gmv, 2) AS delivered_gmv,
    ROUND(COALESCE(r.refunded_gmv, 0), 2) AS refunded_gmv,
    ROUND(
        100.0 * COALESCE(r.refunded_gmv, 0)
        / NULLIF(o.delivered_gmv, 0),
        2
    ) AS refund_rate_percent
FROM order_gmv o
LEFT JOIN refund_gmv r
    ON o.period = r.period
ORDER BY o.period;


-- Q10

WITH non_test AS (
    SELECT *
    FROM raw_orders
    WHERE CAST(is_test AS BOOLEAN) = FALSE
),
ranked AS (
    SELECT
        order_id,
        ROW_NUMBER() OVER (
            PARTITION BY order_id
            ORDER BY created_at
        ) AS row_number
    FROM non_test
)
SELECT
    COUNT(*) AS duplicate_order_rows_removed
FROM ranked
WHERE row_number > 1;


-- Q11

SELECT
    COUNT(*) AS raw_utc_timestamp_rows
FROM raw_orders
WHERE REGEXP_MATCHES(
    CAST(created_at AS VARCHAR),
    'Z$'
);


-- Q12

WITH user_night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_order_count
    FROM since_launch
    WHERE is_night = TRUE
    GROUP BY customer_id
),
group_results AS (
    SELECT
        e.experiment_group,
        COUNT(DISTINCT e.customer_id) AS assigned_users,
        SUM(COALESCE(n.night_order_count, 0)) AS night_orders
    FROM experiment e
    LEFT JOIN user_night_orders n
        ON e.customer_id = n.customer_id
    GROUP BY e.experiment_group
),
rates AS (
    SELECT
        experiment_group,
        assigned_users,
        night_orders,
        night_orders * 1.0 / NULLIF(assigned_users, 0)
            AS night_orders_per_user
    FROM group_results
)
SELECT
    experiment_group,
    assigned_users,
    night_orders,
    ROUND(night_orders_per_user, 4) AS night_orders_per_user,
    ROUND(
        100.0 * (
            MAX(CASE WHEN experiment_group = 'free_delivery'
                THEN night_orders_per_user END) OVER ()
            -
            MAX(CASE WHEN experiment_group = 'control'
                THEN night_orders_per_user END) OVER ()
        )
        /
        NULLIF(
            MAX(CASE WHEN experiment_group = 'control'
                THEN night_orders_per_user END) OVER (),
            0
        ),
        2
    ) AS free_delivery_lift_percent
FROM rates
ORDER BY experiment_group;

