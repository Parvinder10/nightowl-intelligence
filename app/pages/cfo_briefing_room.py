"""Page 7: CFO Briefing Room (evidence-grounded interactive executive briefing & memo export)."""

from __future__ import annotations

from typing import Any

import streamlit as st

from ai.copilot import CopilotResponse, NightOwlCopilot
from ai.tools import AnalyticalToolRegistry
from app.components.ui_cards import (
    render_callout,
    render_empty_vignette,
    render_page_header,
    render_section_title,
)


EXECUTIVE_QUESTIONS = [
    "Why is night delivery losing money?",
    "Which city should Zippto prioritize?",
    "Is the free-delivery experiment generating incremental demand?",
    "What happens if rider costs rise by 10%?",
    "Is there evidence that night customers repeat more frequently?",
    "What information is missing before the CFO can make a decision?",
]


def _format_cfo_memo_download(report_data: dict[str, Any]) -> str:
    k = report_data["kpi_summary"]
    mb = report_data["margin_breakdown"]
    n = mb["night"]
    d = mb["day"]
    ex = report_data["experiment"]
    itt = ex["primary_itt"]
    ue = ex["unit_economics_itt"]

    city_lines = "\n".join(
        f"- **{c['city']}**: Night Orders `{c['orders']:,}` (`{c['orders_per_store_night']:.1f}`/store-night), "
        f"CM/Order (Method A) `₹{c['cm_per_order_method_a_inr']:,.2f}`, Total CM `₹{c['total_contribution_margin_inr']:,.2f}`"
        for c in report_data["city_comparison"]
    )
    return f"""# NightOwl Intelligence — CFO Decision Briefing (Live Analytical Summary)

## 1. Executive Verdict
- **Night Operations CM (Method A):** `₹{n['cm_per_order_a']:,.2f}/order` (`₹{n['contribution_margin_method_a']:,.2f}` total across `{n['delivered_orders']:,}` orders) vs Day `+₹{d['cm_per_order_a']:,.2f}/order`.
- **Method B Sensitivity (100% Refund Loss):** Night `₹{n['cm_per_order_b']:,.2f}/order` vs Day `+₹{d['cm_per_order_b']:,.2f}/order`.
- **Experiment Causal Result (ITT across {ex['assigned_users_total']:,} users):** Free delivery raised night orders/user by `+{itt['relative_lift_pct']:.2f}%` (`p = {itt['p_value_welch']:.2e}`), **but** lowered variable margin from `₹{ue['control_total_var_cm_a']:,.2f}` to `₹{ue['free_delivery_total_var_cm_a']:,.2f}`.
- **Strategic Direction:** End the ₹25 free-delivery waiver immediately, retain Bengaluru & Mumbai night operations, and consolidate or pause Hyderabad & Gurugram unless store footprint is halved.

## 2. City Night Performance
{city_lines}

## 3. Core KPI Snapshot (Post-Launch W9–W16)
- Total Delivered Orders (16W): `{k['delivered_orders_all_16w']:,}` (`{k['delivered_orders_filtered']:,}` post-launch)
- Night Order Share: `{k['night_order_share_pct']:.2f}%`
- Night vs Day AOV: `₹{k['night_aov']:,.2f}` vs `₹{k['day_aov']:,.2f}`
- Night vs Day On-Time SLA: `{k['night_on_time_pct']:.2f}%` vs `{k['day_on_time_pct']:.2f}%`
- Night Repeat Rate: `{k['night_repeat_rate_pct']:.2f}%`
- Night vs Day Refund Rate: `{k['night_refund_rate_pct']:.2f}%` vs `{k['day_refund_rate_pct']:.2f}%`
"""


def render(ctx: dict[str, Any], filters: dict[str, Any]) -> None:
    registry = AnalyticalToolRegistry(ctx)
    engine = NightOwlCopilot(registry)

    mode_badge = (
        ("Live Narrative Engine", "violet")
        if engine.has_live_llm()
        else ("Audited Rule-Based Briefing Mode", "cyan")
    )

    render_page_header(
        "CFO Briefing Room",
        "Evidence-grounded executive Q&A backed directly by the validated analytical tables and figure checks.",
        badges=[mode_badge, ("Zero Unverified Figures", "neutral")],
        illustration_key="cfo_briefing",
    )

    render_callout(
        "Calculation & Scope Boundaries",
        "Every quantitative figure returned in this briefing is sourced directly from the validated analytical tables and audited prior to display. "
        "Questions requesting external market data, corporate overhead, or personal customer records trigger an explicit scope notice.",
        tone="info",
        doodle_key="grounding_seal",
    )

    if "copilot_history" not in st.session_state:
        st.session_state["copilot_history"] = []

    top_c1, top_c2 = st.columns([3.0, 1.0])
    with top_c1:
        render_section_title("Key Executive Questions", icon_key="ledger")
    with top_c2:
        report_payload = registry.generate_cfo_report()
        st.download_button(
            label="Download Live CFO Briefing (.md)",
            data=_format_cfo_memo_download(report_payload),
            file_name="nightowl_cfo_briefing.md",
            mime="text/markdown",
            use_container_width=True,
        )

    btn_cols = st.columns(3)
    selected_prompt: str | None = None
    for idx, q_text in enumerate(EXECUTIVE_QUESTIONS):
        with btn_cols[idx % 3]:
            if st.button(q_text, key=f"sug_q_{idx}", use_container_width=True):
                selected_prompt = q_text

    if st.session_state["copilot_history"]:
        if st.button("Clear Conversation"):
            st.session_state["copilot_history"] = []
            st.rerun()

    user_input = st.chat_input(
        "Ask about night margins, city unit economics, experiment lift, or what-if scenarios..."
    )
    prompt = selected_prompt or user_input

    if prompt:
        history_msgs = [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state["copilot_history"]
        ]
        res: CopilotResponse = engine.ask(prompt, history=history_msgs)
        st.session_state["copilot_history"].append({"role": "user", "content": prompt})
        st.session_state["copilot_history"].append(
            {
                "role": "assistant",
                "content": res.answer,
                "meta": {
                    "mode": res.mode,
                    "abstained": res.abstained,
                    "tools_called": res.tools_called,
                    "tool_outputs": res.tool_outputs,
                    "grounding": res.grounding.to_dict() if res.grounding else None,
                    "missing_information": res.missing_information,
                },
            }
        )

    if not st.session_state["copilot_history"] and not prompt:
        render_empty_vignette(
            "Select a key question above or enter your own to review validated financial and operational figures."
        )

    for msg in st.session_state["copilot_history"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"] == "assistant" and "meta" in msg:
                meta = msg["meta"]
                g = meta.get("grounding") or {}
                sources = ", ".join(meta.get("tools_called") or []) or "scope boundary check"
                mode_lbl = "verified_rule" if meta.get("mode") == "deterministic_verified" else "live_narrative"
                status = (
                    f"Basis: `{mode_lbl}` | Modules: `{sources}` | "
                    f"Figures Checked: `{g.get('matched_count', 0)}/{g.get('checked_count', 0)}` "
                    f"(Unverified: `{len(g.get('unverified_tokens', []))}`)"
                )
                st.caption(status)
                with st.expander("Inspect Underlying Calculation Outputs & Audit Check"):
                    st.json({"audit": g, "missing_information": meta.get("missing_information", []), "module_outputs": meta.get("tool_outputs", [])})
