import pandas as pd

orders = pd.read_csv("orders.csv")

print("CITY VALUES BEFORE CLEANING:")
print(orders["city"].value_counts().to_string())

print("\nTOTAL UNIQUE CITY VALUES:")
print(orders["city"].nunique())