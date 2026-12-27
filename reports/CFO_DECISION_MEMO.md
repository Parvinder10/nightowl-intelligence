# Zippto Night Operations: Financial & Experimental Review

**Prepared for:** Chief Financial Officer & Leadership Team  
**Prepared by:** Parvinder Kaur  
**Period Reviewed:** 16 Weeks (`2026-08-03` to `2026-11-22` IST), including 8 weeks post night launch (`2026-09-28` onward)  
**Population:** `316,981` cleaned delivered orders (`173,726` post-launch: `29,343` Night and `144,383` Day) across `42,000` users and `28` dark stores (`16` night-enabled).

*(Visual PDF edition with charts: [NightOwl_Intelligence_CFO_Report.pdf](NightOwl_Intelligence_CFO_Report.pdf))*

---

## Executive Summary

Zippto's midnight-to-4 AM service generates `16.89%` of post-launch order volume and currently loses **`-₹24.36` per order (`-₹714,893.05` total over eight weeks)** under standard cost-sheet accounting (`-₹34.44/order`, or `-₹1,010,511.71`, if all refunded goods are treated as unrecovered spoilage). Daytime orders over the same eight weeks contribute **`+₹94.88` per order (`+₹13,699,481.55`)**.

The evidence supports **restructuring the night footprint and pricing rather than shutting down night delivery or keeping blanket subsidies**:

When we separate basket economics from store overhead, night orders actually earn **`+₹45.87` per order** in variable margin (`+₹59.13` when customers pay the standard ₹25 delivery fee). The net loss stems from carrying `₹2,300` per store-night in fixed dark-store costs across under-utilized cities (**Hyderabad at `-₹54.67/order`** and **Gurugram at `-₹53.49/order`** each carry roughly `₹100` of fixed store rent on every basket) while giving away delivery fees across half the user base.

Meanwhile, the 42,000-user free-delivery experiment shows why higher order counts did not pay off financially. Although free delivery lifted night orders per user by **`+14.85%`** (`p = 1.66e-10`), almost all of that lift came from repeat orders among people already shopping at night rather than new customer acquisition (`21.53%` trial vs `21.18%` in control, `p = 0.376`). Waiving ₹25 across all `15,754` treatment orders surrendered `₹393,850` in fees, dropped total variable contribution from **`₹803,518.29`** in control down to **`₹542,388.66`**, and produced no lift in daytime ordering (`3.45` vs `3.42` orders, `p = 0.275`). Over the same eight weeks, total night order volume also softened `-10.3%` from Week 9 (`3,946`) to Week 16 (`3,538`).

**Recommended action:** Withdraw the blanket ₹25 free-delivery waiver immediately, keep **Bengaluru** (`45.0` orders/store-night) and **Mumbai** (`40.1` orders/store-night) running on paid delivery where they clear break-even, and consolidate **Hyderabad** (`22.6` orders/store-night) and **Gurugram** (`23.4` orders/store-night) from four night stores per city down to two central hubs (or pause low-density zones).

---

## Data Cleaning & Forensic Checks

From `340,249` raw rows in `orders.csv`, several recording quirks had to be resolved before computing metrics:

- **Mixed timezones (`Q11`):** `102,224` legacy POS orders recorded timestamps in UTC (`'Z'`) alongside `238,025` local IST app orders. Shifting legacy POS rows by `+05:30` aligned the `04:00–06:00 IST` store-closure lull across both systems.
- **Duplicates and test records (`Q10`):** We removed **`3,702` duplicate rows** (`1,133` exact duplicates plus `2,569` city-spelling or timezone-equivalent duplicates across 13 city name variants, with `0` financial conflicts) and excluded `900` synthetic QA test rows (`is_test = True`) alongside `8,661` cancelled orders (`4.10%` cancellation at night vs `2.49%` during the day).
- **Six-hour refund offset:** Every `-R` refund adjustment was logged exactly six hours after the original delivery, causing `2,946` evening refunds to spill into midnight hours and `1,357` night refunds into morning hours. Linking all `10,005` refund rows 1:1 back to parent `order_id`s preserved exact daypart attribution.
- **Final population (`Q1`):** **`316,981` cleaned delivered orders**.

---

## All 12 Core Business Answers

| # | Question | Verified Result | SQL File |
|---:|---|---|---|
| **Q1** | Delivered orders after cleaning (16 weeks) | **`316,981`** (`143,255` pre-launch + `173,726` post-launch) | `sql/kpis.sql` |
| **Q2** | Net GMV by city since launch (ranked) | **1. Bengaluru:** `₹32,123,771.74` · **2. Mumbai:** `₹29,164,027.49` · **3. Gurugram:** `₹17,017,372.66` · **4. Hyderabad:** `₹16,815,852.52` | `sql/kpis.sql` |
| **Q3** | Night order share since launch | **`16.89%`** (`29,343 / 173,726`) | `sql/kpis.sql` |
| **Q4** | Average Order Value (Night vs Day) | **Night:** `₹475.08` · **Day:** `₹575.30` | `sql/kpis.sql` |
| **Q5** | On-time delivery rate (Night vs Day) | **Night:** `80.31%` (15m SLA) · **Day:** `66.58%` (10m SLA) · **`+13.73 pp`** | `sql/kpis.sql` |
| **Q6** | Contribution margin per order | **Primary:** Night **`-₹24.36`** vs Day **`+₹94.88`** *(Spoilage sensitivity: `-₹34.44` vs `+₹86.76`)* | `sql/profitability.sql` |
| **Q7** | City with most negative night CM/order | **Hyderabad** (`-₹54.67`/ord primary; `-₹63.64`/ord spoilage sensitivity) | `sql/profitability.sql` |
| **Q8** | Night repeat rate since launch | **`85.72%`** (`7,687 / 8,968` night buyers) | `sql/kpis.sql` |
| **Q9** | Refund rate (Night vs Day) | **Night:** `2.72%` (`₹378,998.28 / ₹13,940,154.26`) · **Day:** `1.81%` (`₹1,503,782.75 / ₹83,063,651.18`) | `sql/kpis.sql` |
| **Q10** | Duplicate order rows removed | **`3,702`** (`3,685` non-test + `17` test) | `sql/kpis.sql` |
| **Q11** | Raw rows stamped in UTC | **`102,224`** (`100%` `legacy_pos`) | `sql/kpis.sql` |
| **Q12** | Experiment ITT lift (Night orders/user) | **Free Delivery:** `0.7467` (`15,754 / 21,098`) · **Control:** `0.6501` (`13,589 / 20,902`) · **`+14.85%`** (`p = 1.66e-10`) | `sql/experiment.sql` |

---

## Unit Economics & City Performance

| Line Item (Post-Launch 8 Weeks) | Night Total (₹) | Night / Ord | Day Total (₹) | Day / Ord | Gap |
|---|---:|---:|---:|---:|---:|
| Delivered Orders | `29,343` | — | `144,383` | — | — |
| Gross GMV | `₹13,940,154.26` | `₹475.08` | `₹83,063,651.18` | `₹575.30` | `-₹100.22` |
| Refunded GMV (Parent-Linked) | `-₹378,998.28` | `-₹12.92` (`2.72%`) | `-₹1,503,782.75` | `-₹10.42` (`1.81%`) | `+₹2.50` |
| Discounts | `-₹318,078.94` | `-₹10.84` | `-₹1,693,106.82` | `-₹11.73` | `-₹0.89` |
| Delivery Fees Collected | `₹339,725.00` | `₹11.58` | `₹2,165,745.00` | `₹15.00` | `-₹3.42` |
| **Net Revenue (Primary)** | `₹3,253,201.95` | `₹110.87` | `₹19,736,432.55` | `₹136.69` | **`-₹25.82`** |
| Rider Payout + Packaging (`₹7`) | `-₹1,907,295.00` | `-₹65.00` | `-₹6,036,951.00` | `-₹41.81` | `-₹23.19` |
| **Variable CM (Pre-Fixed)** | **`+₹1,345,906.95`** | **`+₹45.87`** | **`+₹13,699,481.55`** | **`+₹94.88`** | `-₹49.01` |
| Fixed Night Store Cost (`896` Store-Nights) | `-₹2,060,800.00` | `-₹70.23` | `₹0.00` | `₹0.00` | `-₹70.23` |
| **Contribution Margin (Primary)** | **`-₹714,893.05`** | **`-₹24.36`** | **`+₹13,699,481.55`** | **`+₹94.88`** | **`-₹119.24`** |
| *Sensitivity: Full Refund Spoilage* | *`-₹1,010,511.71`* | *`-₹34.44`* | *`+₹12,526,531.01`* | *`+₹86.76`* | *`-₹121.20`* |

| City | Night Orders | Ord / Store-Night | Night AOV | Store / Ord | Var CM / Ord | **CM / Ord** | **8W Night CM** | Break-Even / Night |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Hyderabad** | `5,061` | `22.6` | `₹478.21` | `₹101.80` | `+₹47.12` | **`-₹54.67`** | `-₹276,700.42` | `48.8` |
| **Gurugram** | `5,239` | `23.4` | `₹471.39` | `₹98.34` | `+₹44.85` | **`-₹53.49`** | `-₹280,221.90` | `51.3` |
| **Mumbai** | `8,973` | `40.1` | `₹472.94` | `₹57.42` | `+₹45.08` | **`-₹12.34`** | `-₹110,717.87` | `51.0` |
| **Bengaluru** | `10,070` | `45.0` | `₹477.32` | `₹51.16` | `+₹46.47` | **`-₹4.69`** | `-₹47,252.86` | `49.5` |

Night orders peak early: `71.9%` occur before `02:00 IST` (`41.9%` in the `00:00` hour and `30.0%` in `01:00`), whereas `03:00–03:59 IST` draws just `10.1%` of midnight volume.

---

## Scenario Sensitivity & 90-Day Plan

| Hypothetical What-If Scenario *(Assumptions Only)* | Scope | 8W Projected CM | CM / Order | Break-Even / Night |
|---|---|---:|---:|---:|
| **Observed Baseline (8 Weeks)** | 4 Cities, 4 hubs/city | `-₹714,893` | `-₹24.36` | `50.1` |
| **End Free Delivery (Restore ₹25 Fee, -7% Vol)** | 4 Cities, 4 hubs/city | `-₹442,826` | `-₹16.23` | `38.8` |
| **City-Selective: Focus BEN + MUM (3 hubs/city, ₹25 Fee)** | BEN + MUM | **`+₹276,755`** | **`+₹15.63`** | `38.8` |
| **Optimistic: ₹29 Fee + 2 hubs/city + 10% Higher AOV** | 4 Cities, 2 hubs/city | `+₹1,010,653` | `+₹36.26` | `31.4` |
| **Downside: Rider Pay +15%, Volume -10% (Subsidy Kept)** | 4 Cities, 4 hubs/city | `-₹1,079,239` | `-₹40.87` | `61.9` |

**90-Day Rollout:** In the **first 30 days**, stop the blanket ₹25 waiver across all cities, keep Bengaluru and Mumbai on paid delivery, and run a small test offering free delivery only on baskets above `₹599`. During **days 31 to 60**, merge Hyderabad and Gurugram from four night stores per city down to two central hubs (or pause unprofitable zones), pilot closing the low-volume `03:00–04:00 IST` hour, and tighten late-night picking accuracy to bring refund (`2.72%`) and cancellation (`4.10%`) rates closer to daytime levels (`1.81%` and `2.49%`). Between **days 61 and 90**, re-evaluate post-subsidy customer retention at 16 weeks before authorizing any store expansion.
