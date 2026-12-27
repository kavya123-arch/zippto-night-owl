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

duplicates = orders[
    orders["order_id"].duplicated(keep=False)
]

compare_columns = [
    col for col in orders.columns
    if col not in ["created_at", "source_system"]
]

differences = (
    duplicates.groupby("order_id")[compare_columns]
    .nunique(dropna=False)
    .gt(1)
    .any(axis=1)
)

print("DIFFERENCES BY COLUMN:")

for col in compare_columns:
    count = (
        duplicates.groupby("order_id")[col]
        .nunique(dropna=False)
        .gt(1)
        .sum()
    )

    if count > 0:
        print(col, ":", count)

print("\nDETAILED SAMPLE:")

sample_ids = differences[differences].index[:5]

for order_id in sample_ids:
    print("\nORDER ID:", order_id)

    print(
        duplicates[duplicates["order_id"] == order_id]
        .to_string(index=False)
    )