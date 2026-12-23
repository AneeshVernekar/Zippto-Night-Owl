
import pandas as pd

df = pd.read_csv("data/raw/orders.csv")

print("=" * 60)
print("DUPLICATE ORDER INVESTIGATION")
print("=" * 60)

# 1. Find order IDs appearing multiple times
counts = df["order_id"].value_counts()

repeated_ids = counts[counts > 1]

print("\n1. REPEATED ORDER ID SUMMARY")
print("Number of repeated order IDs:", len(repeated_ids))
print("Total rows belonging to repeated IDs:",
      repeated_ids.sum())

# 2. Examine status combinations
repeated_df = df[
    df["order_id"].isin(repeated_ids.index)
]

print("\n2. STATUS COUNTS FOR REPEATED IDs")
print(repeated_df["status"].value_counts())

# 3. Find IDs with more than one status
status_counts = (
    repeated_df.groupby("order_id")["status"].nunique()
)

print("\n3. IDs WITH MULTIPLE STATUSES")
print((status_counts > 1).sum())

# 4. Show some examples
print("\n4. SAMPLE REPEATED ORDER IDS")

sample_ids = repeated_ids.head(10).index

print(
    repeated_df[
        repeated_df["order_id"].isin(sample_ids)
    ][
        ["order_id", "status", "gmv", "discount",
         "created_at", "source_system"]
    ].to_string(index=False)
)

# 5. Check exact duplicates
print("\n5. EXACT DUPLICATE ROWS")
print(df.duplicated().sum())

print("\nINVESTIGATION COMPLETED")
print("=" * 60)
