import pandas as pd
import os

print("ZIPPTO NIGHT OWL - DATASET EXPLORATION")

files = [
    "orders.csv",
    "customers.csv",
    "stores.csv",
    "riders.csv",
    "experiment_assignment.csv",
    "cost_rider_by_hour.csv"
]

for file in files:
    if os.path.exists(file):
        df = pd.read_csv(file)

        print("\nDataset:", file)
        print("Rows:", len(df))
        print("Columns:", len(df.columns))
        print("Column names:", list(df.columns))

    else:
        print("File not found:", file)
