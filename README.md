# 🌙 Zippto Night Owl — Night-Time Grocery Business Analysis

## Project Overview

Zippto Night Owl is a data analytics project focused on understanding the business performance and profitability of night-time grocery delivery operations in India.

The project analyzes order data, customer behaviour, delivery performance, city-level performance, and a free-delivery experiment to identify opportunities to improve profitability.

**Business focus:** Night operations between 12:00 AM and 4:00 AM.

## Business Objectives

- Evaluate night-time order demand and customer behaviour.
- Analyze revenue, contribution margin, and delivery performance.
- Identify city-level profitability differences.
- Measure the impact of a free-delivery experiment.
- Provide data-driven recommendations for improving night operations.

## Tech Stack

- Python
- Pandas
- NumPy
- Plotly
- Streamlit
- JSON
- Git

## Key Analysis and Findings

### Night Operations

- Night orders account for approximately 16.89% of delivered orders.
- Night contribution margin averages approximately -₹21.52 per order.
- Night on-time delivery rate is 80.31%.
- Night repeat customer rate is 85.72%.

### Free-Delivery Experiment

The experiment compares customers assigned to a control group and a free-delivery group.

| Metric | Control | Free Delivery |
|---|---:|---:|
| Orders per assigned customer | 0.650 | 0.747 |
| Conversion rate | 21.18% | 21.53% |
| Average order value | ₹474.54 | ₹475.54 |
| Margin per order | -₹8.31 | -₹32.91 |
| Margin per assigned customer | -₹5.41 | -₹24.58 |

**Key takeaway:** Free delivery increased order frequency by approximately 14.85%, but contribution margin deteriorated. A universal free-delivery rollout is therefore not recommended without improving unit economics.

## Dashboard Features

The interactive Streamlit dashboard includes:

- Business overview and KPI metrics.
- Hourly night-order performance.
- City-level performance comparison.
- Free-delivery experiment analysis.
- Contribution-margin comparisons.
- Business interpretation and recommendations.
- Order-level data exploration and CSV export.
- Interactive city, hour, week, and experiment filters.

## Project Structure

```text
Zippto_Night_Owl/
│
├── dashboard/
│   ├── app.py
│   └── app_backup.py
│
├── data/
│   └── raw/
│
├── notebooks/
│   └── Analysis and experiment scripts
│
├── outputs/
│   └── cleaned data and analysis outputs
│
├── reports/
│   ├── answers.md
│   └── cfo_memo.md
│
├── questions.md
├── README.md
└── requirements.txt
```

## How to Run the Dashboard

### 1. Clone the repository

```bash
git clone https://github.com/AneeshVernekar/Zippto-Night-Owl.git
cd Zippto-Night-Owl
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows:

```powershell
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the dashboard

```bash
streamlit run dashboard/app.py
```

## Business Recommendations

1. Avoid a universal free-delivery rollout under the current cost structure.
2. Test minimum-order-value requirements for free delivery.
3. Investigate rider and night-store operating costs.
4. Explore targeted customer incentives.
5. Run further controlled experiments before scaling.

## Project Deliverables

- Interactive Streamlit dashboard.
- Data cleaning and analysis scripts.
- Answers to 12 business questions.
- Contribution-margin and experiment analysis.
- CFO memo containing business findings and recommendations.

## Dataset

**Dataset:** Zippto Night Owl Dataset v1.1  
**Challenge:** India AI Open, Round 2 — Data Analyst (Build).

The dataset contains approximately 340,000 raw order rows across 16 weeks, along with customer, store, rider, experiment assignment, and cost information.

The original dataset and generated CSV outputs are not included in this GitHub repository. They must be obtained separately and placed in the corresponding `data/raw/` and `outputs/` directories before running the dashboard.

Please follow the dataset access and usage conditions provided by the challenge organizers.

---

**Project:** Zippto Night Owl  
**Focus:** Data Analytics | Business Intelligence | Experiment Analysis | Profitability Analysis