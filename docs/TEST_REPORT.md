# Automated QA & Test Report — NightOwl Intelligence

**Command Executed:** `py -3.11 -m pytest d:\ACCIO\tests -v`  
**Result:** **12 / 12 Passed** (`73.18s`)  
**Pipeline Reconciliation:** `8 / 8` Automated Integrity & DuckDB SQL Parity Checks Passed (`scripts/setup_data.py`)

---

## 1. Test Suite Coverage & Observed Results

| Test Module & Case | Scope & Fixture Type | Result |
|---|---|---|
| `test_cleaning_and_timezones.py::test_normalize_timestamps_handles_utc_and_ist_boundaries` | Synthetic boundary fixture (`23:59:59`, `00:00:00`, `03:59:59`, `04:00:00` IST + already-IST non-double-shift) | **PASSED** |
| `test_cleaning_and_timezones.py::test_city_normalization_maps_all_known_variants` | All raw spellings (`BLR`, `Bangalore`, `Bombay`, `Gurgaon`, `Hyd`, whitespace/case variants) | **PASSED** |
| `test_cleaning_and_timezones.py::test_duplicate_detection_separates_normalized_equivalent_from_true_conflicts` | Synthetic exact + normalized duplicates vs `ValueError` raised on true GMV conflicts | **PASSED** |
| `test_cleaning_and_timezones.py::test_refund_linkage_prevents_6h_timestamp_cross_daypart_error` | Synthetic `+6h` refund fixture crossing `20:00 -> 02:00` and `01:00 -> 07:00` boundaries | **PASSED** |
| `test_financial_and_cost_allocation.py::test_zero_order_store_nights_and_method_a_vs_b_exact_math` | Independent hand-computed fixture (`2` night stores × `2` nights with `2` zero-order store-nights, Method A vs Method B) | **PASSED** |
| `test_experiment_and_scenarios.py::test_experiment_itt_uses_all_assigned_users_including_zero_order_users` | Independent ITT fixture proving zero-order inclusion (`+50%` ITT lift vs `-25%` naive buyer-only trap) | **PASSED** |
| `test_experiment_and_scenarios.py::test_scenario_simulation_exact_sensitivity_math` | Hand-computed baseline (`-₹2,200`) vs 4→2 store consolidation (`+₹2,400`) & break-even check | **PASSED** |
| `test_ai_grounding_and_eval.py::test_grounding_validator_catches_fabricated_numbers_and_passes_verified` | Verifies `validate_response_grounding` flags fabricated competitor/growth numbers | **PASSED** |
| `test_ai_grounding_and_eval.py::test_copilot_abstention_and_tool_grounding_on_real_pipeline` | Verifies explicit abstention on Blinkit/CAC & `100%` grounding on real pipeline query | **PASSED** |
| `test_pipeline_regression.py::test_all_validation_checks_pass` | Full `340,249`-row dataset: `8/8` conservation, FK, store-night spine, and DuckDB parity checks | **PASSED** |
| `test_pipeline_regression.py::test_all_12_challenge_answers_regression` | Exact regression assertions across all 12 challenge questions (Q1–Q12) | **PASSED** |
| `test_pipeline_regression.py::test_streamlit_all_8_pages_smoke` | `streamlit.testing.v1.AppTest` renders all 8 dashboard pages with zero uncaught exceptions | **PASSED** |

---

## 2. Known Limitations & Test Scope Notes
- `test_streamlit_all_8_pages_smoke` verifies clean server-side execution of all 8 Streamlit pages under `AppTest`; visual rendering, responsive breakpoints, and interactive widget behaviors are separately validated in live browser review.
- `test_copilot_abstention_and_tool_grounding_on_real_pipeline` and `ai/evaluation.py` executed in `deterministic_verified` mode (`OPENAI_API_KEY` unset in sandbox).
- CI workflow `.github/workflows/ci.yml` executes `setup_data.py`, `pytest tests -v`, and `python ai/evaluation.py` on every push and pull request.
