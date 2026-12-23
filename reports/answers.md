
# Zippto Night Owl – Business Analysis Answers

## Analysis definitions

- Night orders: Orders placed from 00:00 to 03:59 IST.
- Day orders: All other hours.
- Launch date: 28 September 2026.
- Analysis period: From launch date onwards, unless stated otherwise.
- Order metrics use cleaned, delivered orders.
- Refund calculations match refund records to their original orders using order IDs and classify them using the original order timestamp.
- Monetary values are in INR (₹).

---

## Q1. How many delivered orders remain after cleaning?

**Answer: 316,981 delivered orders.**

The raw dataset contained 340,249 rows. Cleaning included timestamp standardisation, city-name standardisation, duplicate removal, and test-order removal.

The cleaned delivered-order dataset contains 316,981 records.

**Method:** Count the rows in `outputs/cleaned_orders.csv`.

---

## Q2. What is net GMV by city since launch? Rank the cities.

| Rank | City      | Net GMV        |
|  --  |  ---      |  ---           |
|  1   | Bengaluru | ₹32,119,888.75 |
|  2   | Mumbai    | ₹29,161,024.59 |
|  3   | Gurugram  | ₹17,013,914.02 |
|  4   | Hyderabad | ₹16,812,980.89 |

**Answer:** Bengaluru has the highest net GMV, followed by Mumbai, Gurugram, and Hyderabad.

**Method:** Sum signed GMV for delivered and refunded records since launch, grouped by standardised city. Refund GMV is negative and therefore reduces net GMV.

---

## Q3. What share of delivered orders since launch were night orders?

- Total delivered orders: 173,726
- Night orders: 29,343
- Day orders: 144,383
- Night order share: **16.89%**

**Answer:** 16.89% of delivered orders since launch were placed during the night window.

**Method:** Night delivered orders divided by total delivered orders since launch, multiplied by 100.

---

## Q4. What is the average order value (AOV) for night and day orders?

| Period | AOV     |
|  ---   | ---     |
| Day    | ₹575.30 |
| Night  | ₹475.08 |

**Answer:** Night AOV is ₹100.22 lower than day AOV.

**Method:** Average GMV per delivered order, grouped by night/day period.

---

## Q5. What percentage of orders were delivered on time?

| Period | On-time delivery |
| ---    |  ---             |
| Day    | 66.58%           |
| Night  | 80.31%           |

**Answer:** Night orders have a higher on-time delivery rate than day orders.

**Method:** An order is considered on time when delivered minutes are less than or equal to promised minutes.

---

## Q6. What is the contribution margin per order for night and day orders?

| Period | Contribution margin per order |
| ---    |  ---                          | 
| Day    | +₹97.17                       |
| Night  | -₹21.52                       |

**Answer:** Day orders are contribution-positive, while night orders lose ₹21.52 per order on average.

**Method:**

Net revenue:

`0.22 × (GMV - Discount) + Delivery Fee`

Contribution margin:

`Net Revenue - Rider Cost - Packaging Cost - Allocated Night Store Cost`

Cost assumptions:
- Gross margin on goods: 22%.
- Packaging: ₹7 per order.
- Rider cost: Based on order hour.
- Night store cost: ₹2,300 per night-enabled store per night.

Night-store costs are allocated equally across orders within each store-night.

There are 16 night-enabled stores and 896 eligible store-nights. All 896 had orders, so no zero-order store-night cost remained unallocated.

---

## Q7. Which city has the most negative night contribution margin per order?

| City      | Night contribution margin per order |
|  ---      |  ---                                |
| Hyderabad | -₹52.14                             |
| Gurugram  | -₹50.65                             |
| Mumbai    | -₹9.41                              |
| Bengaluru | -₹1.77                              |

**Answer:** Hyderabad has the most negative night contribution margin at -₹52.14 per order.

**Method:** Average night contribution margin grouped by city.

---

## Q8. What percentage of night customers placed at least two night orders?

- Customers with at least one night order: 8,968
- Customers with two or more night orders: 7,687
- Night repeat rate: **85.72%**

**Answer:** 85.72% of customers who placed at least one night order placed at least two night orders.

**Method:** Customers with two or more night orders divided by customers with at least one night order, multiplied by 100.

---

## Q9. What is the refund rate for night and day orders?

| Period | Refunded GMV  | Delivered GMV  | Refund rate |
| ---    |  ---          |  ---           |  ---        |   
| Day    | ₹1,503,782.75 | ₹83,063,651.18 | 1.81%       |
| Night  | ₹378,998.28   | ₹13,940,154.26 | 2.72%       |

**Answer:** Night orders have a higher refund rate of 2.72%, compared with 1.81% for day orders.

**Method:**

`Refund Rate = Absolute Refunded GMV / Delivered GMV × 100`

Refund records were matched to original orders by removing the `-R` suffix from refund order IDs. The original order's IST timestamp was used to determine whether the order belonged to the night or day period.

All 10,005 refund records matched an original order.

---

## Q10. How many duplicate order rows were removed?

- Exact duplicate rows removed: 1,133
- Additional repeated order-ID rows removed: 2,569
- Total duplicate rows removed: **3,702**

**Answer:** 3,702 duplicate rows were removed.

**Method:** Exact duplicate rows were removed first. Remaining repeated order IDs were investigated. The repeated records had matching business fields, with no conflicting statuses, and one record was retained per order ID.

---

## Q11. How many raw order rows had UTC timestamps?

**Answer: 102,224 rows.**

- UTC timestamp rows: 102,224
- IST timestamp rows: 238,025

**Method:** Timestamp formats and source systems were investigated. UTC timestamps were converted to Asia/Kolkata time, while existing IST timestamps were retained.

---

## Q12. What was the effect of free delivery on night orders per assigned user?

| Metric                         | Control | Free delivery |
| ----                           | ---     |  ---          |
| Assigned users                 | 20,902  | 21,098        |
| Night orders                   | 13,589  | 15,754        |
| Night orders per assigned user | 0.6501  | 0.7467        |
| Night conversion               | 21.18%  | 21.53%        |
| Night AOV                      | ₹474.54 | ₹475.54       |

**Order-frequency difference:** 0.09658 additional night orders per assigned user.

**Percentage lift:** 14.86%.

**Statistical test:** Welch's two-sample t-test.

- p-value: 1.66 × 10⁻¹⁰
- 95% confidence interval for the difference: approximately 0.06696 to 0.12619 orders per assigned user.

**Answer:** Free delivery increased average night-order frequency by approximately 14.86%. The difference was statistically significant.

However, conversion increased by only 0.35 percentage points, and the earlier conversion test was not statistically significant (p = 0.377).

**Contribution margin comparison:**

| Metric                       | Control | Free delivery |
|  ---                         |  ---    |  ---          |
| Margin per night order       | -₹8.31  | -₹32.91       |
| Margin per assigned customer | -₹5.41  | -₹24.58       |

The free-delivery group had:

- ₹24.60 lower contribution margin per night order.
- ₹19.17 lower average contribution margin per assigned customer.

**Business interpretation:** Free delivery increased order frequency but worsened unit economics. The company should not expand the offer across all night customers without improving contribution margin.

---

## Overall business conclusion

Night operations show strong repeat behaviour and better on-time delivery, but weaker AOV, higher refund rates, and negative contribution margins.

The free-delivery experiment increased order frequency, but the treatment group had lower contribution margins both per order and per assigned customer.

Recommended actions:

1. Investigate high night operating costs, particularly in Hyderabad and Gurugram.
2. Test minimum order values for free delivery.
3. Consider targeted offers instead of offering free delivery to every customer.
4. Investigate the higher night refund rate.
5. Run another controlled experiment to determine whether the frequency lift continues over time.

## Analysis files

- Data cleaning: `notebooks/05_clean_data.py`
- Business questions 2 and 3: `notebooks/08_questions_02_03.py`
- Business questions 4, 5 and 9: `notebooks/09_questions_04_05_09.py`
- Contribution margin: `notebooks/12_contribution_margin.py`
- Repeat rate: `notebooks/13_question_08_repeat_rate.py`
- Experiment analysis: `notebooks/15_experiment_investigation.py` through `notebooks/22_experiment_summary.py`
- Dashboard: `dashboard/app.py`
