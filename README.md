# NightOwl Intelligence

Unit economics, experimentation analysis, and scenario decision support for **Zippto's** midnight-to-4 AM grocery delivery operations (`00:00–04:00 IST`).

- **Live Dashboard:** [https://nightowl-intelligence.streamlit.app/](https://nightowl-intelligence.streamlit.app/)
- **Executive Report & CFO Memo (PDF):** [reports/NightOwl_Intelligence_CFO_Report.pdf](https://github.com/Parvinder10/nightowl-intelligence/blob/main/reports/NightOwl_Intelligence_CFO_Report.pdf)
- **Written CFO Memo (Markdown):** [reports/CFO_DECISION_MEMO.md](https://github.com/Parvinder10/nightowl-intelligence/blob/main/reports/CFO_DECISION_MEMO.md)

![NightOwl Intelligence Dashboard Overview](docs/screenshots/executive_command_center.png)

---

## Business Problem & Core Takeaways

Eight weeks into launching midnight-to-4 AM delivery across four cities (16 night-enabled dark stores), Zippto faced an internal debate. Finance flagged cash burn in the midnight window, while Growth pointed to an 85.7% repeat rate and a +14.85% order lift from its randomized free-delivery test as proof of emerging customer habits.

Auditing the full 16-week dataset (`340,249` raw rows cleaned to `316,981` delivered orders) separates basket economics from store overhead and subsidy effects:

- **Current unit economics lose money:** Night orders lose **`-₹24.36` per order (`-₹714,893.05` over 8 weeks)** under standard cost-sheet accounting (`-₹34.44/order` if 100% of refunds are treated as unrecovered spoilage), while daytime orders earn **`+₹94.88` per order (`+₹13,699,481.55`)**.
- **The basket itself is contribution-positive:** Before fixed store rent (`₹2,300/store-night`), night orders generate **`+₹45.87` per order** (`+₹59.13` when the ₹25 delivery fee is paid). Losses come from spreading fixed dark-store costs across low throughput in **Hyderabad (`22.6` orders/store-night, `-₹54.67/ord`)** and **Gurugram (`23.4` orders/store-night, `-₹53.49/ord`)**, alongside the delivery-fee waiver.
- **Free delivery raised order frequency (`+14.85%`) while cutting total variable margin by `₹261,129.63`:** Across all 42,000 randomized users, waiving the ₹25 fee barely moved customer trial (`21.53%` vs `21.18%`, `p = 0.377`) and had no measurable effect on daytime ordering (`p = 0.275`). Weekly night volume also drifted down `-10.3%` from Week 9 (`3,946`) to Week 16 (`3,538`).
- **Strategic direction:** End the blanket ₹25 delivery-fee waiver immediately, keep midnight operations open on paid delivery in **Bengaluru** (`45.0` orders/store-night) and **Mumbai** (`40.1` orders/store-night), and consolidate or pause **Hyderabad** and **Gurugram** dark stores until volume justifies fixed operating rent.

---

## Core Business Questions Summary

| # | Question | Verified Result | SQL Reference |
|---:|---|---|---|
| **Q1** | Delivered orders after cleaning (16 weeks) | **`316,981`** (`173,726` post-launch) | [`sql/kpis.sql`](sql/kpis.sql) |
| **Q2** | Net GMV ranking by city since launch | **#1 Bengaluru** `₹32.12M` · **#2 Mumbai** `₹29.16M` · **#3 Gurugram** `₹17.02M` · **#4 Hyderabad** `₹16.82M` | [`sql/kpis.sql`](sql/kpis.sql) |
| **Q3** | Night order share since launch | **`16.89%`** (`29,343 / 173,726`) | [`sql/kpis.sql`](sql/kpis.sql) |
| **Q4** | Night vs Day average order value | **Night:** `₹475.08` · **Day:** `₹575.30` | [`sql/kpis.sql`](sql/kpis.sql) |
| **Q5** | Night vs Day on-time SLA (`<= promised`) | **Night:** `80.31%` (15m) · **Day:** `66.58%` (10m) · **`+13.73 pp`** | [`sql/kpis.sql`](sql/kpis.sql) |
| **Q6** | Contribution margin per order | **Primary:** Night **`-₹24.36`** vs Day **`+₹94.88`** *(Spoilage sensitivity: `-₹34.44` vs `+₹86.76`)* | [`sql/profitability.sql`](sql/profitability.sql) |
| **Q7** | Most negative night margin city | **Hyderabad** (`-₹54.67`/ord primary; `-₹63.64`/ord spoilage sensitivity) | [`sql/profitability.sql`](sql/profitability.sql) |
| **Q8** | Night repeat rate since launch | **`85.72%`** (`7,687 / 8,968` night buyers) | [`sql/kpis.sql`](sql/kpis.sql) |
| **Q9** | Refund rate (parent-linked) | **Night:** `2.72%` · **Day:** `1.81%` | [`sql/kpis.sql`](sql/kpis.sql) |
| **Q10** | Duplicate order rows removed | **`3,702`** (`1,133` exact + `2,569` normalized; `0` financial conflicts) | [`sql/cleaning.sql`](sql/cleaning.sql) |
| **Q11** | Raw rows stamped in UTC | **`102,224`** (`legacy_pos` records shifted `+05:30` to IST) | [`sql/cleaning.sql`](sql/cleaning.sql) |
| **Q12** | Free-delivery experiment ITT lift | **Treatment:** `0.7467` vs **Control:** `0.6501` night orders/user · **`+14.85%`** (`p = 1.66e-10`) | [`sql/experiment.sql`](sql/experiment.sql) |

---

## Repository Structure

```text
nightowl-intelligence/
├── analytics/          # Data hygiene, timezone normalization, KPIs, P&L allocation, ITT & scenarios
├── sql/                # Standalone DuckDB SQL queries backing every reported figure
├── ai/                 # Typed analytical Q&A tools and figure verification checks
├── app/                # 8-view NightOwl dark interactive Streamlit dashboard
├── scripts/            # Data bootstrap runner (`setup_data.py`) and CFO PDF report builder
├── tests/              # Unit fixtures, accounting checks, regression assertions, and app smoke tests
├── docs/               # Architecture, Data Dictionary, Data Quality Audit, Methodology
└── reports/            # CFO Decision Memorandum (PDF & Markdown)
```

---

## Local Setup & Verification

```bash
pip install -r requirements.txt
python scripts/setup_data.py
pytest tests -v
streamlit run app/main.py
```

Raw competition CSVs remain excluded from Git and download automatically on startup when `AUTO_DOWNLOAD_DATASET=true`.

---

## Scope & Caveats

Night store operating costs (`₹2,300/store-night`) are reported as a flat nightly rate without hourly staffing breakdowns, so exact labor savings from closing `03:00–04:00 IST` early require operational field verification. Corporate overhead, marketing acquisition costs, and item-level gross margins sit outside the supplied operational files, and an 8-week post-launch window cannot prove multi-quarter habit retention.
