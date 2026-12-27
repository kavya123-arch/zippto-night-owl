import pandas as pd

raw = pd.read_csv("orders.csv")
cleaned = pd.read_csv("cleaned_orders.csv")

# Find refund rows in raw data
raw_refunds = raw[raw["status"] == "REFUNDED"]

# Find refund order IDs missing from cleaned data
cleaned_ids = set(cleaned["order_id"])

missing_refunds = raw_refunds[
    ~raw_refunds["order_id"].isin(cleaned_ids)
]

print("RAW REFUND ROWS:", len(raw_refunds))
print("MISSING REFUND ROWS:", len(missing_refunds))

print("\nMISSING REFUND SAMPLE:")
print(missing_refunds.head(15).to_string(index=False))

print("\nDUPLICATE ORDER IDs WITH DIFFERENT STATUSES:")

status_check = (
    raw.groupby("order_id")["status"]
    .nunique()
)

print("Count:", (status_check > 1).sum())