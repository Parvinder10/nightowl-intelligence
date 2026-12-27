# Data Dictionary — Zippto Night Owl Dataset & NightOwl Analytical Schema

Every column below was directly inspected from the raw files in `data/raw/unpacked/` and transformed in `analytics/cleaning.py` and `sql/cleaning.sql`.

---

## 1. Raw Source Tables

### 1.1 `orders.csv` (`340,249` raw rows, `15` columns)
| Column | Raw Type | Nulls (Raw) | Description & Observed Domain |
|---|---|---:|---|
| `order_id` | string | 0 | Primary candidate key (`O0000001`–`O0340xxx`, `T...` for test rows, `-R` suffix for `10,128` refund rows). `336,547` unique values (`3,702` duplicates). |
| `customer_id` | string | 0 | FK to `customers.csv` (`C000000`–`C041999`), or `C_TEST_QA` (`917` test rows). |
| `store_id` | string | 0 | FK to `stores.csv` (`SBEN00`–`SHYD06`). `0` missing FKs. |
| `rider_id` | string | 0 | FK to `riders.csv` (`RBEN000`–`RHYD059`). `0` missing FKs. |
| `city` | string | 0 | `13` raw spelling/whitespace variants mapping cleanly to 4 canonical cities (`Bengaluru`, `Mumbai`, `Gurugram`, `Hyderabad`). |
| `created_at` | string | 0 | Mixed timezone string: `102,224` UTC ISO-8601 (`YYYY-MM-DDTHH:MM:SSZ`) from `legacy_pos`; `238,025` naive IST (`YYYY-MM-DD HH:MM:SS`) from `app`. |
| `source_system` | string | 0 | `app` (`238,025` rows) or `legacy_pos` (`102,224` rows). |
| `status` | string | 0 | `DELIVERED` (`321,328`), `REFUNDED` (`10,128`), `CANCELLED` (`8,793`). |
| `gmv` | float | 0 | Gross Merchandise Value (INR). Positive on `DELIVERED`/`CANCELLED` (range ₹1.00–₹4,088.40); negative on `REFUNDED` (range -₹3,166.67 to negative partial values). |
| `discount` | float | 0 | Promo discount in INR (`>= 0`). Non-zero on `SAVE15` / `NIGHT15` orders (up to ₹75 cap). `0.0` on all `REFUNDED` rows. |
| `delivery_fee` | float | 0 | Delivery fee charged in INR: `₹15.0` (Day), `₹25.0` (Night `control`), `₹0.0` (Night `free_delivery`), `0.0` on all `REFUNDED` rows. |
| `promo_code` | string | 280,899 | `SAVE15` (`53,726`), `NIGHT15` (`5,624`), or null/empty (`280,899` — genuine no-promo orders). |
| `promised_minutes` | int | 0 | Promised SLA minutes: `10` (Day) or `15` (Night). |
| `delivered_minutes` | float | 18,921 | Actual delivery duration in minutes (`4.0`–`27.0` on `DELIVERED` rows). Null on all `REFUNDED` (`10,128`) and `CANCELLED` (`8,793`) rows (`18,921` total). |
| `is_test` | bool | 0 | `True` on `917` QA test rows (`900` unique `T...` orders); `False` on `339,332` production rows. |

### 1.2 Dimension & Reference Tables
- **`customers.csv`** (`42,000` rows, `3` cols, `0` nulls): `customer_id` (PK), `city`, `signup_date` (`2025-06-30` to `2026-08-03`).
- **`experiment_assignment.csv`** (`42,000` rows, `3` cols, `0` nulls): `customer_id` (PK, 1:1 with `customers.csv`), `experiment_group` (`free_delivery`: `21,098`; `control`: `20,902`), `assigned_at` (`2026-09-28`).
- **`stores.csv`** (`28` rows, `3` cols, `0` nulls): `store_id` (PK), `city` (`7` stores/city), `night_enabled` (`True`: `16` stores / 4 per city; `False`: `12` stores / 3 per city).
- **`riders.csv`** (`240` rows, `2` cols, `0` nulls): `rider_id` (PK), `city` (`60` riders/city).
- **`cost_rider_by_hour.csv`** (`24` rows, `2` cols, `0` nulls): `hour` (`0`–`23`), `rider_cost_per_order` (`₹58.0` for hours `0–3`; `₹42.0` for hours `4, 5, 22, 23`; `₹34.0` for hours `6–21`).
- **`cost_sheet.json`**: `gross_margin_on_goods = 0.22`, `packaging_cost_per_order = 7.0`, `night_store_cost_per_store_per_night_inr = 2300.0`.

---

## 2. Cleaned & Enriched Analytical Schema (`orders_delivered_enriched`)

Grain: **1 row per unique cleaned non-test `DELIVERED` order** (`316,981` rows across Weeks 1–16; `173,726` post-launch).

| Derived Column | Definition / Formula |
|---|---|
| `created_at_ist` | Timestamp normalized to naive IST (`UTC + 05:30` if `is_raw_utc`, unchanged if `app`). |
| `is_raw_utc` | Boolean indicating raw timestamp ended in `'Z'` (`source_system == 'legacy_pos'`). |
| `city` | Canonical city (`Bengaluru`, `Mumbai`, `Gurugram`, `Hyderabad`). |
| `order_date_ist` | Calendar date in IST (`2026-08-03` to `2026-11-22`). |
| `order_hour_ist` | Integer IST hour (`0`–`23`). |
| `week_number` | Integer `1`–`16` relative to `2026-08-03` (`W9–W16` = post-launch). |
| `is_night` / `daypart` | `True` (`Night`) if `0 <= order_hour_ist < 4`; else `False` (`Day`). |
| `is_post_launch` | `True` if `created_at_ist >= 2026-09-28 00:00:00` IST. |
| `is_on_time` | `delivered_minutes <= promised_minutes`. |
| `refunded_gmv` | `ABS(gmv)` of linked `REFUNDED` (`Oxxxxxx-R`) row (`0.0` if unrefunded). |
| `net_gmv` | `gmv - refunded_gmv`. |
| `rider_cost_inr` | Joined from `cost_rider_by_hour.csv` on `order_hour_ist`. |
| `packaging_cost_inr` | Loaded from `cost_sheet.json` (`₹7.00`). |
| `net_revenue_method_a` | `0.22 * (net_gmv - discount) + delivery_fee` (Primary cost-sheet accounting). |
| `net_revenue_method_b` | `0.22 * (gmv - discount) + delivery_fee - refunded_gmv` (100% shrinkage sensitivity). |
| `variable_cm_method_a` | `net_revenue_method_a - rider_cost_inr - packaging_cost_inr`. |

## 3. Store-Night Cost Spine (`post_launch_store_nights`)

Grain: **1 row per `(night_enabled store, post-launch calendar night)`** (`16 stores × 56 nights = 896 rows`), generated via `CROSS JOIN` so zero-order store-nights always carry `night_store_cost_inr = ₹2,300.00`.
