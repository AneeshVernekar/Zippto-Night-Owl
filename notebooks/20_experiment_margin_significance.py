
import pandas as pd
import numpy as np
from scipy import stats

print("=" * 70)
print("ZIPPTO - EXPERIMENT MARGIN SIGNIFICANCE TEST")
print("=" * 70)

# Load experiment results
orders = pd.read_csv("outputs/cleaned_orders.csv")
assignment = pd.read_csv("data/raw/experiment_assignment.csv")
stores = pd.read_csv("data/raw/stores.csv")
rider = pd.read_csv("data/raw/cost_rider_by_hour.csv")

import json

with open("data/raw/cost_sheet.json") as f:
    costs = json.load(f)

# Prepare orders
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

launch = pd.Timestamp(
    "2026-09-28",
    tz="Asia/Kolkata"
)

orders = orders[
    orders["created_at_ist"] >= launch
].copy()

orders["hour"] = orders["created_at_ist"].dt.hour

night = orders[
    orders["hour"].between(0, 3)
].copy()

night = night.merge(assignment, on="customer_id")

night = night.merge(rider, on="hour")

# Calculate margin
night["revenue"] = (
    costs["gross_margin_on_goods"]
    * (night["gmv"] - night["discount"])
    + night["delivery_fee"]
)

night["margin_before_store"] = (
    night["revenue"]
    - night["rider_cost_per_order"]
    - costs["packaging_cost_per_order"]
)

# Allocate store costs
night["night_date"] = night["created_at_ist"].dt.date

counts = night.groupby(
    ["store_id", "night_date"]
)["order_id"].nunique()

night["store_night_orders"] = [
    counts.loc[(s, d)]
    for s, d in zip(night["store_id"], night["night_date"])
]

night = night.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id"
)

night["store_cost"] = 0.0

mask = night["night_enabled"]

night.loc[mask, "store_cost"] = (
    costs["night_store_cost_per_store_per_night_inr"]
    / night.loc[mask, "store_night_orders"]
)

night["margin"] = (
    night["margin_before_store"] - night["store_cost"]
)

# Customer-level results
customer_margin = night.groupby("customer_id").agg(
    total_margin=("margin", "sum"),
    night_orders=("order_id", "nunique")
)

customer = assignment.merge(
    customer_margin,
    on="customer_id",
    how="left"
)

customer[["total_margin", "night_orders"]] = (
    customer[["total_margin", "night_orders"]].fillna(0)
)

free = customer.loc[
    customer["experiment_group"] == "free_delivery",
    "total_margin"
].to_numpy()

control = customer.loc[
    customer["experiment_group"] == "control",
    "total_margin"
].to_numpy()

# Welch's t-test
test = stats.ttest_ind(
    free,
    control,
    equal_var=False
)

difference = free.mean() - control.mean()

se = np.sqrt(
    free.var(ddof=1) / len(free)
    + control.var(ddof=1) / len(control)
)

df = (
    (free.var(ddof=1)/len(free) + control.var(ddof=1)/len(control))**2
    /
    (
        (free.var(ddof=1)/len(free))**2/(len(free)-1)
        +
        (control.var(ddof=1)/len(control))**2/(len(control)-1)
    )
)

critical = stats.t.ppf(0.975, df)

lower = difference - critical * se
upper = difference + critical * se

print("\n1. CUSTOMER-LEVEL MARGIN")
print("Free delivery:", round(free.mean(), 4))
print("Control:", round(control.mean(), 4))

print("\n2. MARGIN DIFFERENCE")
print("Difference:", round(difference, 4))
print("95% CI:", round(lower, 4), "to", round(upper, 4))
print("P-value:", test.pvalue)

print("\n3. STATISTICAL CONCLUSION")

if test.pvalue < 0.05:
    print("Margin difference is statistically significant.")
else:
    print("Margin difference is NOT statistically significant.")

print("\nANALYSIS COMPLETED")
print("=" * 70)
