# Executive Report & CFO Decision Memo — Zippto Night Owl Operations

**Prepared by:** NightOwl Intelligence Decision Team  
**Period Analyzed:** 16 Weeks (`2026-08-03` to `2026-11-22` IST); Night Launch Weeks 9–16 (`2026-09-28` to `2026-11-22` IST)  
**Population:** `316,981` cleaned delivered orders (`173,726` post-launch: `29,343` Night, `144,383` Day) across `42,000` customers and `28` dark stores (`16` night-enabled).

---

## 1. Executive Summary

Zippto's midnight-to-4 AM delivery service (**16.89%** of post-launch orders) is currently **burning cash at `-₹24.36` per night order (`-₹714,893.05` over 8 weeks)** under primary cost-sheet accounting (Method A; `-₹34.44/order` or `-₹1,010,511.71` under 100% refund-shrinkage sensitivity Method B), compared to **`+₹94.88` per Day order (`+₹13,699,481.55`)**.

However, **neither blanket continuation nor blanket shutdown is optimal.** Unit economics decomposition and the 42,000-user randomized free-delivery experiment prove two critical structural truths:
1. **Night orders are contribution-positive BEFORE fixed store overhead (`+₹45.87/order` blended; `+₹59.13/order` when the ₹25 delivery fee is paid).** Losses are driven by unabsorbed `₹2,300/store-night` fixed costs (`₹2,060,800` across `896` store-nights = `₹70.23/order`) in low-density cities (**Hyderabad `-₹54.67/ord`**, **Gurugram `-₹53.49/ord`**) and by the **margin-destroying free-delivery subsidy**.
2. **The Growth hypothesis is not supported by causal or time-series evidence.** While waiving the ₹25 delivery fee lifted night orders/user by **`+14.85%`** (`p = 1.66 × 10⁻¹⁰`), it **reduced total variable contribution margin by `₹261,129.63`** (`₹542,388.66` vs `₹803,518.29` in control), produced **zero statistically significant daytime order spillover** (`p = 0.275`), barely moved first-time night conversion (`21.53%` vs `21.18%`), and could not prevent weekly night orders from **declining `-10.3%`** from Week 9 (`3,946`) to Week 16 (`3,538`).

**Final CFO Recommendation:** **Targeted Restructuring ("Fix Pricing, Focus Cities, Consolidate Footprint")**
- **Action 1 (Immediate):** Discontinue the blanket ₹25 free-delivery waiver (`free_delivery` -> ₹25 fee).
- **Action 2 (Retain & Optimize Tier 1):** Continue night operations in **Bengaluru (`44.9` ord/store-night, `-₹4.69/ord` blended)** and **Mumbai (`40.1` ord/store-night, `-₹12.34/ord` blended)**, where ending the fee waiver pushes variable margin above the `38.8`-order break-even threshold.
- **Action 3 (Consolidate or Pause Tier 2):** Restructure **Hyderabad (`22.6` ord/store-night, `-₹54.67/ord`)** and **Gurugram (`23.4` ord/store-night, `-₹53.49/ord`)** by consolidating 4 night stores per city into 2 night-hub stores (or pausing 02:00–04:00 operations) rather than operating under-utilized dark stores.

---

## 2. Business Problem & Analytical Scope

Zippto operates 7 dark stores per city across Bengaluru, Mumbai, Gurugram, and Hyderabad (4 night-enabled per city since `2026-09-28 00:00 IST`). Leadership faces a strategic split:
- **CFO Concern:** Night operations carry higher rider payouts (`₹58` vs `₹34.81` day average), lower basket sizes (`₹475.08` vs `₹575.30`), higher refunds (`2.72%` vs `1.81%`), and fixed `₹2,300/store-night` operating costs.
- **Growth Hypothesis:** Night delivery drives high repeat behavior (`85.72%`) and free delivery unlocks habit formation and cross-daypart retention.

---

## 3. Data Cleaning & Forensic Audit Summary

From `340,249` raw `orders.csv` rows:
- **Duplicates Removed (`Q10`):** **`3,702` rows** (`1,133` exact duplicates + `2,569` city/UTC-normalized equivalents; `3,685` non-test + `17` test; **`0` true financial conflicts**).
- **UTC Timestamps (`Q11`):** **`102,224` raw rows** (`source_system = legacy_pos` ending `'Z'`) normalized `+05:30` to IST; `238,025` `app` rows kept in native IST.
- **Test Orders Excluded:** `900` unique `T...` orders (`customer_id = C_TEST_QA`).
- **Cancelled Orders Excluded:** `8,661` unique non-test orders (`4.10%` cancellation rate at night vs `2.49%` day post-launch).
- **Refund Linkage (`-R` rows):** All `10,005` unique refund adjustment rows were stamped `+6.0 hours` after their parent orders (`2,946` evening refunds landed in `00:00–03:59`; `1,357` night refunds landed in `06:00–09:59`). Linking 1:1 by parent `order_id` eliminated cross-daypart bias.
- **Final Validated Population (`Q1`):** **`316,981` cleaned delivered orders** (`8/8` validation & DuckDB SQL parity checks passed).

---

## 4. All 12 Mandatory Challenge Answers

| # | Challenge Question | Verified Answer | SQL Reference |
|---:|---|---|---|
| **Q1** | Delivered orders after cleaning (16 weeks) | **`316,981`** (`143,255` pre-launch + `173,726` post-launch) | `sql/kpis.sql::q1` |
| **Q2** | Net GMV by city since launch (ranked) | **1. Bengaluru:** `₹32,123,771.74` · **2. Mumbai:** `₹29,164,027.49` · **3. Gurugram:** `₹17,017,372.66` · **4. Hyderabad:** `₹16,815,852.52` | `sql/kpis.sql::q2` |
| **Q3** | Night order share since launch | **`16.89%`** (`29,343 / 173,726`) | `sql/kpis.sql::q3` |
| **Q4** | Average Order Value (Night vs Day) | **Night:** `₹475.08` · **Day:** `₹575.30` (`-₹100.22`) | `sql/kpis.sql::q4` |
| **Q5** | On-time % (Night vs Day) | **Night:** `80.31%` (15m SLA) · **Day:** `66.58%` (10m SLA) · **Diff:** `+13.73 pp` | `sql/kpis.sql::q5` |
| **Q6** | Contribution margin per order | **Method A:** Night **`-₹24.36`** vs Day **`+₹94.88`** · *(Method B: Night `-₹34.44` vs Day `+₹86.76`)* | `sql/profitability.sql::q6` |
| **Q7** | Most negative night CM/order city | **Hyderabad** (`-₹54.67`/ord Method A; `-₹63.64`/ord Method B) | `sql/profitability.sql::q7` |
| **Q8** | Night repeat rate since launch | **`85.72%`** (`7,687 / 8,968` night buyers) | `sql/kpis.sql::q8` |
| **Q9** | Refund rate (Night vs Day) | **Night:** `2.72%` (`₹378,998.28 / ₹13,940,154.26`) · **Day:** `1.81%` (`₹1,503,782.75 / ₹83,063,651.18`) | `sql/kpis.sql::q9` |
| **Q10** | Duplicate order rows removed | **`3,702`** (`3,685` non-test + `17` test) | `sql/kpis.sql::q10_q11` |
| **Q11** | Raw rows stamped in UTC | **`102,224`** (`100%` `legacy_pos`) | `sql/kpis.sql::q10_q11` |
| **Q12** | Experiment ITT lift (Night orders/user) | **Free Delivery:** `0.7467` (`15,754 / 21,098`) · **Control:** `0.6501` (`13,589 / 20,902`) · **Lift:** `+0.0966` (`+14.85%`, `p = 1.66e-10`) | `sql/experiment.sql::q12` |

---

## 5. Night vs Day Unit Economics Decomposition

| Component (Since Launch W9–W16) | Night (00–04 IST) | Per Night Order | Day (04–24 IST) | Per Day Order | Gap (Night - Day) |
|---|---:|---:|---:|---:|---:|
| Delivered Orders | `29,343` | — | `144,383` | — | — |
| Gross GMV | `₹13,940,154.26` | `₹475.08` | `₹83,063,651.18` | `₹575.30` | `-₹100.22` |
| Refunded GMV | `₹378,998.28` | `₹12.92` (`2.72%`) | `₹1,503,782.75` | `₹10.42` (`1.81%`) | `+₹2.50` |
| Discounts | `₹318,078.94` | `₹10.84` | `₹1,693,106.82` | `₹11.73` | `-₹0.89` |
| Delivery Fees Collected | `₹339,725.00` | `₹11.58` | `₹2,165,745.00` | `₹15.00` | `-₹3.42` |
| **Net Revenue (Method A)** | `₹3,253,201.95` | `₹110.87` | `₹19,736,432.55` | `₹136.69` | **`-₹25.82`** |
| Rider Cost | `-₹1,701,894.00` | `-₹58.00` | `-₹5,026,270.00` | `-₹34.81` | `-₹23.19` |
| Packaging Cost | `-₹205,401.00` | `-₹7.00` | `-₹1,010,681.00` | `-₹7.00` | `₹0.00` |
| **Variable Contribution Margin (A)** | **`+₹1,345,906.95`** | **`+₹45.87`** | **`+₹13,699,481.55`** | **`+₹94.88`** | `-₹49.01` |
| Fixed Night Store Cost (`896` store-nights × `₹2,300`) | `-₹2,060,800.00` | `-₹70.23` | `₹0.00` | `₹0.00` | `-₹70.23` |
| **Contribution Margin (Method A)** | **`-₹714,893.05`** | **`-₹24.36`** | **`+₹13,699,481.55`** | **`+₹94.88`** | **`-₹119.24`** |
| *Sensitivity: Contribution Margin (Method B)* | *`-₹1,010,511.71`* | *`-₹34.44`* | *`+₹12,526,531.01`* | *`+₹86.76`* | *`-₹121.20`* |

**Why is Day +₹94.88 while Night is -₹24.36?** Two structural cost drivers explain `78%` of the `-₹119.24/order` gap: unabsorbed night store overhead (`-₹70.23/order`) and higher night rider payout (`-₹23.19/order`), compounded by lower night AOV (`-₹22.05/order` gross-margin drag) and the ₹25 delivery fee waiver (`-₹3.42/order` lower fee collection).

---

## 6. City Comparison (Night Operations, Post-Launch)

| City | Night Orders | Orders / Store-Night | Night AOV | On-Time % | Store Overhead / Ord | Var CM / Ord (A) | **CM / Ord (A)** | **Total Night CM (A)** | Break-Even Ord / Night |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Hyderabad** *(Worst)* | `5,061` | `22.6` | `₹478.21` | `80.08%` | `₹101.80` | `+₹47.12` | **`-₹54.67`** | `-₹276,700.42` | `48.8` |
| **Gurugram** | `5,239` | `23.4` | `₹471.39` | `79.92%` | `₹98.34` | `+₹44.85` | **`-₹53.49`** | `-₹280,221.90` | `51.3` |
| **Mumbai** | `8,973` | `40.1` | `₹472.94` | `80.73%` | `₹57.42` | `+₹45.08` | **`-₹12.34`** | `-₹110,717.87` | `51.0` |
| **Bengaluru** | `10,070` | `45.0` | `₹477.32` | `80.26%` | `₹51.16` | `+₹46.47` | **`-₹4.69`** | `-₹47,252.86` | `49.5` |

All 16 night-enabled stores had orders on all 56 nights (`896` store-nights, `0` zero-order store-nights, min `10` / max `66` orders/store-night). Bengaluru's `SBEN01` (`46.2/night`, `-₹2.61/ord`) is nearly profitable even *with* 54% free-delivery orders.

---

## 7. Experiment Findings (Randomized Free-Delivery Waiver)

- **Randomization Validity:** `42,000` eligible users randomized (`21,098` `free_delivery`, `20,902` `control`), balanced across split (`p = 0.339`), cities (`p = 0.432`), and pre-launch W1–W8 order history (`3.4076` vs `3.4141`, `p = 0.826`).
- **Causal Order Lift (ITT):** `0.7467` vs `0.6501` night orders/user = **`+0.0966` (`+14.85%`)**, 95% CI `[0.0670, 0.1262]`, Welch `p = 1.66 × 10⁻¹⁰`, Mann-Whitney `p = 1.61 × 10⁻²`.
- **Why Free Delivery Destroyed Margin:**
  - `free_delivery` buyers spent the same AOV (`₹475.54` vs `₹474.54`), converted new night buyers by only `+0.35 pp` (`21.53%` vs `21.18%`, `p = 0.376`), and concentrated lift among repeat night buyers (`3.47` vs `3.07` orders/buyer).
  - By waiving `₹25` on **all** `15,754` treatment orders (`₹393,850` surrendered), variable CM per order fell from `₹59.13` (`control`) to `₹34.43` (`free_delivery`), cutting total variable CM from **`₹803,518.29` (`₹38.44/user`)** in control to **`₹542,388.66` (`₹25.71/user`)** — a `-₹261,129.63` net loss (`p = 2.09 × 10⁻¹⁵`).
- **No Daytime Habit Spillover:** Post-launch daytime orders were `3.4539` (`free_delivery`) vs `3.4213` (`control`, `p = 0.275`).

---

## 8. Customer Behavior & Operational Findings

- **Repeat Rate vs Habit Claim:** `8,968` of `42,000` users (`21.35%`) ever ordered at night; `7,687` (`85.72%`) placed 2+ night orders in 8 weeks. However, night volume **tapered `-10.3%`** from Week 9 (`3,946`) to Week 16 (`3,538`), and observational daytime activity was identical for night buyers (`3.439` day orders) vs day-only users (`3.437`).
- **Late-Hour Drop-Off:** `00:00–00:59` (`41.9%`, `12,281`) and `01:00–01:59` (`30.0%`, `8,796`) generate **`71.9%`** of night orders, whereas `03:00–03:59` accounts for only **`10.1%`** (`2,963`).
- **Operational Friction:** Night cancellation rate (`4.10%`) is `1.65x` Day (`2.49%`), and night refund rate (`2.72%`) is `1.50x` Day (`1.81%`), even though night on-time SLA (`80.31%` on a `15`-min promise) beats day (`66.58%` on a `10`-min promise).

---

## 9. Scenario Sensitivity Summary *(Hypothetical Assumptions, Not Causal Forecasts)*

| Scenario | Scope | 8W Projected CM (Method A) | CM / Order | 8W Delta vs Baseline | Break-Even Ord / Store-Night |
|---|---|---:|---:|---:|---:|
| **Baseline (Observed 8W)** | 4 Cities, 4 stores/city | `-₹714,893` | `-₹24.36` | `₹0` | `50.1` |
| **Base Case: End Free Delivery** | 4 Cities, ₹25 fee, -7% vol | `-₹442,826` | `-₹16.23` | `+₹272,067` | `38.8` |
| **City-Selective: BEN + MUM (3 stores/city)** | BEN+MUM, ₹25 fee, -7% vol | **`+₹276,755`** | **`+₹15.63`** | **`+₹434,726`** *(vs BEN+MUM base)* | `38.8` |
| **Optimistic: All Cities (2 stores/city, ₹29 fee, +10% AOV)** | 4 Cities, 2 stores/city | `+₹1,010,653` | `+₹36.26` | `+₹1,725,546` | `31.4` |
| **Downside: Rider +15%, Vol -10%** | 4 Cities, subsidy kept | `-₹1,079,239` | `-₹40.87` | `-₹364,346` | `61.9` |

---

## 10. Evidence Matrix & Limitations

| Category | Verified Statement |
|---|---|
| **Data Demonstrates** | Night loses `-₹24.36/ord` (Method A) / `-₹34.44/ord` (Method B); Hyderabad (`-₹54.67`) & Gurugram (`-₹53.49`) account for `77.9%` of night losses despite `35.1%` of night orders; `71.9%` of night orders occur before `02:00` IST. |
| **Experiment Proves** | Free delivery raises night orders/user `+14.85%`, causes zero day-order spillover, and lowers variable CM by `-₹12.73/assigned user`. |
| **Remains Uncertain** | Retention beyond 8 weeks; price elasticity of raising delivery fees above `₹25` or enforcing minimum order values; whether dark-store fixed costs (`₹2,300/night`) scale down linearly if `02:00–04:00` closes. |
| **Limitations** | Dataset lacks corporate SG&A, CAC/marketing attribution, product/SKU margin mix, and spoilage recovery split on refunds. |

---

## 11. 30 / 60 / 90-Day Action Roadmap

- **Days 1–30 (Stop Margin Leakage):** End the blanket ₹25 free-delivery waiver across all cities; retain Bengaluru & Mumbai night operations on paid ₹25 delivery fee; test minimum-basket waivers (`₹0` fee only above `₹599`) as a controlled A/B test to protect AOV.
- **Days 31–60 (Footprint & Shift Restructuring):** Consolidate Hyderabad & Gurugram night footprint from 4 dark stores/city to 2 central night-hub stores (or pause if delivery radius prevents SLA compliance); pilot closing `03:00–04:00` IST (lowest `10.1%` volume) to evaluate store-overhead savings; audit night picking/cold-chain quality to cut the `2.72%` refund rate and `4.10%` cancellation rate toward day benchmarks (`1.81%`, `2.49%`).
- **Days 61–90 (Scale Gate & Long-Term Cohort Check):** Re-evaluate 16-week post-launch cohorts and consolidated store-night P&L; expand night-enabled store count only in micro-markets sustaining `>= 40` orders/store-night at positive contribution margin.
