
import pandas as pd
import numpy as np
from scipy import stats
import json

print("=" * 70)
print("ZIPPTO - EXPERIMENT DEEP ANALYSIS")
print("=" * 70)

# Load data
assignment = pd.read_csv(
    "data/raw/experiment_assignment.csv"
)

orders = pd.read_csv(
    "outputs/cleaned_orders.csv"
)

rider_costs = pd.read_csv(
    "data/raw/cost_rider_by_hour.csv"
)

with open("data/raw/cost_sheet.json") as f:
    costs = json.load(f)

# Filter experiment period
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

# Attach experiment group
orders = orders.merge(
    assignment,
    on="customer_id",
    how="inner"
)

# Night orders only
orders["hour"] = orders["created_at_ist"].dt.hour

night = orders[
    orders["hour"].between(0, 3)
].copy()

# Calculate contribution margin before
# night store cost allocation
night = night.merge(
    rider_costs,
    on="hour",
    how="left"
)

night["net_revenue"] = (
    costs["gross_margin_on_goods"]
    * (night["gmv"] - night["discount"])
    + night["delivery_fee"]
)

night["pre_store_margin"] = (
    night["net_revenue"]
    - night["rider_cost_per_order"]
    - costs["packaging_cost_per_order"]
)

# Customer-level metrics, including zero orders
customer = assignment.copy()

customer_orders = (
    night.groupby("customer_id")
    .agg(
        order_count=("order_id", "nunique"),
        gmv=("gmv", "sum"),
        pre_store_margin=("pre_store_margin", "sum")
    )
)

customer = customer.merge(
    customer_orders,
    on="customer_id",
    how="left"
)

for col in ["order_count", "gmv", "pre_store_margin"]:
    customer[col] = customer[col].fillna(0)

# Summary by group
print("\n1. CUSTOMER-LEVEL EXPERIMENT METRICS")

summary = customer.groupby(
    "experiment_group"
).agg(
    users=("customer_id", "count"),
    avg_orders=("order_count", "mean"),
    avg_gmv=("gmv", "mean"),
    avg_pre_store_margin=("pre_store_margin", "mean")
)

print(summary.round(4))

# Frequency significance
free = customer[
    customer["experiment_group"] == "free_delivery"
]

control = customer[
    customer["experiment_group"] == "control"
]

freq_test = stats.ttest_ind(
    free["order_count"],
    control["order_count"],
    equal_var=False
)

print("\n2. ORDER FREQUENCY SIGNIFICANCE")
print("Free frequency:", free["order_count"].mean())
print("Control frequency:", control["order_count"].mean())
print("Exact p-value:", freq_test.pvalue)

# Frequency difference confidence interval
a = free["order_count"].to_numpy()
b = control["order_count"].to_numpy()

diff = a.mean() - b.mean()

se = np.sqrt(
    a.var(ddof=1) / len(a)
    + b.var(ddof=1) / len(b)
)

df_welch = (
    (a.var(ddof=1)/len(a) + b.var(ddof=1)/len(b))**2
    /
    (
        (a.var(ddof=1)/len(a))**2/(len(a)-1)
        +
        (b.var(ddof=1)/len(b))**2/(len(b)-1)
    )
)

critical = stats.t.ppf(0.975, df_welch)

print("Frequency difference:", diff)
print("95% CI:", diff-critical*se, diff+critical*se)

# AOV among night orders
print("\n3. NIGHT AOV")

print(
    night.groupby("experiment_group")["gmv"]
    .mean().round(2)
)

# Weekly experiment performance
night["week_start"] = (
    night["created_at_ist"]
    .dt.tz_localize(None)
    .dt.to_period("W")
    .dt.start_time
)

weekly_orders = (
    night.groupby(
        ["week_start", "experiment_group"]
    )["order_id"]
    .nunique()
    .reset_index(name="night_orders")
)

weekly = weekly_orders.merge(
    assignment.groupby("experiment_group")
    ["customer_id"].count()
    .reset_index(name="assigned_users"),
    on="experiment_group"
)

weekly["orders_per_user"] = (
    weekly["night_orders"] / weekly["assigned_users"]
)

print("\n4. WEEKLY ORDERS PER ASSIGNED USER")
print(weekly.to_string(index=False))

print("\nANALYSIS COMPLETED")
print("=" * 70)
