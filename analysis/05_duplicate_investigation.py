import pandas as pd

orders = pd.read_csv("orders.csv")

print("EXACT DUPLICATE ROWS")

exact = orders[orders.duplicated(keep=False)]

print("Rows involved:", len(exact))
print(exact.head(10).to_string(index=False))

print("\nREPEATED ORDER IDS BY STATUS")

repeated = orders[orders["order_id"].duplicated(keep=False)]

print(repeated.groupby("status")["order_id"].count())

print("\nSAMPLE REPEATED ORDER IDS")

print(
    repeated.sort_values("order_id")
    [["order_id", "status", "gmv", "created_at"]]
    .head(20)
    .to_string(index=False)
)