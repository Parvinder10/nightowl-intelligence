# System Architecture

NightOwl Intelligence uses a single analytical core (`analytics/` and `sql/`) so every view in the dashboard, every exported figure, every automated check, and the Q&A engine read from identical metrics and cost definitions.

```text
+----------------------------------------------------------------------+
|                      INTERFACE LAYER (app/)                          |
|  8 Interactive Streamlit Views + Plotly Visualizations               |
|  Sidebar Filters (Cities, Date Window, Margin Method Toggle)         |
+---------------------------+----------------------------+-------------+
                            |                            |
                            ▼                            ▼
+-----------------------------------+    +-----------------------------+
|    ANALYTICS & SCENARIOS (analytics/)  |  EXECUTIVE Q&A ENGINE (ai/) |
|  - cleaning.py & validation.py    |    | - tools.py (10 Typed Read   |
|  - metrics.py & profitability.py  |<---|   Functions)                |
|  - experimentation.py             |    | - grounding.py (Numeric     |
|  - segmentation.py & scenarios.py |    |   Figure Verification)      |
+-------------------+---------------+    | - copilot.py (Synthesis)    |
                    |                    +-----------------------------+
                    ▼
+-----------------------------------+
|      SQL & DATA STORE (sql/)      |
|  sql/cleaning.sql, kpis.sql,      |
|  profitability.sql, experiment.sql|
|  Parquet Tables + DuckDB Views    |
+-----------------------------------+
```

## Design Choices
1. **Single Computation Path:** All dashboard charts, PDF exports, and briefing responses call the same Python modules and DuckDB SQL views parameterized dynamically from `cost_sheet.json` and `cost_rider_by_hour.csv`. Cross-engine parity is checked in `analytics/validation.py`.
2. **Typed Q&A Boundary:** The executive briefing module (`ai/copilot.py`) pulls data exclusively through typed read functions in `ai/tools.py` rather than running ad-hoc database queries, and checks numerical claims against those tool payloads before rendering.
3. **Self-Contained Setup:** `analytics/bootstrap.py` downloads and materializes the raw archive automatically on fresh environments when `AUTO_DOWNLOAD_DATASET=true`, keeping raw competition CSVs out of version control.
