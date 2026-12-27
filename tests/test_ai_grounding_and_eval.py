"""Tests for AI numerical claim grounding validator, abstention, and tool accuracy."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ai.grounding import validate_response_grounding
from ai.copilot import NightOwlCopilot
from ai.tools import AnalyticalToolRegistry
from analytics.pipeline import run_full_pipeline


def test_grounding_validator_catches_fabricated_numbers_and_passes_verified():
    tool_outputs = [
        {"metrics": {"night_aov": 475.08, "day_aov": 575.30, "night_order_share_pct": 16.8904}}
    ]
    good = "Since launch, Night AOV is ₹475.08 vs Day AOV ₹575.30 (16.89% night share)."
    bad = "Since launch, Night AOV is ₹475.08 vs competitor Blinkit AOV ₹612.40 (91.2% growth)."

    g_good = validate_response_grounding(good, tool_outputs)
    g_bad = validate_response_grounding(bad, tool_outputs)

    assert g_good.grounded is True
    assert g_good.unverified_tokens == []
    assert g_bad.grounded is False
    assert any("612.40" in t or "91.2" in t for t in g_bad.unverified_tokens)


def test_copilot_abstention_and_tool_grounding_on_real_pipeline():
    ctx = run_full_pipeline(persist=False)
    copilot = NightOwlCopilot(AnalyticalToolRegistry(ctx))

    # Adversarial / unanswerable
    resp_unans = copilot.ask("What was Blinkit's night AOV and Zippto's corporate marketing CAC?")
    assert resp_unans.abstained is True
    assert "does not contain" in resp_unans.answer.lower()

    # Valid multi-step KPI + financial question
    resp_fin = copilot.ask("Why is night delivery losing money?")
    assert resp_fin.abstained is False
    assert "get_margin_breakdown" in resp_fin.tools_called
    assert resp_fin.grounding is not None
    assert resp_fin.grounding.grounded is True
    assert "-24.36" in resp_fin.answer
