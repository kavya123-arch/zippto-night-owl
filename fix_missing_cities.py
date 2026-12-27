import pandas as pd

stores = pd.read_csv("stores.csv")
store_city = stores.set_index("store_id")["city"]

files = [
    "cleaned_orders.csv",
    "refund_transactions.csv"
]

for file in files:
    df = pd.read_csv(file)

    before = df["city"].isna().sum()

    df["city"] = df["city"].fillna(
        df["store_id"].map(store_city)
    )

    after = df["city"].isna().sum()

    df.to_csv(file, index=False)

    print(f"\nFile: {file}")
    print(f"Missing cities before: {before}")
    print(f"Missing cities after: {after}")

print("\nCity correction completed!")