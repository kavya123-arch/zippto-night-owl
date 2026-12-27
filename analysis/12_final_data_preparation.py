import pandas as pd

# STEP 1: Load cleaned dataset
orders = pd.read_csv("cleaned_orders.csv")

# STEP 2: Separate delivered orders
delivered = orders[
    orders["status"] == "DELIVERED"
].copy()

# STEP 3: Separate refund transactions
refunds = orders[
    orders["status"] == "REFUNDED"
].copy()

# STEP 4: Separate cancelled orders
cancelled = orders[
    orders["status"] == "CANCELLED"
].copy()

# STEP 5: Save separate datasets
delivered.to_csv("delivered_orders.csv", index=False)
refunds.to_csv("refund_transactions.csv", index=False)
cancelled.to_csv("cancelled_orders.csv", index=False)

# STEP 6: Display results
print("FINAL DATA PREPARATION COMPLETED")

print("Delivered orders:", len(delivered))
print("Refund transactions:", len(refunds))
print("Cancelled orders:", len(cancelled))

print("\nFILES CREATED:")
print("delivered_orders.csv")
print("refund_transactions.csv")
print("cancelled_orders.csv")