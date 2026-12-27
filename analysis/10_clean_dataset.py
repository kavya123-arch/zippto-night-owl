import pandas as pd

# STEP 1: Load raw data
orders = pd.read_csv("orders.csv")

# STEP 2: Correct timestamps to IST
raw_time = orders["created_at"].astype(str)
utc_mask = raw_time.str.endswith("Z")

orders["created_ist"] = pd.Series(
    pd.NaT,
    index=orders.index,
    dtype="datetime64[ns, Asia/Kolkata]"
)

orders.loc[utc_mask, "created_ist"] = (
    pd.to_datetime(raw_time[utc_mask], utc=True)
    .dt.tz_convert("Asia/Kolkata")
)

orders.loc[~utc_mask, "created_ist"] = (
    pd.to_datetime(raw_time[~utc_mask])
    .dt.tz_localize("Asia/Kolkata")
)

# STEP 3: Standardise city names
city_mapping = {
    "Bengaluru": "Bengaluru",
    "bengaluru": "Bengaluru",
    "Bangalore": "Bengaluru",
    "BLR": "Bengaluru",
    "Mumbai": "Mumbai",
    "mumbai": "Mumbai",
    "Bombay": "Mumbai",
    "Gurugram": "Gurugram",
    "gurugram": "Gurugram",
    "Gurgaon": "Gurugram",
    "Hyderabad": "Hyderabad",
    "hyderabad": "Hyderabad",
    "Hyd": "Hyderabad"
}

orders["city"] = orders["city"].map(city_mapping)

# STEP 4: Remove test orders
orders = orders[orders["is_test"] == False].copy()

# STEP 5: Remove duplicate order IDs
orders = orders.drop_duplicates(
    subset=["order_id"],
    keep="first"
)

# STEP 6: Save cleaned dataset
orders.to_csv("cleaned_orders.csv", index=False)

print("CLEANING COMPLETED")
print("Final rows:", len(orders))
print("Unique order IDs:", orders["order_id"].nunique())
print("\nCity counts:")
print(orders["city"].value_counts())
print("\nSTATUS COUNTS IN CLEANED DATA:")
print(orders["status"].value_counts())

print("\nREFUNDED ROWS IN CLEANED DATA:")
print(orders[orders["status"] == "REFUNDED"].shape[0])

print("\nREFUNDED ROWS IN RAW DATA:")
raw_orders = pd.read_csv("orders.csv")
print(raw_orders[raw_orders["status"] == "REFUNDED"].shape[0])