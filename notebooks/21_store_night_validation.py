
import pandas as pd

print("=" * 65)
print("ZIPPTO - STORE NIGHT COST VALIDATION")
print("=" * 65)

orders = pd.read_csv("outputs/cleaned_orders.csv")
stores = pd.read_csv("data/raw/stores.csv")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

launch = pd.Timestamp(
    "2026-09-28",
    tz="Asia/Kolkata"
)

night = orders[
    (orders["created_at_ist"] >= launch)
    & (orders["created_at_ist"].dt.hour.between(0, 3))
].copy()

night["night_date"] = (
    night["created_at_ist"].dt.date
)

# Identify night-enabled stores
enabled = stores[
    stores["night_enabled"] == True
]

# All calendar dates from launch through last date
dates = pd.date_range(
    "2026-09-28",
    night["created_at_ist"].max().date(),
    freq="D"
).date

# Create complete store-night calendar
calendar = pd.MultiIndex.from_product(
    [enabled["store_id"], dates],
    names=["store_id", "night_date"]
).to_frame(index=False)

# Count delivered orders per store-night
counts = night.groupby(
    ["store_id", "night_date"]
)["order_id"].nunique().reset_index(name="orders")

calendar = calendar.merge(
    counts,
    on=["store_id", "night_date"],
    how="left"
)

calendar["orders"] = calendar["orders"].fillna(0)

print("\n1. STORE NIGHT SUMMARY")
print("Eligible store-nights:", len(calendar))
print("Store-nights with orders:", (calendar["orders"] > 0).sum())
print("Zero-order store-nights:", (calendar["orders"] == 0).sum())

print("\n2. TOTAL STORE COST")

print(
    "Total store cost:",
    len(calendar) * 2300
)

print("\n3. ZERO ORDER STORE-NIGHTS BY STORE")

print(
    calendar[calendar["orders"] == 0]
    .groupby("store_id")
    .size()
)

print("\nVALIDATION COMPLETED")
print("=" * 65)
