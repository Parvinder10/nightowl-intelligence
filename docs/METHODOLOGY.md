# Analytical, Cost Allocation & Experiment Methodology

## 1. Core Challenge Definitions (`questions.md` & `cost_sheet.json`)
- **Night Order:** Cleaned non-test `DELIVERED` order with IST timestamp hour in `[0, 4)` (`00:00:00` to `03:59:59` IST). All other hours (`04:00:00` to `23:59:59` IST) are **Day** (empirically, Zippto receives `0` orders during `04:00–05:59` IST).
- **Since Launch:** `created_at_ist >= 2026-09-28 00:00:00` IST (Weeks 9–16, `56` days; Weeks 1–8 `2026-08-03` to `2026-09-27` serve as pre-launch daytime baseline).
- **Net GMV:** `Gross GMV - Parent-Linked Refunded GMV`.
- **AOV:** `Gross GMV / Delivered Orders`.
- **On-Time %:** `delivered_minutes <= promised_minutes` (`15` min Night SLA vs `10` min Day SLA).
- **Night Repeat Rate:** `Customers with >=2 post-launch night delivered orders / Customers with >=1 post-launch night delivered order × 100`.
- **Refund Rate:** `Parent-Linked Refunded GMV / Gross GMV × 100`.

---

## 2. Contribution Margin & Cost Allocation Methodology (Q6 & Q7)

### Cost Grain & Inputs
1. **Gross Margin on Goods (`cost_sheet.json`):** `22%` (`0.22`).
2. **Packaging Cost (`cost_sheet.json`):** `₹7.00` per delivered order (`order_id` grain).
3. **Rider Cost (`cost_rider_by_hour.csv`):** Joined on `order_hour_ist`:
   - `₹58.00/order` for hours `00–03` (Night)
   - `₹42.00/order` for hours `04, 05, 22, 23`
   - `₹34.00/order` for hours `06–21`
4. **Night Store Operating Cost (`cost_sheet.json`):** `₹2,300.00` per `(night_enabled store, calendar night)` since launch.
   - Constructed via `CROSS JOIN` of the `16` `night_enabled = TRUE` stores × `56` post-launch nights (`2026-09-28` to `2026-11-22`) = **`896` store-nights** (`₹2,060,800.00` total; `₹515,200.00` per city across 4 night stores/city).
   - Zero-order store-nights are explicitly retained in the spine (empirically `0` out of `896` had zero orders; min `10`, max `66` orders/store-night).

### Refund Treatment in Net Revenue (Method A Primary + Method B Sensitivity)
- **Method A (Primary — Cost-Sheet Literal on Net GMV):**
  $$\text{Net Revenue}_A = 0.22 \times (\text{GMV} - \text{Refunded GMV} - \text{Discount}) + \text{Delivery Fee}$$
  Treats negative `REFUNDED` rows identically to `GMV` reductions (`GMV_net = GMV - Refunded GMV`).
  - Night CM/Order: **`-₹24.36`** (`-₹714,893.05` total); Day CM/Order: **`+₹94.88`** (`+₹13,699,481.55` total).
- **Method B (Sensitivity — 100% Unrecovered Refund Shrinkage):**
  $$\text{Net Revenue}_B = 0.22 \times (\text{GMV} - \text{Discount}) + \text{Delivery Fee} - \text{Refunded GMV}$$
  Treats 100% of refunded GMV as unrecovered cash shrinkage.
  - Night CM/Order: **`-₹34.44`** (`-₹1,010,511.71` total); Day CM/Order: **`+₹86.76`** (`+₹12,526,531.01` total).
- **Robustness:** Both methods yield the identical qualitative conclusion: night delivery is net-negative across all four cities, **Hyderabad** is worst (`-₹54.67` Method A / `-₹63.64` Method B), **Gurugram** is #2 (`-₹53.49` / `-₹63.53`), and Day operations are strongly profitable.

---

## 3. Randomized Free-Delivery Experiment Methodology (Q12)

- **Design:** Customer-level randomization (`21,098` `free_delivery` paying `₹0` night delivery fee vs `20,902` `control` paying `₹25` night delivery fee; `42,000` total assigned users).
- **Intention-to-Treat (ITT) Estimand:** Denominator includes **every assigned user** (`21,098` and `20,902`), including the ~78.7% who placed zero night orders. We never condition the primary causal metric on buyers or offer usage.
- **Inference:**
  - Two-sided **Welch t-test** & 95% confidence interval (`p = 1.66 × 10⁻¹⁰`).
  - **2,000-resample percentile bootstrap 95% CI** (non-parametric robustness for zero-inflated skewed count outcomes).
  - **Mann-Whitney U test** (`p = 1.61 × 10⁻²`) and **Cohen's d** (`0.062`).
  - **Holm-Bonferroni** family-wise error rate adjustment across city and pre-launch activity subgroups.
- **Balance & Validity Checks:** Split chi-square (`p = 0.339`), city independence chi-square (`p = 0.432`), and pre-launch W1–W8 orders/user AA check (`3.4076` vs `3.4141`, `p = 0.826`) all confirm clean randomization.
- **Spillover & ROI:** Day order spillover (`p = 0.275`) and variable contribution margin ROI (`₹25.71/user` vs `₹38.44/user`, `p = 2.09 × 10⁻¹⁵`) separate statistical order lift from negative financial return.
