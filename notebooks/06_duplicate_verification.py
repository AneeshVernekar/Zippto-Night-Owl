
import pandas as pd

df = pd.read_csv("data/raw/orders.csv")

print("=" * 60)
print("DUPLICATE VERIFICATION")
print("=" * 60)

# Find repeated order IDs
repeated = df[df.duplicated("order_id", keep=False)].copy()

# Check how many records each ID has
counts = repeated.groupby("order_id").size()

print("\n1. RECORDS PER REPEATED ORDER ID")
print(counts.value_counts().sort_index())

# Check whether repeated IDs belong to different systems
print("\n2. SOURCE SYSTEM COMBINATIONS")

source_counts = repeated.groupby("order_id")["source_system"].nunique()
print(source_counts.value_counts())

# Check business field consistency
business_columns = [
    "customer_id",
    "store_id",
    "rider_id",
    "gmv",
    "discount",
    "delivery_fee",
    "status",
    "promised_minutes",
    "delivered_minutes",
    "is_test"
]

field_counts = repeated.groupby("order_id")[business_columns].nunique()

print("\n3. IDs WITH DIFFERENT BUSINESS FIELDS")

print(
    field_counts.gt(1).any(axis=1).sum()
)

# Check exact duplicate overlap
exact_duplicate_mask = df.duplicated(keep="first")

print("\n4. EXACT DUPLICATE ROWS")
print(exact_duplicate_mask.sum())

exact_duplicate_ids = df.loc[
    exact_duplicate_mask, "order_id"
].nunique()

print("Distinct order IDs among exact duplicate rows:",
      exact_duplicate_ids)

# Show source system examples
print("\n5. SAMPLE SOURCE SYSTEM RECORDS")

print(
    repeated[
        ["order_id", "source_system", "created_at", "city"]
    ].head(12).to_string(index=False)
)

print("\nVERIFICATION COMPLETED")
print("=" * 60)
