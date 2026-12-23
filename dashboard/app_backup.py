
from pathlib import Path
import json

import pandas as pd
import plotly.express as px
import streamlit as st


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Zippto Night Owl | Business Dashboard",
    page_icon="🌙",
    layout="wide"
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
RAW = ROOT / "data" / "raw"


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data():

    orders = pd.read_csv(OUTPUTS / "cleaned_orders.csv")
    assignments = pd.read_csv(RAW / "experiment_assignment.csv")
    stores = pd.read_csv(RAW / "stores.csv")
    rider_costs = pd.read_csv(RAW / "cost_rider_by_hour.csv")

    with open(RAW / "cost_sheet.json", "r") as file:
        costs = json.load(file)

    orders["created_at_ist"] = pd.to_datetime(
        orders["created_at_ist"], errors="coerce"
    )

    orders["night_date"] = orders["created_at_ist"].dt.date.astype(str)

    orders["experiment_group"] = orders["customer_id"].map(
        assignments.set_index("customer_id")["experiment_group"]
    )

    orders = orders.merge(
        stores[["store_id", "night_enabled"]],
        on="store_id",
        how="left"
    )

    orders = orders.merge(
        rider_costs,
        left_on="hour_ist",
        right_on="hour",
        how="left"
    )

    # Revenue and variable costs
    orders["net_revenue"] = (
        (orders["gmv"] - orders["discount"])
        * costs["gross_margin_on_goods"]
        + orders["delivery_fee"]
    )

    orders["packaging_cost"] = costs["packaging_cost_per_order"]

    # Allocate fixed night store cost across all delivered
    # orders in each eligible store-night.
    night_orders = orders[
        orders["is_night"].astype(bool)
        & orders["night_enabled"].fillna(False).astype(bool)
    ].copy()

    store_night_counts = (
        night_orders.groupby(["store_id", "night_date"])
        .size()
        .rename("orders_in_store_night")
        .reset_index()
    )

    orders = orders.merge(
        store_night_counts,
        on=["store_id", "night_date"],
        how="left"
    )

    orders["orders_in_store_night"] = (
        orders["orders_in_store_night"].fillna(0)
    )

    store_cost = costs["night_store_cost_per_store_per_night_inr"]

    orders["allocated_store_cost"] = 0.0

    eligible = (
        orders["is_night"].astype(bool)
        & orders["night_enabled"].fillna(False).astype(bool)
        & (orders["orders_in_store_night"] > 0)
    )

    orders.loc[eligible, "allocated_store_cost"] = (
        store_cost / orders.loc[eligible, "orders_in_store_night"]
    )

    orders["contribution_margin"] = (
        orders["net_revenue"]
        - orders["rider_cost_per_order"]
        - orders["packaging_cost"]
        - orders["allocated_store_cost"]
    )

    orders["hour_band"] = orders["is_night"].map(
        {True: "Night (00:00–03:59)", False: "Day (04:00–23:59)"}
    )

    orders["on_time"] = (
        orders["delivered_minutes"] <= orders["promised_minutes"]
    )

    return orders, assignments


try:
    df, assignments = load_data()
except Exception as error:
    st.error(f"Unable to load project data: {error}")
    st.stop()


# --------------------------------------------------
# DASHBOARD TITLE
# --------------------------------------------------

st.title("🌙 Zippto Night Owl")
st.subheader("Night-Time Grocery Business Performance")
st.caption(
    "Analysis of midnight-to-4 AM orders | "
    "Experiment launched 28 September 2026"
)


# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("Dashboard Filters")

cities = sorted(df["city_clean"].dropna().unique())

selected_cities = st.sidebar.multiselect(
    "City",
    cities,
    default=cities
)

hour_options = sorted(df["hour_band"].dropna().unique())

selected_hours = st.sidebar.multiselect(
    "Hour Band",
    hour_options,
    default=hour_options
)

weeks = sorted(df["week"].dropna().unique())

selected_weeks = st.sidebar.multiselect(
    "Week",
    weeks,
    default=weeks
)

experiment_options = ["All"] + sorted(
    df["experiment_group"].dropna().unique()
)

selected_experiment = st.sidebar.selectbox(
    "Experiment Group",
    experiment_options
)


# --------------------------------------------------
# APPLY FILTERS
# --------------------------------------------------

filtered = df[
    df["city_clean"].isin(selected_cities)
    & df["hour_band"].isin(selected_hours)
    & df["week"].isin(selected_weeks)
].copy()

if selected_experiment != "All":
    filtered = filtered[
        filtered["experiment_group"] == selected_experiment
    ]


# --------------------------------------------------
# KPI METRICS
# --------------------------------------------------

st.header("Business Overview")

total_orders = len(filtered)

total_gmv = filtered["gmv"].sum()

aov = (
    total_gmv / total_orders
    if total_orders else 0
)

margin_per_order = (
    filtered["contribution_margin"].mean()
    if total_orders else 0
)

active_customers = filtered["customer_id"].nunique()

repeat_customers = (
    filtered.groupby("customer_id").size() >= 2
).sum()

repeat_rate = (
    repeat_customers / active_customers * 100
    if active_customers else 0
)

on_time_rate = (
    filtered["on_time"].mean() * 100
    if total_orders else 0
)

k1, k2, k3 = st.columns(3)

k1.metric("Delivered Orders", f"{total_orders:,}")
k2.metric("GMV", f"₹{total_gmv:,.0f}")
k3.metric("Average Order Value", f"₹{aov:,.2f}")

k4, k5, k6 = st.columns(3)

k4.metric("Contribution Margin / Order", f"₹{margin_per_order:,.2f}")
k5.metric("Repeat Customer Rate", f"{repeat_rate:.2f}%")
k6.metric("On-Time Delivery", f"{on_time_rate:.2f}%")


# --------------------------------------------------
# HOURLY PERFORMANCE
# --------------------------------------------------

st.divider()
st.header("Hourly Performance")

if not filtered.empty:

    hourly = (
        filtered.groupby("hour_ist")
        .agg(
            orders=("order_id", "count"),
            gmv=("gmv", "sum"),
            margin=("contribution_margin", "mean")
        )
        .reset_index()
    )

    fig = px.bar(
        hourly,
        x="hour_ist",
        y="orders",
        title="Delivered Orders by Hour",
        labels={
            "hour_ist": "Hour (IST)",
            "orders": "Delivered Orders"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

    fig2 = px.line(
        hourly,
        x="hour_ist",
        y="margin",
        markers=True,
        title="Average Contribution Margin by Hour",
        labels={
            "hour_ist": "Hour (IST)",
            "margin": "Margin per Order (₹)"
        }
    )

    fig2.add_hline(y=0, line_dash="dash")
    st.plotly_chart(fig2, use_container_width=True)


# --------------------------------------------------
# CITY PERFORMANCE
# --------------------------------------------------

st.divider()
st.header("City Performance")

if not filtered.empty:

    city_summary = (
        filtered.groupby("city_clean")
        .agg(
            orders=("order_id", "count"),
            gmv=("gmv", "sum"),
            avg_margin=("contribution_margin", "mean")
        )
        .reset_index()
        .sort_values("orders", ascending=False)
    )

    st.dataframe(
        city_summary,
        use_container_width=True,
        hide_index=True
    )

    fig3 = px.bar(
        city_summary,
        x="city_clean",
        y="avg_margin",
        color="avg_margin",
        title="Contribution Margin per Order by City",
        labels={
            "city_clean": "City",
            "avg_margin": "Margin per Order (₹)"
        }
    )

    fig3.add_hline(y=0, line_dash="dash")
    st.plotly_chart(fig3, use_container_width=True)



# --------------------------------------------------
# EXPERIMENT PERFORMANCE
# --------------------------------------------------

st.divider()
st.header("Free Delivery Experiment")

st.caption(
    "Full experiment cohort since 28 September 2026. "
    "This comparison uses all assigned customers, including those "
    "who placed zero orders, and is independent of dashboard filters."
)

# Use all assigned customers as the denominator
experiment_base = df[df["is_night"].astype(bool)].copy()

assigned_counts = (
    assignments.groupby("experiment_group")["customer_id"]
    .nunique()
    .rename("assigned_customers")
)

experiment_orders = (
    experiment_base.groupby("experiment_group")
    .agg(
        night_orders=("order_id", "count"),
        converted_customers=("customer_id", "nunique"),
        total_gmv=("gmv", "sum"),
        total_margin=("contribution_margin", "sum")
    )
)

experiment_summary = experiment_orders.join(assigned_counts).reset_index()

experiment_summary["conversion_rate"] = (
    experiment_summary["converted_customers"]
    / experiment_summary["assigned_customers"] * 100
)

experiment_summary["orders_per_assigned_user"] = (
    experiment_summary["night_orders"]
    / experiment_summary["assigned_customers"]
)

experiment_summary["AOV"] = (
    experiment_summary["total_gmv"]
    / experiment_summary["night_orders"]
)

experiment_summary["margin_per_order"] = (
    experiment_summary["total_margin"]
    / experiment_summary["night_orders"]
)

display_experiment = experiment_summary[
    [
        "experiment_group",
        "assigned_customers",
        "converted_customers",
        "conversion_rate",
        "night_orders",
        "orders_per_assigned_user",
        "AOV",
        "margin_per_order"
    ]
].copy()

display_experiment.columns = [
    "Experiment Group",
    "Assigned Customers",
    "Customers with Orders",
    "Conversion Rate (%)",
    "Night Orders",
    "Orders per Assigned User",
    "AOV (₹)",
    "Margin per Order (₹)"
]

st.dataframe(
    display_experiment.round(2),
    use_container_width=True,
    hide_index=True
)

# Compare the two experiment groups
control = experiment_summary[
    experiment_summary["experiment_group"] == "control"
].iloc[0]

free = experiment_summary[
    experiment_summary["experiment_group"] == "free_delivery"
].iloc[0]

st.subheader("Free Delivery Impact")

c1, c2, c3 = st.columns(3)

c1.metric(
    "Change in Orders per Assigned User",
    f"{free['orders_per_assigned_user'] - control['orders_per_assigned_user']:+.3f}"
)

c2.metric(
    "Change in Conversion Rate",
    f"{free['conversion_rate'] - control['conversion_rate']:+.2f} pp"
)

c3.metric(
    "Change in Margin per Order",
    f"₹{free['margin_per_order'] - control['margin_per_order']:+.2f}"
)

fig4 = px.bar(
    experiment_summary,
    x="experiment_group",
    y="orders_per_assigned_user",
    title="Night Orders per Assigned Customer",
    labels={
        "experiment_group": "Experiment Group",
        "orders_per_assigned_user": "Orders per Assigned Customer"
    },
    text_auto=".3f"
)

st.plotly_chart(fig4, use_container_width=True)

fig5 = px.bar(
    experiment_summary,
    x="experiment_group",
    y="margin_per_order",
    title="Contribution Margin per Night Order",
    labels={
        "experiment_group": "Experiment Group",
        "margin_per_order": "Margin per Order (₹)"
    },
    text_auto=".2f"
)

fig5.add_hline(y=0, line_dash="dash")
st.plotly_chart(fig5, use_container_width=True)

# --------------------------------------------------
# ORDER-LEVEL DRILL DOWN
# --------------------------------------------------

st.divider()
st.header("Order-Level Details")

display_columns = [
    "order_id",
    "customer_id",
    "city_clean",
    "created_at_ist",
    "hour_ist",
    "experiment_group",
    "gmv",
    "delivery_fee",
    "contribution_margin"
]

if not filtered.empty:

    st.dataframe(
        filtered[display_columns].sort_values(
            "created_at_ist", ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

    csv = filtered[display_columns].to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Filtered Orders CSV",
        data=csv,
        file_name="zippto_filtered_orders.csv",
        mime="text/csv"
    )

else:
    st.warning("No orders match the selected filters.")


st.caption(
    "Source: Zippto project datasets. "
    "Contribution margin includes allocated night store costs."
)
