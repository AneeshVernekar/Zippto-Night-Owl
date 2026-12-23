
import pandas as pd

# Load original orders
df = pd.read_csv("data/raw/orders.csv")

print("=" * 60)
print("ZIPPTO - DATA QUALITY AUDIT")
print("=" * 60)

# 1. Check order statuses
print("\n1. ORDER STATUS COUNTS")
print(df["status"].value_counts(dropna=False))

# 2. Check duplicate rows
print("\n2. DUPLICATE ANALYSIS")
print("Exact duplicate rows:", df.duplicated().sum())

print(
    "Repeated order IDs:",
    df["order_id"].duplicated().sum()
)

# 3. Check city spellings
print("\n3. CITY SPELLINGS")
print(df["city"].value_counts())

# 4. Check UTC and IST source systems
print("\n4. SOURCE SYSTEM COUNTS")
print(df["source_system"].value_counts())

# 5. Check test orders
print("\n5. TEST ORDERS")
print(df["is_test"].value_counts())

# 6. Check missing delivery times by status
print("\n6. MISSING DELIVERY TIMES BY STATUS")

print(
    df.groupby("status")["delivered_minutes"]
    .apply(lambda x: x.isna().sum())
)

# 7. Check negative GMV rows
print("\n7. NEGATIVE GMV ROWS")

print(
    df[df["gmv"] < 0]["status"].value_counts()
)

# 8. Check timestamp examples
print("\n8. TIMESTAMP EXAMPLES")

print(
    df.groupby("source_system")["created_at"]
    .head(5)
    .to_string(index=False)
)

print("\nAUDIT COMPLETED")
print("=" * 60)
