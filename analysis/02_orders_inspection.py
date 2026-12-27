import pandas as pd

print("ZIPPTO NIGHT OWL - ORDERS INSPECTION")

orders = pd.read_csv("orders.csv")

print("\nTotal rows:", len(orders))

print("\nColumn names:")
print(orders.columns.tolist())

print("\nFirst 5 records:")
print(orders.head().to_string())

print("\nData types:")
print(orders.dtypes)

print("\nMissing values:")
print(orders.isnull().sum())
