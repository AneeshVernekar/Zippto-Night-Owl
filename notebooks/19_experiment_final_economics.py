
import pandas as pd
import json

print("=" * 70)
print("ZIPPTO - FINAL EXPERIMENT ECONOMICS")
print("=" * 70)

# Load data
orders = pd.read_csv("outputs/cleaned_orders.csv")
assignment = pd.read_csv("data/raw/experiment_assignment.csv")
stores = pd.read_csv("data/raw/stores.csv")
rider_costs = pd.read_csv("data/raw/cost_rider_by_hour.csv")

with open("data/raw/cost_sheet.json") as f:
    costs = json.load(f)

# Convert timestamps
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

launch = pd.Timestamp(
    "2026-09-28",
    tz="Asia/Kolkata"
)

# Filter delivered orders since launch
orders = orders[
    (orders["created_at_ist"] >= launch)
    & (orders["status"] == "DELIVERED")
].copy()

orders["hour"] = orders["created_at_ist"].dt.hour

# Keep night orders
night = orders[
    orders["hour"].between(0, 3)
].copy()

# Attach experiment assignment
night = night.merge(
    assignment,
    on="customer_id",
    how="inner"
)

# Rider costs
night = night.merge(
    rider_costs,
    on="hour",
    how="left"
)

# Revenue and variable costs
night["net_revenue"] = (
    costs["gross_margin_on_goods"]
    * (night["gmv"] - night["discount"])
    + night["delivery_fee"]
)

night["margin_before_store"] = (
    night["net_revenue"]
    - night["rider_cost_per_order"]
    - costs["packaging_cost_per_order"]
)

# Allocate store costs by store-night
night["night_date"] = (
    night["created_at_ist"].dt.date
)

night_store_counts = (
    night.groupby(["store_id", "night_date"])
    ["order_id"].nunique()
)

night["store_night_orders"] = [
    night_store_counts.loc[(store, date)]
    for store, date in zip(
        night["store_id"],
        night["night_date"]
    )
]

night = night.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left"
)

night["store_cost_per_order"] = 0.0

mask = night["night_enabled"] == True

night.loc[mask, "store_cost_per_order"] = (
    costs["night_store_cost_per_store_per_night_inr"]
    / night.loc[mask, "store_night_orders"]
)

night["final_margin"] = (
    night["margin_before_store"]
    - night["store_cost_per_order"]
)

# Customer-level experiment economics
customer_margin = (
    night.groupby("customer_id")
    .agg(
        night_orders=("order_id", "nunique"),
        total_margin=("final_margin", "sum"),
        total_gmv=("gmv", "sum")
    )
    .reset_index()
)

customer = assignment.merge(
    customer_margin,
    on="customer_id",
    how="left"
)

customer[
    ["night_orders", "total_margin", "total_gmv"]
] = customer[
    ["night_orders", "total_margin", "total_gmv"]
].fillna(0)

# Final summary
print("\n1. FINAL EXPERIMENT ECONOMICS")

summary = customer.groupby("experiment_group").agg(
    assigned_users=("customer_id", "count"),
    night_orders=("night_orders", "sum"),
    avg_orders_per_user=("night_orders", "mean"),
    total_margin=("total_margin", "sum"),
    margin_per_user=("total_margin", "mean"),
    avg_gmv_per_user=("total_gmv", "mean")
)

print(summary.round(2))

print("\n2. MARGIN PER NIGHT ORDER")

print(
    night.groupby("experiment_group")
    ["final_margin"].mean().round(2)
)

print("\n3. TOTAL NIGHT STORE COST ALLOCATION")

print(
    night.groupby("experiment_group")
    ["store_cost_per_order"].sum().round(2)
)

print("\n4. EXPERIMENT CONCLUSION")

free = summary.loc["free_delivery", "margin_per_user"]
control = summary.loc["control", "margin_per_user"]

print("Free delivery margin/user:", round(free, 2))
print("Control margin/user:", round(control, 2))
print("Difference:", round(free - control, 2))

print("\nANALYSIS COMPLETED")
print("=" * 70)
