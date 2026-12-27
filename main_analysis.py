
# ============================================================
# ZIPPTO NIGHT OWL - COMPLETE BUSINESS ANALYSIS
# Python + Pandas + DuckDB SQL
# 12 Business Questions
# ============================================================

import pandas as pd
import duckdb
import json
import os

# ------------------------------------------------------------
# STEP 1: CONFIGURATION
# ------------------------------------------------------------

LAUNCH_DATE = "2026-09-28"
NIGHT_START_HOUR = 0
NIGHT_END_HOUR = 4

OUTPUT_FOLDER = "analysis_results"
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# ------------------------------------------------------------
# STEP 2: LOAD DATASETS
# ------------------------------------------------------------

print("\nLOADING DATASETS...")

orders = pd.read_csv("cleaned_orders.csv")
refunds = pd.read_csv("refund_transactions.csv")
stores = pd.read_csv("stores.csv")
rider_costs = pd.read_csv("cost_rider_by_hour.csv")
experiment = pd.read_csv("experiment_assignment.csv")
raw_orders = pd.read_csv("orders.csv")

with open("cost_sheet.json", "r") as file:
    costs = json.load(file)

print("ALL DATASETS LOADED SUCCESSFULLY")

# ------------------------------------------------------------
# STEP 3: PREPARE TIMESTAMPS
# ------------------------------------------------------------

def convert_to_ist_naive(data):
    data = data.copy()

    parsed = pd.to_datetime(
        data["created_ist"],
        errors="coerce",
        utc=True
    )

    data["created_ist_local"] = (
        parsed.dt.tz_convert("Asia/Kolkata")
        .dt.tz_localize(None)
    )

    return data


orders = convert_to_ist_naive(orders)
refunds = convert_to_ist_naive(refunds)

# ------------------------------------------------------------
# STEP 4: PREPARE DELIVERED ORDERS AND REFUNDS
# ------------------------------------------------------------

delivered = orders[
    orders["status"] == "DELIVERED"
].copy()

delivered["order_hour"] = (
    delivered["created_ist_local"].dt.hour
)

delivered["order_date"] = (
    delivered["created_ist_local"].dt.date
)

delivered["is_night"] = (
    (delivered["order_hour"] >= NIGHT_START_HOUR) &
    (delivered["order_hour"] < NIGHT_END_HOUR)
)

delivered["gmv"] = pd.to_numeric(
    delivered["gmv"], errors="coerce"
).fillna(0)

delivered["discount"] = pd.to_numeric(
    delivered["discount"], errors="coerce"
).fillna(0)

delivered["delivery_fee"] = pd.to_numeric(
    delivered["delivery_fee"], errors="coerce"
).fillna(0)

delivered["promised_minutes"] = pd.to_numeric(
    delivered["promised_minutes"], errors="coerce"
)

delivered["delivered_minutes"] = pd.to_numeric(
    delivered["delivered_minutes"], errors="coerce"
)

# Refund IDs have an -R suffix.
refunds["original_order_id"] = (
    refunds["order_id"]
    .astype(str)
    .str.replace(r"-R$", "", regex=True)
)

refunds["gmv"] = pd.to_numeric(
    refunds["gmv"], errors="coerce"
).fillna(0)

# ------------------------------------------------------------
# STEP 5: FILTER SINCE LAUNCH
# ------------------------------------------------------------

launch_timestamp = pd.Timestamp(LAUNCH_DATE)

since_launch = delivered[
    delivered["created_ist_local"] >= launch_timestamp
].copy()

refunds = refunds.merge(
    delivered[
        ["order_id", "customer_id", "city", "created_ist_local"]
    ],
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original")
)

matched_refunds = refunds[
    refunds["created_ist_local_original"] >= launch_timestamp
].copy()

print("\nDATA PREPARATION COMPLETE")
print("Delivered orders:", len(delivered))
print("Delivered orders since launch:", len(since_launch))
print("Matched refunds since launch:", len(matched_refunds))

# ------------------------------------------------------------
# STEP 6: PREPARE RIDER COSTS
# ------------------------------------------------------------

hour_column = next(
    (c for c in rider_costs.columns if "hour" in c.lower()),
    None
)

cost_column = next(
    (c for c in rider_costs.columns if "cost" in c.lower()),
    None
)

if hour_column is None or cost_column is None:
    raise ValueError(
        "Could not identify hour and cost columns in "
        "cost_rider_by_hour.csv. Check its column names."
    )

rider_costs_sql = rider_costs[
    [hour_column, cost_column]
].copy()

rider_costs_sql.columns = ["order_hour", "rider_cost"]

rider_costs_sql["order_hour"] = pd.to_numeric(
    rider_costs_sql["order_hour"], errors="coerce"
)

rider_costs_sql["rider_cost"] = pd.to_numeric(
    rider_costs_sql["rider_cost"], errors="coerce"
)

# ------------------------------------------------------------
# STEP 7: PREPARE STORE-NIGHT COSTS
# Includes zero-order store-nights.
# ------------------------------------------------------------

night_stores = stores[
    stores["night_enabled"].astype(str).str.lower().isin(
        ["true", "1", "yes"]
    )
].copy()

last_date = orders.loc[
    orders["created_ist_local"] >= launch_timestamp,
    "created_ist_local"
].max().date()

calendar_dates = pd.date_range(
    start=LAUNCH_DATE,
    end=last_date,
    freq="D"
).date

store_nights = pd.MultiIndex.from_product(
    [
        night_stores["store_id"].tolist(),
        calendar_dates
    ],
    names=["store_id", "night_date"]
).to_frame(index=False)

store_nights = store_nights.merge(
    night_stores[["store_id", "city"]],
    on="store_id",
    how="left"
)

store_nights["fixed_cost"] = costs[
    "night_store_cost_per_store_per_night_inr"
]

# Count night orders at each enabled store on each date.
night_order_counts = (
    since_launch[since_launch["is_night"]]
    .groupby(["store_id", "order_date"])
    .size()
    .reset_index(name="order_count")
)

store_nights = store_nights.merge(
    night_order_counts,
    left_on=["store_id", "night_date"],
    right_on=["store_id", "order_date"],
    how="left"
)

store_nights["order_count"] = (
    store_nights["order_count"].fillna(0).astype(int)
)

# ------------------------------------------------------------
# STEP 8: CALCULATE ORDER CONTRIBUTION
# ------------------------------------------------------------

delivered_since_launch = since_launch.merge(
    rider_costs_sql,
    on="order_hour",
    how="left"
)

if delivered_since_launch["rider_cost"].isna().any():
    missing_hours = delivered_since_launch.loc[
        delivered_since_launch["rider_cost"].isna(),
        "order_hour"
    ].unique()

    raise ValueError(
        f"Missing rider costs for hours: {missing_hours}"
    )

delivered_since_launch["net_revenue"] = (
    costs["gross_margin_on_goods"]
    * (
        delivered_since_launch["gmv"]
        - delivered_since_launch["discount"]
    )
    + delivered_since_launch["delivery_fee"]
)

delivered_since_launch["variable_contribution"] = (
    delivered_since_launch["net_revenue"]
    - delivered_since_launch["rider_cost"]
    - costs["packaging_cost_per_order"]
)

# ------------------------------------------------------------
# STEP 9: PREPARE DUCKDB
# ------------------------------------------------------------

con = duckdb.connect()

con.register("orders", orders)
con.register("delivered", delivered)
con.register("since_launch", since_launch)
con.register("delivered_since_launch", delivered_since_launch)
con.register("refunds", refunds)
con.register("matched_refunds", matched_refunds)
con.register("stores", stores)
con.register("rider_costs", rider_costs_sql)
con.register("store_nights", store_nights)
con.register("experiment", experiment)
con.register("raw_orders", raw_orders)

# ------------------------------------------------------------
# STEP 10: STORE ALL BUSINESS QUESTIONS AND SQL
# ------------------------------------------------------------

queries = {}

# Q1: Total delivered orders across all 16 weeks.

queries["Q1"] = """
SELECT COUNT(*) AS total_delivered_orders
FROM delivered;
"""

# Q2: Net GMV by city since launch.
# Net GMV = delivered GMV + negative refund GMV.

queries["Q2"] = """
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
"""

# Q3: Percentage of delivered orders that are night orders.

queries["Q3"] = """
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
"""

# Q4: Average order value for night and day.

queries["Q4"] = """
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
"""

# Q5: On-time delivery percentage.

queries["Q5"] = """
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
"""

# Q6: Contribution margin per order, night and day.
# Fixed store costs include every enabled store-night,
# even when that store had zero orders.

queries["Q6"] = """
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
"""

# Q7: City with the most negative night contribution margin.

queries["Q7"] = """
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
"""

# Q8: Night repeat customer rate.
# Repeat = at least two night orders.

queries["Q8"] = """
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
"""

# Q9: Refund GMV as a percentage of delivered GMV.
# Refunds are assigned to the original order's night/day period.

queries["Q9"] = """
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
"""

# Q10: Number of duplicate order rows removed.
# Count extra rows after excluding test orders.

queries["Q10"] = """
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
"""

# Q11: Number of raw rows with UTC timestamps.

queries["Q11"] = """
SELECT
    COUNT(*) AS raw_utc_timestamp_rows
FROM raw_orders
WHERE REGEXP_MATCHES(
    CAST(created_at AS VARCHAR),
    'Z$'
);
"""

# Q12: Night orders per assigned user and free-delivery lift.

queries["Q12"] = """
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
"""

# ------------------------------------------------------------
# STEP 11: RUN ALL 12 QUESTIONS
# ------------------------------------------------------------

print("\n")
print("=" * 65)
print("ZIPPTO NIGHT OWL - 12 BUSINESS QUESTION RESULTS")
print("=" * 65)

all_results = []
sql_file_path = os.path.join(
    OUTPUT_FOLDER,
    "business_questions.sql"
)

with open(sql_file_path, "w", encoding="utf-8") as sql_file:

    for question, query in queries.items():

        print("\n" + "=" * 65)
        print(question)
        print("=" * 65)

        print("\nSQL QUERY:")
        print(query)

        result = con.execute(query).df()

        print("\nRESULT:")
        print(result.to_string(index=False))

        sql_file.write(
            f"\n-- {question}\n{query}\n"
        )

        # Save each question's result separately.
        result.to_csv(
            os.path.join(
                OUTPUT_FOLDER,
                f"{question}_result.csv"
            ),
            index=False
        )

        all_results.append({
            "question": question,
            "result": result.to_dict(orient="records")
        })

# ------------------------------------------------------------
# STEP 12: EXPORT COMBINED RESULTS
# ------------------------------------------------------------

with open(
    os.path.join(OUTPUT_FOLDER, "all_results.json"),
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        all_results,
        file,
        indent=4,
        default=str
    )

print("\n" + "=" * 65)
print("ANALYSIS COMPLETED")
print("=" * 65)

print("\nFiles created inside analysis_results:")
print("- Q1_result.csv through Q12_result.csv")
print("- business_questions.sql")
print("- all_results.json")

print("\nAll 12 business questions have been executed.")
print("Please validate the results before using them in the report.")

con.close()
