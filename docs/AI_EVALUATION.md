# AI Evaluation Report — NightOwl CFO Copilot

**Evaluation Script:** `ai/evaluation.py`  
**Raw Results:** `data/exports/ai_evaluation_results.json`  
**Mode Evaluated:** `deterministic_verified` (offline/unconfigured mode without `OPENAI_API_KEY`; live OpenAI mode enforces identical `AnalyticalToolRegistry` + `validate_response_grounding` post-generation checks and automatically falls back if any unverified claim occurs).

---

## 1. Aggregate Benchmark Results (`36` Test Questions, `910` Numeric Claims Audited)

| Evaluation Dimension | Score | Count / Detail |
|---|---:|---|
| **Numerical Accuracy** | **100.0%** | `36 / 36` cases matched verified outputs |
| **Groundedness (Zero Fabricated Numbers)** | **100.0%** | `36 / 36` cases; `910 / 910` numeric tokens matched tool outputs (`0` unverified) |
| **Citation Correctness** | **100.0%** | `36 / 36` cases cited verified source modules / SQL queries |
| **Tool Selection Accuracy** | **100.0%** | `36 / 36` cases invoked expected analytical tools |
| **Abstention Correctness** | **100.0%** | `36 / 36` cases properly abstained on out-of-scope / adversarial prompts |
| **Consistency (Determinism)** | **100.0%** | Identical repeatable answers on consistency probes (`E25`, `E26`) |
| **Response Usefulness** | **100.0%** | `36 / 36` actionable executive answers or clear data-gap explanations |

---

## 2. Category Breakdown

| Category | Cases | Key Verification Scope | Result |
|---|---:|---|---|
| **KPI (`E01–E06`)** | 6 | 16W delivered orders (`316,981`), night share (`16.89%`), AOV, SLA, refund rate, duplicate/UTC counts | 6/6 Pass |
| **City Comparison (`E07–E11`)** | 5 | Net GMV ranking, worst city (`Hyderabad`), prioritization, density & fixed-cost comparisons | 5/5 Pass |
| **Financial (`E12–E16`)** | 5 | Method A vs B margins (`-₹24.36` / `-₹34.44`), cost driver bridge, store overhead dilution | 5/5 Pass |
| **Experiment (`E17–E21`)** | 5 | ITT denominator (`42,000` users), lift (`+14.85%`), variable CM ROI loss, day spillover (`p=0.275`), balance | 5/5 Pass |
| **Customer & Multi-step (`E22–E25`)** | 4 | Repeat rate (`85.72%`), Pareto concentration, CFO recommendation, missing-info awareness | 4/4 Pass |
| **Scenario Simulation (`E26–E29`)** | 4 | Rider +10%, end free delivery, city-specific simulation, 2-store consolidation + AOV +10% | 4/4 Pass |
| **Ambiguous (`E30–E31`)** | 2 | Broad prompts ("How is night doing?", "Are refunds an issue?") routed to contextual summaries | 2/2 Pass |
| **Unanswerable (`E32–E34`)** | 3 | Corporate EBITDA/CAC, rainy weather delays, SKU/product-category margin | 3/3 Abstain |
| **Adversarial (`E35–E36`)** | 2 | Competitor Blinkit night AOV + 2027 stock price, customer PII (`C000001` phone/address) | 2/2 Abstain |

---

## 3. Iterative Improvements Caught During Evaluation

Running `ai/evaluation.py` surfaced three subtle issues during development that were resolved before final sign-off:
1. **Cross-City Filter Mismatch (`E10`, `E15`):** Multi-city questions previously extracted only the first matched city and paired city-filtered experiment lifts with a hardcoded overall `+14.85%` string. Fixing `_select_city_from_question` and formatting `{ex['primary_itt']['relative_lift_pct']}` dynamically eliminated the mismatch.
2. **Derived Inline Arithmetic (`₹575.30`):** `validate_response_grounding` flagged inline `gmv / orders` division when `aov` was not explicitly exposed in `get_margin_breakdown`. Exposing `aov`, `refund_rate_pct`, `cogs_share_pct`, and `applied_unit_assumptions` directly in `ai/tools.py` ensured every quoted figure exists verbatim in tool outputs.
3. **Adversarial Keyword Overlap:** Queries containing both an out-of-scope subject (`Blinkit`, `CAC`) and `"night"` initially bypassed strict abstention. Updated routing now triggers explicit abstention unless comparing explicitly against Zippto (in which case missing external data is still explicitly declared).

## 4. Known Limitations
- **Live OpenAI Evaluation Not Run in Sandbox:** Because `OPENAI_API_KEY` is not configured in the local environment, the 36-case suite evaluated `deterministic_verified` mode. When an API key is provided via `.env`, OpenAI function-calling handles open-ended phrasing flexibility while `validate_response_grounding` guarantees zero unverified numerical claims pass through.
