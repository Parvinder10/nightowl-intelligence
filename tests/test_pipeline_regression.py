"""End-to-end regression tests for all 12 challenge answers, SQL parity, and Streamlit UI smoke test."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from analytics.pipeline import run_full_pipeline


@pytest.fixture(scope="module")
def pipeline_ctx():
    return run_full_pipeline(persist=True)


def test_all_validation_checks_pass(pipeline_ctx):
    for chk in pipeline_ctx["validations"]:
        assert chk.passed, f"Validation failed: {chk.name} -> {chk.actual} vs {chk.expected}"


def test_all_12_challenge_answers_regression(pipeline_ctx):
    by_id = {a["question_id"]: a for a in pipeline_ctx["challenge_answers"]}

    # Q1: Delivered orders (16 weeks)
    assert by_id["Q1"]["value"] == 316981

    # Q2: Net GMV city ranking
    q2_cities = [r["city"] for r in by_id["Q2"]["value"]]
    assert q2_cities == ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"]
    assert by_id["Q2"]["value"][0]["net_gmv"] == pytest.approx(32123771.74, abs=0.05)

    # Q3: Night order share
    assert by_id["Q3"]["value"] == pytest.approx(16.8904, abs=0.01)

    # Q4: AOV
    assert by_id["Q4"]["value"]["night_aov"] == pytest.approx(475.08, abs=0.02)
    assert by_id["Q4"]["value"]["day_aov"] == pytest.approx(575.30, abs=0.02)

    # Q5: On-time %
    assert by_id["Q5"]["value"]["night_on_time_pct"] == pytest.approx(80.31, abs=0.02)
    assert by_id["Q5"]["value"]["day_on_time_pct"] == pytest.approx(66.58, abs=0.02)

    # Q6: Contribution margin per order (Method A & Method B sensitivity)
    assert by_id["Q6"]["value"]["night_cm_per_order_method_a"] == pytest.approx(-24.36, abs=0.02)
    assert by_id["Q6"]["value"]["day_cm_per_order_method_a"] == pytest.approx(94.88, abs=0.02)
    assert by_id["Q6"]["value"]["night_cm_per_order_method_b"] == pytest.approx(-34.44, abs=0.02)
    assert by_id["Q6"]["value"]["day_cm_per_order_method_b"] == pytest.approx(86.76, abs=0.02)

    # Q7: Most negative night city
    assert by_id["Q7"]["value"][0]["city"] == "Hyderabad"
    assert by_id["Q7"]["value"][0]["cm_per_order_a"] == pytest.approx(-54.67, abs=0.02)

    # Q8: Night repeat rate
    assert by_id["Q8"]["value"] == pytest.approx(85.7159, abs=0.02)

    # Q9: Refund rate
    assert by_id["Q9"]["value"]["night_refund_rate_pct"] == pytest.approx(2.7188, abs=0.01)
    assert by_id["Q9"]["value"]["day_refund_rate_pct"] == pytest.approx(1.8104, abs=0.01)

    # Q10 & Q11: Audit counts
    assert by_id["Q10"]["value"] == 3702
    assert by_id["Q11"]["value"] == 102224

    # Q12: Experiment ITT
    assert by_id["Q12"]["value"]["control_orders_per_user"] == pytest.approx(0.650129, abs=1e-4)
    assert by_id["Q12"]["value"]["free_delivery_orders_per_user"] == pytest.approx(0.746706, abs=1e-4)
    assert by_id["Q12"]["value"]["relative_lift_pct"] == pytest.approx(14.85, abs=0.05)


def test_streamlit_all_8_pages_smoke():
    """Verify every page in the Streamlit app renders cleanly with zero uncaught exceptions."""
    at = AppTest.from_file(str(PROJECT_ROOT / "app" / "main.py"), default_timeout=45)
    at.run()
    assert not at.exception, f"Landing page raised exception: {at.exception}"

    page_names = [
        "Executive Command Center",
        "Unit Economics Lab",
        "City Intelligence",
        "Experimentation Lab",
        "Customer Intelligence",
        "What-if Decision Studio",
        "AI CFO Briefing Room",
        "Data Quality Lab",
    ]
    for pname in page_names:
        at.sidebar.radio[0].set_value(pname)
        at.run()
        assert not at.exception, f"Page '{pname}' raised exception: {at.exception}"
