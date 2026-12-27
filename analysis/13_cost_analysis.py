import pandas as pd
import json

# STEP 1: Read cost sheet
with open("cost_sheet.json", "r") as file:
    costs = json.load(file)

print("COST SHEET:")
print(json.dumps(costs, indent=4))

# STEP 2: Read hourly rider costs
rider_costs = pd.read_csv("cost_rider_by_hour.csv")

print("\nRIDER COST BY HOUR:")
print(rider_costs.to_string(index=False))

# STEP 3: Inspect columns
print("\nRIDER COST COLUMNS:")
print(list(rider_costs.columns))
# STEP 4: Inspect store information
stores = pd.read_csv("stores.csv")

print("\nSTORE DATA:")
print(stores.to_string(index=False))

print("\nSTORE COLUMNS:")
print(list(stores.columns))