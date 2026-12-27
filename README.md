# NightOwl Intelligence

Unit economics, experimentation analysis, and scenario decision support for **Zippto's** midnight-to-4 AM grocery delivery operations.

- **Live Dashboard:** [https://nightowl-intelligence.streamlit.app/](https://nightowl-intelligence.streamlit.app/)
- **Executive Report & CFO Memo (PDF):** [reports/NightOwl_Intelligence_CFO_Report.pdf](https://github.com/Parvinder10/nightowl-intelligence/blob/main/reports/NightOwl_Intelligence_CFO_Report.pdf)
- **Written CFO Decision Memo:** [reports/CFO_DECISION_MEMO.md](https://github.com/Parvinder10/nightowl-intelligence/blob/main/reports/CFO_DECISION_MEMO.md)

![NightOwl Intelligence Dashboard Overview](docs/screenshots/executive_command_center.png)

---

## Business Question & Executive Takeaways

Zippto launched midnight-to-4 AM grocery delivery across four cities (16 night-enabled stores) eight weeks into a 16-week operational dataset (`2026-08-03` to `2026-11-22` IST), paired with a randomized free-delivery waiver on half of its 42,000 user base. Leadership faced two competing interpretations: Finance flagged cash burn in the night shift, while Growth argued that late-night subsidies drive customer habit and long-term retention.

Auditing **340,249 raw order records** (cleaned down to **316,981 delivered orders**) resolves the disagreement:

- **Night operations lose `-₹24.36` per order (`-₹714,893.05` total)** under primary cost-sheet accounting (`-₹34.44/order` when treating 100% of refunds as unrecovered shrinkage), compared with **`+₹94.88` per daytime order (`+₹13,699,481.55`)**.
- **Basket economics are healthy before fixed store costs:** Every night order contributes **`+₹45.87` in variable margin** (`+₹59.13` when the ₹25 delivery fee is collected). The deficit comes from spreading `₹2,300/store-night` in fixed dark-store rent/staffing across under-utilized stores (`₹70.23/order` overall, exceeding `₹100/order` in Hyderabad).
- **The free-delivery waiver lifted orders `+14.85%` (`p = 1.66e-10`) but diluted total margin by `₹261,129.63`:** Across all 42,000 assigned users (Intention-to-Treat), buyer trial barely moved (`21.53%` vs `21.18%`, `p = 0.376`) and daytime order spillover was statistically flat (`p = 0.275`), while weekly night orders declined `-10.3%` from Week 9 (`3,946`) to Week 16 (`3,538`).
- **Strategic Path Forward:** End the blanket ₹25 delivery-fee waiver immediately, focus night operations on **Bengaluru** and **Mumbai** (where paid delivery brings stores above break-even), and consolidate or pause **Gurugram** and **Hyderabad** hubs until store throughput supports fixed costs.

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
| **Q11** | Raw rows stamped in UTC | **`102,224`** (`legacy_pos` records converted `+05:30` to IST) | [`sql/cleaning.sql`](sql/cleaning.sql) |
| **Q12** | Free-delivery experiment ITT lift | **Treatment:** `0.7467` vs **Control:** `0.6501` night orders/user · **`+14.85%`** (`p = 1.66e-10`) | [`sql/experiment.sql`](sql/experiment.sql) |

---

## Repository Layout

```text
nightowl-intelligence/
├── analytics/          # Data cleaning, UTC/IST normalization, KPIs, P&L allocation, ITT & scenarios
├── sql/                # Standalone DuckDB SQL queries mirroring every metric in the analytical layer
├── ai/                 # Controlled analytical Q&A tool registry, numeric claim auditor, and checks
├── app/                # Clean Grey & White Streamlit interface across 8 interactive views
├── scripts/            # Data setup runner (`setup_data.py`) and CFO PDF report builder
├── tests/              # Unit fixtures, accounting checks, regression assertions, and app smoke tests
├── docs/               # Data dictionary, data quality audit, lineage, methodology, and test documentation
└── reports/            # Executive CFO Decision Memorandum (PDF & Markdown)
```

Supporting documentation is kept concise in [`docs/`](docs/): [Data Dictionary](docs/DATA_DICTIONARY.md), [Data Quality Report](docs/DATA_QUALITY_REPORT.md), [Methodology](docs/METHODOLOGY.md), [Data Lineage](docs/DATA_LINEAGE.md), [Architecture](docs/ARCHITECTURE.md), and [Test Report](docs/TEST_REPORT.md).

---

## Local Setup & Verification

```bash
# 1. Install dependencies (Python 3.11+)
pip install -r requirements.txt

# 2. Build cleaned Parquet & DuckDB artifacts and check SQL/Python parity
python scripts/setup_data.py

# 3. Run the automated test suite (unit, financial, ITT, regression, UI smoke)
pytest tests -v

# 4. Launch the interactive dashboard locally
streamlit run app/main.py
```

Raw source records are excluded from version control and downloaded automatically on first startup when `AUTO_DOWNLOAD_DATASET=true`. All figures shown in the interface and reports trace back to the same underlying computation modules without duplicated formulas.

---

## Key Analytical Caveats

1. **Fixed Cost Granularity:** Night store rent/staffing (`₹2,300/store-night`) is supplied as a flat nightly rate without hourly splits, so savings from closing `03:00–04:00 IST` early require operational field validation.
2. **Observation Window:** Post-launch spans 8 weeks (`2026-09-28` to `2026-11-22`), which cannot confirm multi-quarter retention or habit persistence.
3. **Excluded Financial Line Items:** Corporate overhead, marketing acquisition cost (CAC), and item-level margin mix lie outside the operational extract.
4. **Optional Narrative Key:** Without `OPENAI_API_KEY` set in `.env`, the CFO Briefing Room responds in audited rule-based synthesis mode backed by the same underlying numbers.
