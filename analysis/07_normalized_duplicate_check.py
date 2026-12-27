import pandas as pd

orders = pd.read_csv("orders.csv")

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

print("TOTAL ROWS:", len(orders))

print("\nDUPLICATE ORDER IDs:")
print(orders["order_id"].duplicated().sum())

print("\nDUPLICATE ORDER ID SAMPLE:")
duplicates = orders[
    orders["order_id"].duplicated(keep=False)
].sort_values("order_id")

print(duplicates[
    ["order_id", "created_at", "created_ist", "status", "gmv"]
].head(20).to_string(index=False))