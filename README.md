# NightOwl Intelligence
### *Beyond the night shift. Into the numbers.*

An AI-powered unit economics, experimentation, and operational decision intelligence platform built for **Zippto** (India AI Open Round 2 — Data Analyst GenAI Challenge) to evaluate whether midnight-to-4 AM grocery delivery drives profitable, sustainable growth.

- **Live Public Dashboard:** [https://nightowl-intelligence.streamlit.app/](https://nightowl-intelligence.streamlit.app/)
- **GitHub Repository:** [https://github.com/Parvinder10/nightowl-intelligence](https://github.com/Parvinder10/nightowl-intelligence)
- **Executive CFO Report (PDF, with 1-Page Memo):** [reports/NightOwl_Intelligence_CFO_Report.pdf](https://github.com/Parvinder10/nightowl-intelligence/blob/main/reports/NightOwl_Intelligence_CFO_Report.pdf)
- **Executive CFO Memo (Markdown):** [reports/CFO_DECISION_MEMO.md](https://github.com/Parvinder10/nightowl-intelligence/blob/main/reports/CFO_DECISION_MEMO.md)

![NightOwl Intelligence Executive Command Center](docs/screenshots/executive_command_center.png)

---

## Executive Verdict (Verified on 340,249 Raw Records)

- **Night delivery is losing `-₹24.36` per order (`-₹714,893.05` over 8 weeks)** under primary cost-sheet accounting (**Method A**; `-₹34.44/order` under 100% refund-shrinkage sensitivity **Method B**), vs **Day's `+₹94.88/order` (`+₹13,699,481.55`)**.
- **Night baskets are variable-margin positive (`+₹45.87/order` blended; `+₹59.13/order` when the ₹25 delivery fee is paid)** — losses come from `₹2,300/store-night` fixed store overhead (`₹70.23/order` across `896` store-nights) concentrated in **Hyderabad (`-₹54.67/ord`)** and **Gurugram (`-₹53.49/ord`)**.
- **The free-delivery experiment (`42,000` assigned users, ITT) lifted orders `+14.85%` (`p = 1.66e-10`) but destroyed margin:** waiving `₹25` cut total variable margin from `₹803,518.29` (`control`) to `₹542,388.66` (`free_delivery`) with **zero daytime habit spillover** (`p = 0.275`) and a **`-10.3%` weekly night order decline** from Week 9 (`3,946`) to Week 16 (`3,538`).
- **CFO Recommendation:** Discontinue the blanket `₹25` free-delivery waiver, retain and optimize **Bengaluru** (`-₹4.69/ord` blended, `45.0/store-night`) and **Mumbai** (`-₹12.34/ord`, `40.1/store-night`) where paid delivery clears break-even, and consolidate or pause **Gurugram** and **Hyderabad**.

---

## Key Verified Challenge Findings (Q1–Q12)

| # | Challenge Metric | Verified Result | Source |
|---:|---|---|---|
| **Q1** | Delivered Orders (All 16 Weeks) | **`316,981`** (`173,726` post-launch) | [`sql/kpis.sql`](sql/kpis.sql) |
| **Q2** | Net GMV Ranking Since Launch | **#1 Bengaluru** `₹32.12M` · **#2 Mumbai** `₹29.16M` · **#3 Gurugram** `₹17.02M` · **#4 Hyderabad** `₹16.82M` | [`sql/kpis.sql`](sql/kpis.sql) |
| **Q3** | Night Order Share Since Launch | **`16.89%`** (`29,343 / 173,726`) | [`sql/kpis.sql`](sql/kpis.sql) |
| **Q4** | Night vs Day AOV | **Night:** `₹475.08` · **Day:** `₹575.30` | [`sql/kpis.sql`](sql/kpis.sql) |
| **Q5** | Night vs Day On-Time % (`<= promised`) | **Night:** `80.31%` (15m) · **Day:** `66.58%` (10m) · **`+13.73 pp`** | [`sql/kpis.sql`](sql/kpis.sql) |
| **Q6** | Contribution Margin / Order | **Method A:** Night **`-₹24.36`** vs Day **`+₹94.88`** · *(Method B: `-₹34.44` vs `+₹86.76`)* | [`sql/profitability.sql`](sql/profitability.sql) |
| **Q7** | Most Negative Night City | **Hyderabad** (`-₹54.67`/ord Method A; `-₹63.64`/ord Method B) | [`sql/profitability.sql`](sql/profitability.sql) |
| **Q8** | Night Repeat Rate Since Launch | **`85.72%`** (`7,687 / 8,968` night buyers) | [`sql/kpis.sql`](sql/kpis.sql) |
| **Q9** | Refund Rate (Parent-Linked) | **Night:** `2.72%` · **Day:** `1.81%` | [`sql/kpis.sql`](sql/kpis.sql) |
| **Q10** | Duplicate Order Rows Removed | **`3,702`** (`1,133` exact + `2,569` normalized; `0` true conflicts) | [`sql/cleaning.sql`](sql/cleaning.sql) |
| **Q11** | Raw Rows Stamped in UTC | **`102,224`** (`100%` `legacy_pos`) | [`sql/cleaning.sql`](sql/cleaning.sql) |
| **Q12** | Experiment ITT Lift (Night Ord/User) | **Free Delivery:** `0.7467` vs **Control:** `0.6501` · **`+14.85%`** (`p = 1.66e-10`) | [`sql/experiment.sql`](sql/experiment.sql) |

---

## Architecture & Technology Stack

- **Analytics & Storage:** Python 3.11, Pandas 3.0, DuckDB 2.0 SQL, PyArrow Parquet, NumPy, SciPy, Statsmodels
- **Application & Visualization:** Streamlit, Plotly (8-page midnight SaaS UI)
- **GenAI Copilot:** OpenAI tool-calling (`gpt-4o-mini` via `OPENAI_API_KEY`) + Deterministic Verified Tool Mode + `NumericalGroundingValidator` (`ai/grounding.py`)
- **Quality & CI:** Pytest (unit, financial fixture, ITT, regression, Streamlit `AppTest` smoke tests) + GitHub Actions CI + Dockerfile

Detailed architecture diagrams, lineage, data dictionary, and methodologies are in [`docs/`](docs/):
- [`docs/DATA_DICTIONARY.md`](docs/DATA_DICTIONARY.md)
- [`docs/DATA_QUALITY_REPORT.md`](docs/DATA_QUALITY_REPORT.md)
- [`docs/DATA_LINEAGE.md`](docs/DATA_LINEAGE.md)
- [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md)
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
- [`docs/AI_EVALUATION.md`](docs/AI_EVALUATION.md)
- [`docs/TEST_REPORT.md`](docs/TEST_REPORT.md)
- [`docs/RECRUITER_AUDIT.md`](docs/RECRUITER_AUDIT.md)
- [`reports/CFO_DECISION_MEMO.md`](reports/CFO_DECISION_MEMO.md)

---

## AI CFO Copilot & Grounding Evaluation (`36` Cases)

`NightOwlCopilot` (`ai/copilot.py`) routes business questions through 10 controlled functions (`ai/tools.py`) — never generating arbitrary SQL or inventing numbers — and audits every numeric token via `validate_response_grounding` (`ai/grounding.py`).

Measured benchmark in `deterministic_verified` mode (`data/exports/ai_evaluation_results.json`):
- **Numerical Accuracy:** `100.0%` (`36/36`)
- **Groundedness:** `100.0%` (`910/910` numeric claims verified, `0` unverified)
- **Tool Selection Accuracy:** `100.0%` (`36/36`)
- **Citation Correctness:** `100.0%` (`36/36`)
- **Abstention Correctness (Unanswerable/Adversarial):** `100.0%` (`5/5` explicit abstentions)
- **Consistency & Usefulness:** `100.0%`

---

## Local Setup & Verification

```bash
# 1. Clone and install dependencies (Python 3.11+)
pip install -r requirements.txt

# 2. Optional: configure OpenAI API key for live LLM phrasing (deterministic verified mode works without a key)
cp .env.example .env

# 3. Build cleaned Parquet + DuckDB database & verify all 8 validation + SQL parity checks
# (Automatically downloads competition ZIP if data/raw/unpacked is absent and AUTO_DOWNLOAD_DATASET=true)
python scripts/setup_data.py

# 4. Run full automated test suite (12 unit, integration, regression & Streamlit smoke tests)
pytest tests -v

# 5. Run 36-question AI grounding evaluation
python ai/evaluation.py

# 6. Launch the NightOwl Intelligence dashboard
streamlit run app/main.py
```

### Docker Deployment

```bash
docker build -t nightowl-intelligence .
docker run -p 8501:8501 --env-file .env nightowl-intelligence
```

---

## Limitations

1. **Cost Sheet Granularity:** `cost_sheet.json` provides a fixed `₹2,300`/night dark-store cost without labor vs rent splits; partial-shift savings (`02:00–04:00`) cannot be quantified directly without store shift rosters.
2. **Observation Window:** Post-launch spans 8 weeks (`2026-09-28` to `2026-11-22`), precluding definitive claims on multi-quarter retention.
3. **Unobserved Financial & Operational Fields:** Corporate SG&A, marketing CAC, SKU-level COGS, weather/traffic, and refund spoilage recovery rates are absent from the dataset.
4. **Offline AI Evaluation Scope:** Benchmark results reflect `deterministic_verified` mode (`OPENAI_API_KEY` unset in sandbox); live LLM phrasing remains gated by the same `NumericalGroundingValidator` when an API key is configured.
