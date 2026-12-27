import pandas as pd

orders = pd.read_csv("orders.csv")

print("DUPLICATE ANALYSIS")

print("\nTotal rows:", len(orders))

print("\nUnique order IDs:", orders["order_id"].nunique())

print("\nDuplicate rows:", orders.duplicated().sum())

print("\nRepeated order IDs:", orders["order_id"].duplicated().sum())

print("\nSample duplicate records:")
duplicates = orders[orders["order_id"].duplicated(keep=False)]
print(duplicates.head(10).to_string(index=False))
