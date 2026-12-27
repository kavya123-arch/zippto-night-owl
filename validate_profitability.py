
import pandas as pd
import json

# STEP 1: Load datasets
orders = pd.read_csv("delivered_orders.csv")
stores = pd.read_csv("stores.csv")
rider_costs = pd.read_csv("cost_rider_by_hour.csv")

with open("cost_sheet.json", "r") as file:
    costs = json.load(file)

# STEP 2: Convert timestamps to IST
orders["created_ist"] = pd.to_datetime(orders["created_ist"])

if orders["created_ist"].dt.tz is None:
    orders["created_ist"] = orders["created_ist"].dt.tz_localize(
        "Asia/Kolkata"
    )
else:
    orders["created_ist"] = orders["created_ist"].dt.tz_convert(
        "Asia/Kolkata"
    )

# STEP 3: Filter orders since launch
launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

orders = orders[
    orders["created_ist"] >= launch_date
].copy()

# STEP 4: Identify night orders
orders["hour"] = orders["created_ist"].dt.hour
orders["is_night"] = orders["hour"].between(0, 3)

# STEP 5: Correct rider cost column name
rider_costs = rider_costs.rename(
    columns={
        "rider_cost_per_order": "rider_cost"
    }
)

orders = orders.merge(
    rider_costs[["hour", "rider_cost"]],
    on="hour",
    how="left"
)

# Check for missing rider costs
if orders["rider_cost"].isna().any():
    raise ValueError("Some orders have missing rider costs.")

# STEP 6: Calculate variable contribution
gross_margin = costs["gross_margin_on_goods"]
packaging_cost = costs["packaging_cost_per_order"]

orders["net_revenue"] = (
    (orders["gmv"] - orders["discount"]) * gross_margin
    + orders["delivery_fee"]
)

orders["variable_contribution"] = (
    orders["net_revenue"]
    - orders["rider_cost"]
    - packaging_cost
)

# STEP 7: Display variable contribution
print("\n========== VARIABLE CONTRIBUTION ==========")

for period, group in orders.groupby("is_night"):
    name = "NIGHT" if period else "DAY"

    print(f"\n{name}")
    print("Orders:", len(group))
    print("Net revenue:", round(group["net_revenue"].sum(), 2))
    print("Rider cost:", round(group["rider_cost"].sum(), 2))
    print("Packaging cost:", round(len(group) * packaging_cost, 2))
    print(
        "Variable contribution:",
        round(group["variable_contribution"].sum(), 2)
    )


# STEP 8: Calculate ALL calendar nights since launch

all_orders = pd.read_csv("cleaned_orders.csv")

all_orders["created_ist"] = pd.to_datetime(
    all_orders["created_ist"]
)

if all_orders["created_ist"].dt.tz is None:
    all_orders["created_ist"] = all_orders["created_ist"].dt.tz_localize(
        "Asia/Kolkata"
    )
else:
    all_orders["created_ist"] = all_orders["created_ist"].dt.tz_convert(
        "Asia/Kolkata"
    )

end_date = all_orders["created_ist"].max().normalize()

night_days = (
    (end_date.date() - launch_date.date()).days + 1
)

night_enabled = stores[
    stores["night_enabled"].astype(str).str.lower().isin(
        ["true", "1", "yes"]
    )
]

fixed_cost_per_store = costs[
    "night_store_cost_per_store_per_night_inr"
]

total_fixed_cost = (
    len(night_enabled)
    * night_days
    * fixed_cost_per_store
)

print("\n========== FIXED STORE COST ==========")
print("Night-enabled stores:", len(night_enabled))
print("Calendar nights since launch:", night_days)
print("Fixed cost per store/night:", fixed_cost_per_store)
print("Total fixed cost:", round(total_fixed_cost, 2))

# STEP 9: Calculate final contribution per order
night_orders = orders[orders["is_night"]]
day_orders = orders[~orders["is_night"]]

night_margin = (
    night_orders["variable_contribution"].sum()
    - total_fixed_cost
) / len(night_orders)

day_margin = (
    day_orders["variable_contribution"].sum()
) / len(day_orders)

print("\n========== FINAL CONTRIBUTION MARGIN ==========")
print("Day contribution/order:", round(day_margin, 2))
print("Night contribution/order:", round(night_margin, 2))

print("\n===============================================")
