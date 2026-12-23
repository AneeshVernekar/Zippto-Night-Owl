
import pandas as pd
import json
from scipy import stats

print("=" * 65)
print("ZIPPTO - EXPERIMENT SUMMARY")
print("=" * 65)

assignment = pd.read_csv(
    "data/raw/experiment_assignment.csv"
)

orders = pd.read_csv(
    "outputs/cleaned_orders.csv"
)

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

launch = pd.Timestamp(
    "2026-09-28",
    tz="Asia/Kolkata"
)

orders = orders[
    (orders["created_at_ist"] >= launch)
    & (orders["status"] == "DELIVERED")
].copy()

orders["hour"] = orders["created_at_ist"].dt.hour

night = orders[
    orders["hour"].between(0, 3)
].copy()

night = night.merge(
    assignment,
    on="customer_id",
    how="inner"
)

# Customer-level experiment summary
customer_orders = (
    night.groupby("customer_id")
    .agg(
        night_orders=("order_id", "nunique"),
        night_gmv=("gmv", "sum")
    )
    .reset_index()
)

customer = assignment.merge(
    customer_orders,
    on="customer_id",
    how="left"
)

customer[["night_orders", "night_gmv"]] = (
    customer[["night_orders", "night_gmv"]].fillna(0)
)

summary = customer.groupby("experiment_group").agg(
    assigned_users=("customer_id", "count"),
    night_orders=("night_orders", "sum"),
    avg_orders_per_user=("night_orders", "mean"),
    avg_gmv_per_user=("night_gmv", "mean")
)

summary["night_conversion_pct"] = (
    customer.assign(
        converted=customer["night_orders"] > 0
    ).groupby("experiment_group")["converted"].mean() * 100
)

print("\n1. EXPERIMENT SUMMARY")
print(summary.round(4))

# Night AOV
print("\n2. NIGHT AOV")
print(
    night.groupby("experiment_group")["gmv"]
    .mean().round(2)
)

# Frequency test
free = customer[
    customer["experiment_group"] == "free_delivery"
]["night_orders"]

control = customer[
    customer["experiment_group"] == "control"
]["night_orders"]

test = stats.ttest_ind(
    free,
    control,
    equal_var=False
)

print("\n3. FREQUENCY TEST")
print("Difference:", free.mean() - control.mean())
print("P-value:", test.pvalue)

# Save outputs
summary.to_csv(
    "outputs/experiment_summary.csv"
)

print("\nSaved: outputs/experiment_summary.csv")

print("\nSUMMARY COMPLETED")
print("=" * 65)
