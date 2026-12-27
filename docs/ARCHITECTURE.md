# System Architecture — NightOwl Intelligence

## Overview
NightOwl Intelligence follows a layered analytical-first architecture in which **every UI view, CFO report, test assertion, and GenAI tool call reads from the exact same Python + DuckDB SQL analytical engine** (`analytics/` + `sql/`). Zero analytical logic or hardcoded findings reside inside Streamlit views or LLM prompts.

```
+------------------------------------------------------------------------+
|                       PRESENTATION LAYER (app/)                        |
|  Streamlit 8-Page Midnight SaaS UI + Plotly Interactive Visualizations |
|  Global Controls (Cities, Date Window, Method A vs Method B Toggle)    |
+--------------------------+------------------------------+--------------+
                           |                              |
                           ▼                              ▼
+------------------------------------+    +------------------------------+
|     SCENARIO & ANALYTICS ENGINE    |    |  AI CFO COPILOT LAYER (ai/)  |
|  analytics/                        |    |  - copilot.py (OpenAI +      |
|  - cleaning.py & validation.py     |    |    Deterministic Fallback)   |
|  - metrics.py & profitability.py   |<---|  - tools.py (10 Approved     |
|  - experimentation.py              |    |    Analytical Functions)     |
|  - segmentation.py & scenarios.py  |    |  - grounding.py (Numeric     |
+------------------+-----------------+    |    Claim Auditor)            |
                   |                      |  - evaluation.py (36 Cases)  |
                   ▼                      +------------------------------+
+------------------------------------+
|     DUCKDB SQL & STORAGE LAYER     |
|  sql/cleaning.sql, kpis.sql,       |
|  profitability.sql, experiment.sql |
|  data/processed/nightowl.duckdb    |
|  data/processed/*.parquet          |
+------------------------------------+
```

## Key Architectural Principles
1. **Single Source of Truth:** Python modules and DuckDB SQL views share identical formulas and parameters loaded dynamically from `cost_sheet.json` and `cost_rider_by_hour.csv`. Cross-engine parity is enforced in `analytics/validation.py`.
2. **Zero-Hallucination GenAI Boundary:** `NightOwlCopilot` can only obtain data through `AnalyticalToolRegistry` (`ai/tools.py`). It cannot write arbitrary SQL or invent financial figures. `validate_response_grounding` audits every generated numeric claim against tool outputs.
3. **Cloud-Portable Bootstrapping:** `analytics/bootstrap.py` automatically downloads and materializes the official competition ZIP on fresh environments when `AUTO_DOWNLOAD_DATASET=true`, keeping raw competition data out of public GitHub while guaranteeing single-command reproducibility.
