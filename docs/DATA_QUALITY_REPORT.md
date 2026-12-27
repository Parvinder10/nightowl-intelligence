# Data Quality Report — Zippto Night Owl Forensics

**Audit Source:** `analytics/cleaning.py`, `analytics/validation.py`, `data/processed/cleaning_audit.json`  
**Status:** **8 / 8 Automated Reconciliation & Parity Checks PASS**

---

## 1. Record Accounting & Cleaning Funnel

| Pipeline Stage | Row Count | Delta / Excluded | Notes |
|---|---:|---:|---|
| Raw `orders.csv` rows | **340,249** | — | 16 weeks (`2026-08-03` to `2026-11-22` IST; refund rows up to `2026-11-23 05:03:47` IST) |
| Duplicate `order_id` rows removed (**Q10**) | 336,547 | **-3,702** | `1,133` exact duplicates + `2,569` formatting/city-normalized equivalents (`0` true conflicts) |
| QA test orders removed (`is_test = True`) | 335,647 | -900 | `917` raw rows (`17` duplicates + `900` unique `T...` orders, `customer_id = C_TEST_QA`) |
| Cancelled orders excluded from delivered KPIs | 326,986 | -8,661 | Preserved in `orders_cancelled.parquet` for cancellation-rate diagnostics (`4.10%` Night vs `2.49%` Day) |
| Refund rows (`-R`) linked 1:1 to parent orders | 316,981 | -10,005 | All `10,005` unique `-R` rows mapped cleanly to `DELIVERED` parent orders (`0` orphans) |
| Invalid `DELIVERED` rows excluded | 316,981 | **0** | Zero missing `delivered_minutes`, zero `gmv <= 0`, zero negative discounts/fees |
| **Final Cleaned Delivered Orders (16W — Q1)** | **316,981** | — | `143,255` Pre-Launch (W1–W8) + `173,726` Post-Launch (W9–W16: `29,343` Night / `144,383` Day) |

---

## 2. Anomaly Deep-Dive

### 2.1 Duplicate Taxonomy (`3,702` Removed Rows)
- Every duplicated `order_id` appears exactly twice (`max = 2`).
- Differing raw column breakdown across duplicate pairs:
  - `()` (exact byte-for-byte duplicate): **1,133** pairs
  - `('city',)` (city spelling mismatch only, e.g., `Bangalore` vs `Bengaluru`): **1,022** pairs
  - `('created_at', 'source_system')` (UTC `legacy_pos` vs IST `app` copy of same order): **775** pairs
  - `('city', 'created_at', 'source_system')`: **772** pairs
- After normalizing `city` and converting `legacy_pos` UTC timestamps to IST, **0 true financial or status conflicts exist** (`3,702 / 3,702` pairs are identical business records).
- By `(is_test, status)`: `3,461` non-test `DELIVERED`, `123` non-test `REFUNDED`, `101` non-test `CANCELLED`, `16` test `DELIVERED`, `1` test `CANCELLED` (`3,685` non-test + `17` test = `3,702`).

### 2.2 Mixed UTC & IST Timestamps (`102,224` Raw UTC Rows — Q11)
- **102,224** raw rows carry `source_system = legacy_pos` and ISO-8601 UTC suffix `'Z'` (`YYYY-MM-DDTHH:MM:SSZ`).
- **238,025** raw rows carry `source_system = app` and local IST (`YYYY-MM-DD HH:MM:SS`).
- **Empirical Verification:** Comparing hourly volume shares after converting `legacy_pos` by `+05:30` confirms `0.00%` orders during `04:00–05:59` IST across **both** systems (`app` and `legacy_pos`), and identical peak/trough shapes (`00:00`: `3.85%` vs `3.93%`; `19:00`: `8.27%` vs `8.29%`). Leaving `legacy_pos` in raw UTC falsely shows `4.14%` and `4.98%` volume at `04:00` and `05:00` and `0.00%` at `23:00`.

### 2.3 Refund `+6.0 Hour` Timestamp Shift (Critical Discovery)
- Every `REFUNDED` row (`Oxxxxxx-R`) has `created_at` stamped **exactly `+6.0 hours`** after its parent order (`min = 6.0h`, `max = 6.0h`), `discount = 0.0`, `delivery_fee = 0.0`, and partial/full negative `gmv` (`20%`–`100%` of parent GMV).
- Consequence if NOT linked back by parent `order_id`:
  - **2,946** evening day-order refunds (`18:00–21:59` + 6h = `00:00–03:59`) falsely appear inside night hours (including `640` post-launch refunds at `night_enabled = False` stores!).
  - **1,357** night-order refunds (`00:00–03:59` + 6h = `06:00–09:59`) falsely appear inside day hours.
  - **33** pre-launch evening refunds (`2026-09-27 18:00–23:59`) cross midnight into `2026-09-28`.
- **Resolution:** All `10,005` unique `-R` rows are linked 1:1 to their parent `DELIVERED` order so refunds are attributed to the true daypart, city, store, and launch period of the underlying order.

### 2.4 City Spelling Normalization (`13` Variants -> `4` Cities)
- **Bengaluru:** `Bengaluru` (80,300), `bengaluru ` (11,624), `Bangalore` (11,578), `BLR` (11,501)
- **Mumbai:** `Mumbai` (72,839), `Bombay` (15,687), `mumbai` (15,577)
- **Gurugram:** `Gurugram` (42,640), `Gurgaon` (9,228), `gurugram` (9,088)
- **Hyderabad:** `Hyderabad` (42,111), `hyderabad ` (9,041), `Hyd` (9,035)

### 2.5 Missingness & Test Records
- `delivered_minutes` is null on **18,921** raw rows (`10,128` `REFUNDED` + `8,793` `CANCELLED`), and 100% populated (`4.0`–`27.0` min) on `DELIVERED` rows.
- `promo_code` is blank/null on **280,899** rows (genuine non-promo orders, not missing data).
- All `171` raw rows with `discount > gmv` (`gmv = 1.0`, `discount` up to `75.0`) belong exclusively to `is_test = True` (`C_TEST_QA`). Zero non-test orders exhibit `discount > gmv` or missing foreign keys.

---

## 3. Automated Validation Suite Results (`8/8 PASS`)

1. `Raw-to-Cleaned Row Conservation`: `336,547 == 900 + 8,661 + 10,005 + 0 + 316,981` (**PASS**)
2. `Zero True Duplicate Conflicts`: `0` (**PASS**)
3. `Foreign Key Completeness`: `0` missing customer, store, or rider FKs on non-test rows (**PASS**)
4. `Experiment Assignment Uniqueness`: `42,000` unique users, `0` missing assignments (**PASS**)
5. `Night Operational Boundary Integrity`: `0` pre-launch night orders, `0` disabled-store night orders (**PASS**)
6. `Refund 1:1 Linkage & Conservation`: `₹3,374,553.45` total raw unique refunds `== ₹3,374,553.45` attributed (**PASS**)
7. `Night Store-Night Spine Coverage`: `896` store-nights (`16` night stores × `56` nights = `₹2,060,800.00`) (**PASS**)
8. `Python vs DuckDB SQL Parity`: exact match across all 12 challenge metrics (**PASS**)
