
import pandas as pd
import json

print("=" * 65)
print("ZIPPTO - CONTRIBUTION MARGIN ANALYSIS")
print("=" * 65)

# 1. Load data
orders = pd.read_csv("outputs/cleaned_orders.csv")
stores = pd.read_csv("data/raw/stores.csv")
rider_costs = pd.read_csv("data/raw/cost_rider_by_hour.csv")

with open("data/raw/cost_sheet.json", "r") as file:
    costs = json.load(file)

# 2. Convert timestamps
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

launch_date = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

orders = orders[
    orders["created_at_ist"] >= launch_date
].copy()

# 3. Add hour and date
orders["hour"] = orders["created_at_ist"].dt.hour

orders["date"] = (
    orders["created_at_ist"].dt.date
)

orders["is_night"] = orders["hour"].between(0, 3)

# 4. Standardise store data
stores["night_enabled"] = (
    stores["night_enabled"].astype(bool)
)

# 5. Calculate net revenue
orders["net_revenue"] = (
    costs["gross_margin_on_goods"]
    * (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

# 6. Add rider cost
orders = orders.merge(
    rider_costs,
    left_on="hour",
    right_on="hour",
    how="left"
)

# 7. Add packaging cost
orders["packaging_cost"] = (
    costs["packaging_cost_per_order"]
)

# 8. Calculate night store cost
night_orders = orders[
    orders["is_night"]
].copy()

night_orders = night_orders.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left"
)

# Count orders per store per night
store_night_counts = (
    night_orders.groupby(["store_id", "date"])
    .size()
    .reset_index(name="orders_in_store_night")
)

# Generate all operating store-nights since launch,
# including store-nights with zero orders
night_enabled_stores = stores[
    stores["night_enabled"]
]["store_id"].tolist()

all_dates = pd.date_range(
    start="2026-09-28",
    end=orders["created_at_ist"].max().date(),
    freq="D"
).date

store_nights = pd.MultiIndex.from_product(
    [night_enabled_stores, all_dates],
    names=["store_id", "date"]
).to_frame(index=False)

store_nights = store_nights.merge(
    store_night_counts,
    on=["store_id", "date"],
    how="left"
)

store_nights["orders_in_store_night"] = (
    store_nights["orders_in_store_night"].fillna(0)
)

store_nights["store_cost"] = (
    costs["night_store_cost_per_store_per_night_inr"]
)

# Allocate cost equally across that store-night's orders
store_nights["store_cost_per_order"] = 0.0

active_mask = (
    store_nights["orders_in_store_night"] > 0
)

store_nights.loc[
    active_mask,
    "store_cost_per_order"
] = (
    store_nights.loc[active_mask, "store_cost"]
    / store_nights.loc[active_mask, "orders_in_store_night"]
)

# 9. Attach store cost to night orders
night_orders = night_orders.merge(
    store_nights[
        ["store_id", "date", "store_cost_per_order"]
    ],
    on=["store_id", "date"],
    how="left"
)

night_orders["store_cost_per_order"] = (
    night_orders["store_cost_per_order"].fillna(0)
)

# 10. Calculate contribution margin
night_orders["contribution_margin"] = (
    night_orders["net_revenue"]
    - night_orders["rider_cost_per_order"]
    - night_orders["packaging_cost"]
    - night_orders["store_cost_per_order"]
)

# Calculate day margin separately
day_orders = orders[
    ~orders["is_night"]
].copy()

day_orders["store_cost_per_order"] = 0

day_orders["contribution_margin"] = (
    day_orders["net_revenue"]
    - day_orders["rider_cost_per_order"]
    - day_orders["packaging_cost"]
)

# 11. Question 6
print("\nQUESTION 6: CONTRIBUTION MARGIN PER ORDER")

print(
    "Day:",
    round(day_orders["contribution_margin"].mean(), 2)
)

print(
    "Night:",
    round(night_orders["contribution_margin"].mean(), 2)
)

# 12. Question 7
print("\nQUESTION 7: CITY WITH MOST NEGATIVE NIGHT MARGIN")

city_margin = (
    night_orders.groupby("city_clean")[
        "contribution_margin"
    ].mean().sort_values()
)

print(city_margin.round(2))

# 13. Store-night validation
print("\nSTORE-NIGHT COST VALIDATION")

print("Night-enabled stores:", len(night_enabled_stores))
print("Total store-nights:", len(store_nights))
print("Zero-order store-nights:", (
    store_nights["orders_in_store_night"] == 0
).sum())

print("\nANALYSIS COMPLETED")
print("=" * 65)
