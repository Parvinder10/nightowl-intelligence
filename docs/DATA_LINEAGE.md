# Data Lineage — End-to-End Traceability

```
data/raw/unpacked/
  ├── orders.csv (340,249 rows)
  ├── customers.csv (42,000 rows)
  ├── experiment_assignment.csv (42,000 rows)
  ├── stores.csv (28 rows)
  ├── riders.csv (240 rows)
  ├── cost_rider_by_hour.csv (24 rows)
  └── cost_sheet.json
          │
          ▼  [analytics/cleaning.py + sql/cleaning.sql]
   1. Parse & classify timestamps (102,224 'Z' UTC -> +05:30 IST; 238,025 native IST)
   2. Canonicalize 13 raw city spellings -> 4 cities
   3. Verify zero true conflicts across 3,702 duplicate order_ids -> deduplicate -> 336,547 rows
   4. Remove 900 unique QA test orders (is_test=True, C_TEST_QA) -> 335,647 non-test rows
   5. Separate 8,661 CANCELLED rows -> orders_cancelled.parquet (operational diagnostics)
   6. Link 10,005 REFUNDED (-R) rows 1:1 to parent DELIVERED order_ids
   7. Join stores, customers, experiment_assignment, cost_rider_by_hour, cost_sheet.json
          │
          ├──► data/processed/orders_cleaned.parquet (316,981 DELIVERED orders, 16 weeks)
          ├──► data/processed/orders_cancelled.parquet (8,661 CANCELLED orders)
          ├──► data/processed/cleaning_audit.json
          └──► data/processed/nightowl.duckdb (tables + views via sql/*.sql)
                    │
                    ├──► analytics/metrics.py (Q1-Q5, Q8-Q11, trends, hourly, DOW)
                    ├──► analytics/profitability.py + sql/profitability.sql (Q6, Q7, 896 store-night spine)
                    ├──► analytics/experimentation.py + sql/experiment.sql (Q12 ITT across 42,000 users)
                    ├──► analytics/segmentation.py (customer frequency, cohorts, observational comparisons)
                    ├──► analytics/scenarios.py (What-If simulation & break-even engine)
                    ├──► analytics/validation.py (8 automated conservation & SQL-parity checks)
                    └──► data/exports/*.json & *.csv
                              │
                              ├──► app/ (8-page Streamlit NightOwl Intelligence SaaS UI)
                              └──► ai/ (Tool-grounded CFO Copilot + 36-question Evaluation)
```
