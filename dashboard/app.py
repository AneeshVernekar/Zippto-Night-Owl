from pathlib import Path
import json
import io
import shutil
import subprocess
import sys
import urllib.request
import zipfile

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
# AUTOMATIC DATA SETUP FOR STREAMLIT CLOUD
# --------------------------------------------------

DATASET_URL = (
    "https://d2ufls9ug2ki79.cloudfront.net/"
    "uploaded/1797833337810-zippto_night_owl_v1.1.zip"
)


def ensure_data_files():

    required_files = [
        "orders.csv",
        "experiment_assignment.csv",
        "stores.csv",
        "cost_rider_by_hour.csv",
        "cost_sheet.json"
    ]

    missing_files = [
        name for name in required_files
        if not (RAW / name).exists()
    ]

    if missing_files:

        RAW.mkdir(parents=True, exist_ok=True)

        with urllib.request.urlopen(
            DATASET_URL, timeout=120
        ) as response:

            zip_data = response.read()

        with zipfile.ZipFile(io.BytesIO(zip_data)) as archive:

            available_files = set(archive.namelist())

            for name in missing_files:

                if name not in available_files:
                    raise FileNotFoundError(
                        f"Dataset file missing: {name}"
                    )

                with archive.open(name) as source:
                    with open(RAW / name, "wb") as destination:
                        shutil.copyfileobj(source, destination)

    cleaned_file = OUTPUTS / "cleaned_orders.csv"

    if not cleaned_file.exists():

        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "notebooks" / "05_clean_data.py")
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True
        )

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data():

    ensure_data_files()
    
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
# KPI METRICS - NIGHT OPERATIONS SINCE LAUNCH
# --------------------------------------------------

st.header("Business Overview")

launch = pd.Timestamp(
    "2026-09-28",
    tz="Asia/Kolkata"
)

# Focus on night orders since experiment launch
night_filtered = filtered[
    (filtered["created_at_ist"] >= launch)
    & (filtered["is_night"].astype(bool))
].copy()

total_orders = night_filtered["order_id"].nunique()

total_gmv = night_filtered["gmv"].sum()

aov = (
    total_gmv / total_orders
    if total_orders else 0
)

margin_per_order = (
    night_filtered["contribution_margin"].mean()
    if total_orders else 0
)

# Repeat rate: customers with 2+ night orders
# divided by customers with at least 1 night order
customer_orders = (
    night_filtered.groupby("customer_id")["order_id"]
    .nunique()
)

active_customers = len(customer_orders)

repeat_customers = (
    customer_orders >= 2
).sum()

repeat_rate = (
    repeat_customers / active_customers * 100
    if active_customers else 0
)

on_time_rate = (
    night_filtered["on_time"].mean() * 100
    if total_orders else 0
)

k1, k2, k3 = st.columns(3)

k1.metric("Night Delivered Orders", f"{total_orders:,}")
k2.metric("Night GMV", f"₹{total_gmv:,.0f}")
k3.metric("Night Average Order Value", f"₹{aov:,.2f}")

k4, k5, k6 = st.columns(3)

k4.metric("Contribution Margin / Order", f"₹{margin_per_order:,.2f}")
k5.metric("Night Repeat Customer Rate", f"{repeat_rate:.2f}%")
k6.metric("Night On-Time Delivery", f"{on_time_rate:.2f}%")



# --------------------------------------------------
# HOURLY PERFORMANCE - NIGHT OPERATIONS
# --------------------------------------------------

st.divider()
st.header("Hourly Performance")

launch = pd.Timestamp(
    "2026-09-28",
    tz="Asia/Kolkata"
)

hourly_data = filtered[
    (filtered["created_at_ist"] >= launch)
    & (filtered["is_night"].astype(bool))
].copy()

if not hourly_data.empty:

    hourly = (
        hourly_data.groupby("hour_ist")
        .agg(
            orders=("order_id", "nunique"),
            gmv=("gmv", "sum"),
            margin=("contribution_margin", "mean")
        )
        .reindex([0, 1, 2, 3], fill_value=0)
        .rename_axis("hour_ist")
        .reset_index()
    )

    hourly["hour_label"] = hourly["hour_ist"].map(
        {
            0: "12 AM",
            1: "1 AM",
            2: "2 AM",
            3: "3 AM"
        }
    )

    fig = px.bar(
        hourly,
        x="hour_label",
        y="orders",
        text_auto=True,
        title="Night Delivered Orders by Hour",
        labels={
            "hour_label": "Hour (IST)",
            "orders": "Delivered Orders"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

    fig2 = px.line(
        hourly,
        x="hour_label",
        y="margin",
        markers=True,
        text="margin",
        title="Average Contribution Margin by Night Hour",
        labels={
            "hour_label": "Hour (IST)",
            "margin": "Margin per Order (₹)"
        }
    )

    fig2.add_hline(y=0, line_dash="dash")

    st.plotly_chart(fig2, use_container_width=True)

else:
    st.warning("No night orders found for the selected filters.")


# --------------------------------------------------
# CITY PERFORMANCE
# --------------------------------------------------

st.divider()
st.header("City Performance")

# Analyse night orders only
city_data = filtered[
    (filtered["created_at_ist"] >= launch)
    & (filtered["is_night"].astype(bool))
].copy()

if not city_data.empty:

    city_summary = (
        city_data.groupby("city_clean")
        .agg(
            night_orders=("order_id", "nunique"),
            night_gmv=("gmv", "sum"),
            avg_margin=("contribution_margin", "mean")
        )
        .reset_index()
        .sort_values("avg_margin", ascending=True)
    )

    city_summary.columns = [
        "City",
        "Night Orders",
        "Night GMV (₹)",
        "Margin per Order (₹)"
    ]

    st.subheader("Night Performance by City")

    st.dataframe(
        city_summary.round(2),
        use_container_width=True,
        hide_index=True
    )

    # Night orders by city
    fig3 = px.bar(
        city_summary.sort_values(
            "Night Orders", ascending=False
        ),
        x="City",
        y="Night Orders",
        title="Night Delivered Orders by City",
        text_auto=True
    )

    st.plotly_chart(fig3, use_container_width=True)

    # Contribution margin by city
    fig4 = px.bar(
        city_summary,
        x="City",
        y="Margin per Order (₹)",
        color="Margin per Order (₹)",
        title="Night Contribution Margin per Order by City",
        text_auto=".2f"
    )

    fig4.add_hline(y=0, line_dash="dash")

    st.plotly_chart(fig4, use_container_width=True)

else:
    st.warning("No night orders match the selected filters.")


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
experiment_base = df[
    (df["created_at_ist"] >= launch)
    & (df["is_night"].astype(bool))
].copy()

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

experiment_summary = (
    assigned_counts.to_frame()
    .join(experiment_orders)
    .fillna(0)
    .reset_index()
)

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

experiment_summary["margin_per_assigned_user"] = (
    experiment_summary["total_margin"]
    / experiment_summary["assigned_customers"]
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
        "margin_per_order",
        "margin_per_assigned_user"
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
    "Margin per Order (₹)",
    "Margin per Assigned Customer (₹)"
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

frequency_lift = (
    (free["orders_per_assigned_user"]
     / control["orders_per_assigned_user"] - 1) * 100
)

c1.metric(
    "Order Frequency Lift",
    f"{frequency_lift:+.2f}%"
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
# BUSINESS INTERPRETATION
# --------------------------------------------------

st.divider()
st.header("Business Interpretation")

st.markdown("""
### 1. Customer Behaviour

- Free delivery increased night orders per assigned customer
  from 0.650 to 0.747.
- This is an increase of approximately 14.9%.
- Conversion improved by only 0.35 percentage points.
- The conversion improvement was not statistically significant.

### 2. Financial Impact

- Control contribution margin: -₹8.31 per night order.
- Free delivery contribution margin: -₹32.91 per night order.
- Free delivery reduced allocated contribution margin by ₹24.60
  per night order compared with control.

### 3. Business Recommendation

Do not expand free delivery across all night orders yet.

Instead:
- Test a minimum order value for free delivery.
- Consider targeted offers for selected customer segments.
- Review rider and night-store operating costs.
- Run another controlled experiment before scaling.

### 4. Important Statistical Limitation

The margin comparison includes allocated shared store costs.
The customer-level statistical test does not fully account for
correlation between orders within the same store-night.

A store-night clustered analysis or bootstrap should be used
to confirm the statistical uncertainty before making a final
investment decision.
""")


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
