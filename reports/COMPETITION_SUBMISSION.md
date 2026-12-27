# Competition Submission Summary — NightOwl Intelligence

## Exact Form Fields

- **Repository with your SQL or notebook \*:**
  `https://github.com/Parvinder10/nightowl-intelligence`
- **Live dashboard link \*:**
  `https://nightowl-intelligence.streamlit.app/`
- **Report link \*:**
  `https://github.com/Parvinder10/nightowl-intelligence/blob/main/reports/NightOwl_Intelligence_CFO_Report.pdf`
  *(Note: Direct public PDF with 1-page CFO Memo on Page 1 and all 12 verified questions on Pages 2–4. If preferred, upload `reports/NightOwl_Intelligence_CFO_Report.pdf` to Google Drive with "Anyone with the link" viewer access and paste the Drive PDF URL.)*

## What you built, in 3 lines * (`581` chars LF / `583` chars CRLF — strictly `<= 600`)

```text
NightOwl Intelligence audits 340,249 Zippto orders, proving night losses (-₹24.36/order) stem from Hyderabad/Gurugram fixed store overhead dilution and a blanket free-delivery waiver (-₹261K ITT margin impact), not variable basket economics (+₹45.87/order).
Built with Python, DuckDB SQL parity checks, SciPy ITT inference, a scenario engine, an 8-page Streamlit SaaS suite, and a tool-grounded CFO Copilot audited across 36 eval cases.
Next: end blanket subsidies, optimize Bengaluru/Mumbai, A/B-test ₹599+ fee thresholds, and evaluate 03-04 IST closures with hourly labor splits.
```

---

## Pre-Submission Checklist Verification
1. **Repo is public and created after the brief unlocked (`after 21 Dec, 12 AM`):** Yes — `Parvinder10/nightowl-intelligence` (created 27 Dec 2026), public HTTP 200 without login.
2. **Dashboard opens in an incognito window, filters work:** Yes — `https://nightowl-intelligence.streamlit.app/` opens without authentication and updates KPIs/charts interactively across sidebar filters and scenario controls.
3. **Report answers all 12 business questions:** Yes — Section 2 (Page 2 of `NightOwl_Intelligence_CFO_Report.pdf`) lists Q1–Q12 mapped 1:1 to `sql/*.sql`.
4. **CFO memo is in the report (1 page):** Yes — Page 1 of `NightOwl_Intelligence_CFO_Report.pdf` is a standalone 1-page Executive CFO Decision Memorandum with headline verdict, verified numbers, and 30/60/90-day roadmap.
5. **Queries in the repo match the numbers in the report:** Yes — all PDF/Markdown KPIs are loaded programmatically from `data/exports/challenge_answers.json`, `data/exports/sql_query_outputs.json`, and `data/processed/cleaning_audit.json`, verified by 8/8 SQL parity checks.
