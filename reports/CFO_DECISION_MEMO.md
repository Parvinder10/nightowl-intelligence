# Executive Report & CFO Decision Memorandum — Zippto Night Operations

**Prepared by:** Parvinder Kaur  
**Period Reviewed:** 16 Weeks (`2026-08-03` to `2026-11-22` IST); Night Operations Launch (`2026-09-28` to `2026-11-22` IST)  
**Scope:** `316,981` cleaned delivered orders (`173,726` post-launch: `29,343` Night, `144,383` Day) across `42,000` customers and `28` dark stores (`16` night-enabled).

*(Print/PDF edition with visual charts: [NightOwl_Intelligence_CFO_Report.pdf](NightOwl_Intelligence_CFO_Report.pdf))*

---

## 1. Executive Summary

Zippto's midnight-to-4 AM service (`16.89%` of post-launch volume) currently loses **`-₹24.36` per order (`-₹714,893.05` over 8 weeks)** under standard cost-sheet accounting, or `-₹34.44/order` (`-₹1,010,511.71`) if 100% of refunded GMV is treated as unrecovered spoilage. Over the same period, daytime deliveries earn **`+₹94.88` per order (`+₹13,699,481.55`)**.

The numbers support **targeted restructuring rather than a full shutdown or continued blanket subsidies**:
1. **Night baskets generate healthy unit contribution before fixed dark-store rent (`+₹45.87/order` blended; `+₹59.13/order` when the ₹25 delivery fee is collected).** Current losses are concentrated in low-density Tier-2 dark stores (**Hyderabad `-₹54.67/ord`**, **Gurugram `-₹53.49/ord`**) where `₹2,300/store-night` fixed overhead averages ~`₹100` per order, worsened by waiving delivery fees.
2. **The free-delivery experiment lifted volume (`+14.85%`) at the expense of contribution margin (`-₹261,129.63`).** Across all `42,000` randomized users, waiving the ₹25 fee barely moved customer trial (`21.53%` vs `21.18%`, `p = 0.376`), produced **zero spillover into daytime ordering** (`p = 0.275`), and could not prevent total night volume from drifting **`-10.3%`** lower between Week 9 (`3,946`) and Week 16 (`3,538`).

**Recommended Direction:** Withdraw the blanket ₹25 free-delivery subsidy immediately, retain night service in **Bengaluru (`45.0` orders/store-night)** and **Mumbai (`40.1` orders/store-night)** on paid delivery, and consolidate **Hyderabad (`22.6`)** and **Gurugram (`23.4`)** from 4 stores per city into 2 night-hub locations (or pause night hours where coverage radius prevents viable throughput).

---

## 2. Data Hygiene & Forensic Audit

From `340,249` raw order rows:
- **Timezone Normalization (`Q11`):** `102,224` legacy POS rows recorded timestamps in UTC (`'Z'`) while `238,025` app rows used local IST. Shifting legacy POS records `+05:30` to IST aligned the `04:00–06:00 IST` closure window cleanly across both systems.
- **Duplicate Reconciliation (`Q10`):** Removed **`3,702` duplicate rows** (`1,133` exact duplicates + `2,569` city-spelling or UTC/IST formatting equivalents, with `0` true monetary conflicts).
- **Exclusions:** Excluded `900` internal QA test orders (`is_test = True`) and separated `8,661` cancelled orders (`4.10%` night cancellation rate vs `2.49%` day post-launch).
- **Refund Attribution:** Every `-R` refund row carried a timestamp stamped exactly `+6.0` hours after its parent order (`2,946` daytime evening refunds landed inside `00:00–03:59`; `1,357` night refunds fell into morning hours). Linking all `10,005` refund rows 1:1 back to parent `order_id`s removed cross-daypart distortion.
- **Clean Analytical Population (`Q1`):** **`316,981` delivered orders**.

---

## 3. All 12 Core Business Answers

| # | Business Question | Verified Finding | SQL Query |
|---:|---|---|---|
| **Q1** | Delivered orders after cleaning (16 weeks) | **`316,981`** (`143,255` pre-launch + `173,726` post-launch) | `sql/kpis.sql` |
| **Q2** | Net GMV by city since launch (ranked) | **1. Bengaluru:** `₹32,123,771.74` · **2. Mumbai:** `₹29,164,027.49` · **3. Gurugram:** `₹17,017,372.66` · **4. Hyderabad:** `₹16,815,852.52` | `sql/kpis.sql` |
| **Q3** | Night order share since launch | **`16.89%`** (`29,343 / 173,726`) | `sql/kpis.sql` |
| **Q4** | Average Order Value (Night vs Day) | **Night:** `₹475.08` · **Day:** `₹575.30` (`-₹100.22`) | `sql/kpis.sql` |
| **Q5** | On-time % (Night vs Day) | **Night:** `80.31%` (15m SLA) · **Day:** `66.58%` (10m SLA) · **`+13.73 pp`** | `sql/kpis.sql` |
| **Q6** | Contribution margin per order | **Primary:** Night **`-₹24.36`** vs Day **`+₹94.88`** · *(Spoilage sensitivity: `-₹34.44` vs `+₹86.76`)* | `sql/profitability.sql` |
| **Q7** | Most negative night CM/order city | **Hyderabad** (`-₹54.67`/ord primary; `-₹63.64`/ord spoilage sensitivity) | `sql/profitability.sql` |
| **Q8** | Night repeat rate since launch | **`85.72%`** (`7,687 / 8,968` night buyers) | `sql/kpis.sql` |
| **Q9** | Refund rate (Night vs Day) | **Night:** `2.72%` (`₹378,998.28 / ₹13,940,154.26`) · **Day:** `1.81%` (`₹1,503,782.75 / ₹83,063,651.18`) | `sql/kpis.sql` |
| **Q10** | Duplicate order rows removed | **`3,702`** (`3,685` non-test + `17` test) | `sql/kpis.sql` |
| **Q11** | Raw rows stamped in UTC | **`102,224`** (`100%` `legacy_pos`) | `sql/kpis.sql` |
| **Q12** | Experiment ITT lift (Night orders/user) | **Free Delivery:** `0.7467` (`15,754 / 21,098`) · **Control:** `0.6501` (`13,589 / 20,902`) · **Lift:** `+0.0966` (`+14.85%`, `p = 1.66e-10`) | `sql/experiment.sql` |

---

## 4. Night vs Day Economics & City Breakdown

| Line Item (Since Launch W9–W16) | Night (00–04 IST) | Per Night Order | Day (04–24 IST) | Per Day Order | Gap |
|---|---:|---:|---:|---:|---:|
| Delivered Orders | `29,343` | — | `144,383` | — | — |
| Gross GMV | `₹13,940,154.26` | `₹475.08` | `₹83,063,651.18` | `₹575.30` | `-₹100.22` |
| Refunded GMV | `₹378,998.28` | `₹12.92` (`2.72%`) | `₹1,503,782.75` | `₹10.42` (`1.81%`) | `+₹2.50` |
| Discounts | `₹318,078.94` | `₹10.84` | `₹1,693,106.82` | `₹11.73` | `-₹0.89` |
| Delivery Fees Collected | `₹339,725.00` | `₹11.58` | `₹2,165,745.00` | `₹15.00` | `-₹3.42` |
| **Net Revenue (Primary)** | `₹3,253,201.95` | `₹110.87` | `₹19,736,432.55` | `₹136.69` | **`-₹25.82`** |
| Rider Payout + Packaging (`₹7`) | `-₹1,907,295.00` | `-₹65.00` | `-₹6,036,951.00` | `-₹41.81` | `-₹23.19` |
| **Variable CM (Pre-Fixed)** | **`+₹1,345,906.95`** | **`+₹45.87`** | **`+₹13,699,481.55`** | **`+₹94.88`** | `-₹49.01` |
| Fixed Night Store Cost (`896` Store-Nights) | `-₹2,060,800.00` | `-₹70.23` | `₹0.00` | `₹0.00` | `-₹70.23` |
| **Contribution Margin (Primary)** | **`-₹714,893.05`** | **`-₹24.36`** | **`+₹13,699,481.55`** | **`+₹94.88`** | **`-₹119.24`** |
| *Sensitivity: Full Refund Loss* | *`-₹1,010,511.71`* | *`-₹34.44`* | *`+₹12,526,531.01`* | *`+₹86.76`* | *`-₹121.20`* |

| City | Night Orders | Orders / Night | Night AOV | Store / Ord | Var CM / Ord | **CM / Ord** | **8W Night CM** | Break-Even / Night |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Hyderabad** | `5,061` | `22.6` | `₹478.21` | `₹101.80` | `+₹47.12` | **`-₹54.67`** | `-₹276,700.42` | `48.8` |
| **Gurugram** | `5,239` | `23.4` | `₹471.39` | `₹98.34` | `+₹44.85` | **`-₹53.49`** | `-₹280,221.90` | `51.3` |
| **Mumbai** | `8,973` | `40.1` | `₹472.94` | `₹57.42` | `+₹45.08` | **`-₹12.34`** | `-₹110,717.87` | `51.0` |
| **Bengaluru** | `10,070` | `45.0` | `₹477.32` | `₹51.16` | `+₹46.47` | **`-₹4.69`** | `-₹47,252.86` | `49.5` |

All `16` night stores recorded between `10` and `66` orders across all `56` nights (`0` zero-order store-nights). Demand is heavily front-loaded: `71.9%` of orders arrive between `00:00` and `01:59 IST`, while `03:00–03:59 IST` accounts for just `10.1%`.

---

## 5. Free-Delivery Experiment, Customer Cohorts & What-If Scenarios

- **Experiment Integrity:** `42,000` users randomized cleanly (`21,098` free delivery vs `20,902` control; pre-launch orders/user `3.4076` vs `3.4141`, `p = 0.826`).
- **Financial Verdict:** Waiving the ₹25 delivery fee increased repeat purchasing among active night buyers (`3.47` vs `3.07` orders/buyer) rather than bringing in new buyers (`21.53%` vs `21.18%`, `p = 0.376`). Giving away `₹393,850` across all `15,754` treatment orders lowered variable margin per user from **`₹38.44`** (`₹803,518.29` total) to **`₹25.71`** (`₹542,388.66` total).
- **Customer Cohorts:** Out of `42,000` users, `8,968` (`21.35%`) placed at least one night order (`85.72%` repeated within 8 weeks). Daytime order volume is virtually identical between night buyers (`3.439`) and day-only customers (`3.437`), showing night serves a distinct late-hour occasion rather than expanding daytime engagement.

| Hypothetical What-If Scenario *(Assumptions Only)* | Scope | 8W Projected CM | CM / Order | Break-Even / Night |
|---|---|---:|---:|---:|
| **Observed Baseline (8 Weeks)** | 4 Cities, 4 hubs/city | `-₹714,893` | `-₹24.36` | `50.1` |
| **End Free Delivery (Restore ₹25 Fee, -7% Vol)** | 4 Cities, 4 hubs/city | `-₹442,826` | `-₹16.23` | `38.8` |
| **City-Selective: Focus BEN + MUM (3 hubs/city, ₹25 Fee)** | BEN + MUM | **`+₹276,755`** | **`+₹15.63`** | `38.8` |
| **Optimistic: ₹29 Fee + 2 hubs/city + 10% Higher AOV** | 4 Cities, 2 hubs/city | `+₹1,010,653` | `+₹36.26` | `31.4` |
| **Downside: Rider Pay +15%, Volume -10% (Subsidy Kept)** | 4 Cities, 4 hubs/city | `-₹1,079,239` | `-₹40.87` | `61.9` |

---

## 6. 90-Day Action Plan & Uncertainties

- **Days 1–30:** Withdraw the blanket ₹25 delivery-fee waiver across all cities; retain Bengaluru & Mumbai on paid delivery; test a minimum-order free-delivery threshold (e.g., `₹599+`) to grow AOV rather than subsidizing small baskets.
- **Days 31–60:** Consolidate Hyderabad & Gurugram night service from 4 stores per city into 2 central night-hub stores (or pause); run a controlled pilot closing the `03:00–04:00 IST` slot (`10.1%` of orders); audit late-night picking accuracy to bring the `2.72%` refund rate and `4.10%` cancellation rate closer to daytime benchmarks (`1.81%` and `2.49%`).
- **Days 61–90:** Re-evaluate 16-week customer cohorts once subsidies are removed; expand night store count only in micro-markets sustaining `>= 40` orders/night at positive unit margin.
- **Remaining Uncertainties:** Flat `₹2,300/night` store cost lacks hourly staffing splits, pricing elasticity above `₹25` requires field testing, and 8 weeks of post-launch history is too short to infer durable multi-quarter retention.
