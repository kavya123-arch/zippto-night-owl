import pandas as pd

orders = pd.read_csv("orders.csv")

raw_time = orders["created_at"].astype(str)
utc_mask = raw_time.str.endswith("Z")

# Create an empty timezone-aware timestamp column
orders["created_ist"] = pd.Series(
    pd.NaT, index=orders.index, dtype="datetime64[ns, Asia/Kolkata]"
)

# Convert UTC timestamps into IST
orders.loc[utc_mask, "created_ist"] = (
    pd.to_datetime(raw_time[utc_mask], utc=True)
    .dt.tz_convert("Asia/Kolkata")
)

# Keep existing IST timestamps unchanged
orders.loc[~utc_mask, "created_ist"] = (
    pd.to_datetime(raw_time[~utc_mask])
    .dt.tz_localize("Asia/Kolkata")
)

print("CORRECTED TIMESTAMP INVESTIGATION")

print("\nUTC rows:", utc_mask.sum())
print("IST rows:", (~utc_mask).sum())

print("\nRepeated order IDs:")
repeated = orders[
    orders["order_id"].duplicated(keep=False)
]

print("Unique repeated IDs:", repeated["order_id"].nunique())

print("\nSample corrected timestamps:")

print(
    repeated[
        ["order_id", "created_at", "created_ist", "status", "gmv"]
    ].head(20).to_string(index=False)
)