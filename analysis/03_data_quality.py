import pandas as pd

orders = pd.read_csv("orders.csv")

print("ORDER STATUS COUNTS")
print(orders["status"].value_counts(dropna=False))

print("\nTEST ORDER COUNTS")
print(orders["is_test"].value_counts(dropna=False))

print("\nSOURCE SYSTEM COUNTS")
print(orders["source_system"].value_counts(dropna=False))
