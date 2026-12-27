"""Page 6: What-if Decision Studio (interactive unit-economics & break-even simulator)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from analytics.config import CANONICAL_CITIES
from analytics.scenarios import (
    ScenarioInputs,
    build_preset_scenarios,
    simulate_scenario,
)
from app.components.ui_cards import (
    KpiCardSpec,
    render_callout,
    render_kpi_grid,
    render_page_header,
    render_section_title,
)
from app.styles.theme import PALETTE, apply_plotly_theme


def _reset_scenario_state(default_waiver_pct: float = 53.69) -> None:
    defaults = {
        "sc_cities": list(CANONICAL_CITIES),
        "sc_active_stores": 4,
        "sc_vol_pct": 0,
        "sc_aov_pct": 0,
        "sc_fee": 25,
        "sc_waiver_pct": float(default_waiver_pct),
        "sc_rider_pct": 0,
        "sc_store_cost_pct": 0,
        "sc_pkg": 7.0,
    }
    for k, v in defaults.items():
        st.session_state[k] = v


def _apply_preset(preset_name: str, default_waiver_pct: float = 53.69) -> None:
    if preset_name == "Baseline (Observed)":
        _reset_scenario_state(default_waiver_pct)
    elif preset_name == "Base Case: End Free Delivery":
        _reset_scenario_state(default_waiver_pct)
        st.session_state["sc_fee"] = 25
        st.session_state["sc_waiver_pct"] = 0.0
        st.session_state["sc_vol_pct"] = -7
    elif preset_name == "City-Selective (BEN + MUM, 3 Stores/City)":
        _reset_scenario_state(default_waiver_pct)
        st.session_state["sc_cities"] = ["Bengaluru", "Mumbai"]
        st.session_state["sc_active_stores"] = 3
        st.session_state["sc_fee"] = 25
        st.session_state["sc_waiver_pct"] = 0.0
        st.session_state["sc_vol_pct"] = -7
    elif preset_name == "Optimistic (2 Stores/City + ₹29 Fee + AOV +10%)":
        _reset_scenario_state(default_waiver_pct)
        st.session_state["sc_active_stores"] = 2
        st.session_state["sc_fee"] = 29
        st.session_state["sc_waiver_pct"] = 0.0
        st.session_state["sc_vol_pct"] = -5
        st.session_state["sc_aov_pct"] = 10
    elif preset_name == "Downside (Rider +15%, Vol -10%)":
        _reset_scenario_state(default_waiver_pct)
        st.session_state["sc_rider_pct"] = 15
        st.session_state["sc_vol_pct"] = -10


def render(ctx: dict[str, Any], filters: dict[str, Any]) -> None:
    orders: pd.DataFrame = ctx["bundle"]["orders"]
    stores: pd.DataFrame = ctx["bundle"]["stores"]
    cost_params = ctx["bundle"]["cost_params"]
    method = filters["margin_method"]

    post_night = orders.loc[orders["is_post_launch"] & orders["is_night"]]
    default_waiver_pct = round(
        float((post_night["delivery_fee"] == 0).mean() * 100.0) if not post_night.empty else 0.0, 2
    )

    if "sc_cities" not in st.session_state:
        _reset_scenario_state(default_waiver_pct)

    render_page_header(
        "What-if Decision Studio",
        "Interactive financial scenario modeling with transparent unit-economics formulas and break-even sensitivity.",
        badges=[
            ("Hypothetical Assumptions Only", "violet"),
            (f"Method: {'A (22% Net GMV)' if method == 'method_a' else 'B (100% Refund Loss)'}", "cyan"),
        ],
        illustration_key="decision_studio",
    )

    render_callout(
        "Assumption Transparency Notice",
        "All outputs in this studio are <b>hypothetical sensitivity simulations</b> computed from deterministic unit-economics identities — "
        "<b>not</b> causal predictions or machine-learning forecasts. Volume elasticity to fee or store consolidation must be field-tested.",
        tone="warning",
        doodle_key="breakeven_sketch",
    )

    # Preset selector & reset row
    p_col1, p_col2 = st.columns([3.2, 0.8])
    with p_col1:
        preset_choice = st.selectbox(
            "Load Strategic Scenario Preset",
            [
                "Custom / Current Controls",
                "Baseline (Observed)",
                "Base Case: End Free Delivery",
                "City-Selective (BEN + MUM, 3 Stores/City)",
                "Optimistic (2 Stores/City + ₹29 Fee + AOV +10%)",
                "Downside (Rider +15%, Vol -10%)",
            ],
            key="sc_preset_select",
        )
        if preset_choice != "Custom / Current Controls" and st.button(
            "Apply Preset Assumptions", type="secondary"
        ):
            _apply_preset(preset_choice, default_waiver_pct)
            st.rerun()
    with p_col2:
        st.markdown("<div style='height:1.75rem'></div>", unsafe_allow_html=True)
        if st.button("Reset to Baseline", use_container_width=True):
            _reset_scenario_state(default_waiver_pct)
            st.rerun()

    # Interactive Controls
    with st.container():
        c1, c2, c3 = st.columns(3, gap="medium")
        with c1:
            sc_cities = st.multiselect(
                "Active Night Cities",
                options=list(CANONICAL_CITIES),
                key="sc_cities",
            )
            if not sc_cities:
                sc_cities = list(CANONICAL_CITIES)
            sc_stores = st.slider("Night-Enabled Stores / City", 1, 4, key="sc_active_stores")
            sc_vol = st.slider("Night Volume Change (%)", -40, 100, key="sc_vol_pct")

        with c2:
            sc_fee = st.slider("Night Delivery Fee (₹)", 0, 50, key="sc_fee")
            sc_waiver = st.slider(
                "Free-Delivery Waiver Share (%)", 0.0, 100.0, step=0.01, key="sc_waiver_pct"
            )
            sc_aov = st.slider("Night AOV Change (%)", -25, 50, key="sc_aov_pct")

        with c3:
            sc_rider = st.slider("Rider Cost Change (%)", -30, 40, key="sc_rider_pct")
            sc_store_cost = st.slider("Store Night Cost Change (%)", -50, 30, key="sc_store_cost_pct")
            sc_pkg = st.number_input(
                "Packaging Cost / Order (₹)", min_value=0.0, max_value=25.0, step=0.5, key="sc_pkg"
            )

    sim_inputs = ScenarioInputs(
        name="Simulated Scenario",
        cities=tuple(sc_cities),
        volume_multiplier=1.0 + sc_vol / 100.0,
        aov_multiplier=1.0 + sc_aov / 100.0,
        delivery_fee_inr=float(sc_fee),
        free_delivery_share=sc_waiver / 100.0,
        rider_cost_multiplier=1.0 + sc_rider / 100.0,
        packaging_cost_inr=float(sc_pkg),
        night_store_cost_multiplier=1.0 + sc_store_cost / 100.0,
        active_stores_per_city=sc_stores,
        margin_method=method,
    )
    sim = simulate_scenario(orders, stores, cost_params, sim_inputs)

    render_kpi_grid(
        [
            KpiCardSpec(
                label="Simulated 8W Contribution Margin",
                value=f"₹{sim['projected_cm_8w']:,.0f}",
                delta=f"Δ ₹{sim['cm_delta_vs_baseline_8w']:+,.0f} vs base",
                subtitle=f"Baseline (selected cities): ₹{sim['baseline_8w_cm']:,.0f}",
                tone="pos" if sim["projected_cm_8w"] >= 0 else "neg",
                accent=PALETTE["green"] if sim["projected_cm_8w"] >= 0 else PALETTE["red"],
            ),
            KpiCardSpec(
                label="Simulated CM / Order",
                value=f"₹{sim['projected_cm_per_order']:,.2f}",
                delta=f"Var CM: ₹{sim['projected_variable_cm_per_order']:,.2f}/ord",
                subtitle=f"Baseline: ₹{sim['baseline_cm_per_order']:,.2f}/ord",
                tone="pos" if sim["projected_cm_per_order"] >= 0 else "neg",
                accent=PALETTE["violet"],
            ),
            KpiCardSpec(
                label="Store-Night Density vs Break-Even",
                value=f"{sim['orders_per_store_night']:.1f} / night",
                delta=f"Break-even: {sim['breakeven_orders_per_store_night']:.1f}",
                subtitle=f"{sim['projected_store_nights']} total store-nights",
                tone="pos" if sim["orders_per_store_night"] >= sim["breakeven_orders_per_store_night"] else "neg",
                accent=PALETTE["cyan"],
            ),
            KpiCardSpec(
                label="Annualized Linear Run-Rate (52W)",
                value=f"₹{sim['projected_cm_annualized_run_rate']:,.0f}",
                delta=f"{sim['projected_orders_8w']:,.0f} orders / 8W",
                subtitle="Linear extrapolation (hypothetical)",
                tone="pos" if sim["projected_cm_annualized_run_rate"] >= 0 else "neg",
                accent=PALETTE["amber"],
            ),
        ]
    )

    col1, col2 = st.columns(2, gap="large")

    with col1:
        render_section_title("Strategic Presets Comparison (8-Week Night Contribution Margin)", icon_key="sliders")
        presets_df = build_preset_scenarios(orders, stores, cost_params, margin_method=method)
        short_names = [
            "Baseline (8W)",
            "Base: End Subsidy",
            "City-Selective (BEN+MUM)",
            "Optimistic (2 Stores, ₹29)",
            "Downside (Rider +15%)",
        ]
        y_names = short_names if len(presets_df) == len(short_names) else presets_df["scenario_name"]
        min_cm = float(presets_df["projected_cm_8w"].min())
        max_cm = float(presets_df["projected_cm_8w"].max())
        fig_pre = go.Figure()
        fig_pre.add_trace(
            go.Bar(
                x=presets_df["projected_cm_8w"],
                y=y_names,
                orientation="h",
                marker_color=[PALETTE["green"] if v >= 0 else PALETTE["red"] for v in presets_df["projected_cm_8w"]],
                text=[f"₹{v/1000:,.0f}K" for v in presets_df["projected_cm_8w"]],
                textposition="outside",
                cliponaxis=False,
                customdata=presets_df["projected_cm_per_order"],
                hovertemplate="%{y}<br>8W CM: ₹%{x:,.0f}<br>CM/Ord: ₹%{customdata:,.2f}<extra></extra>",
            )
        )
        fig_pre.add_vrect(
            x0=0,
            x1=max(max_cm * 1.45, 1_450_000),
            fillcolor="rgba(16, 185, 129, 0.10)",
            line_width=0,
            annotation_text="Profitable Zone",
            annotation_position="top right",
            annotation_font=dict(color="#6EE7B7", size=10.5),
        )
        fig_pre.add_vline(x=0, line_color="#22D3EE", line_width=1.4, line_dash="dot")
        apply_plotly_theme(fig_pre, height=380)
        fig_pre.update_xaxes(
            title_text="Projected 8-Week Night Contribution Margin (₹)",
            range=[min(min_cm * 1.65, -1_750_000), max(max_cm * 1.45, 1_450_000)],
        )
        st.plotly_chart(fig_pre, use_container_width=True)

    with col2:
        render_section_title("Sensitivity Surface: Night Delivery Fee vs Stores / City (8W CM ₹)", icon_key="breakeven")
        fees = [0, 15, 25, 29, 35]
        store_counts = [4, 3, 2, 1]
        z_mat = []
        for st_cnt in store_counts:
            row_vals = []
            for f_val in fees:
                s_res = simulate_scenario(
                    orders,
                    stores,
                    cost_params,
                    ScenarioInputs(
                        cities=tuple(sc_cities),
                        volume_multiplier=1.0 + sc_vol / 100.0,
                        aov_multiplier=1.0 + sc_aov / 100.0,
                        delivery_fee_inr=float(f_val),
                        free_delivery_share=0.0 if f_val > 0 else 1.0,
                        rider_cost_multiplier=1.0 + sc_rider / 100.0,
                        packaging_cost_inr=float(sc_pkg),
                        night_store_cost_multiplier=1.0 + sc_store_cost / 100.0,
                        active_stores_per_city=st_cnt,
                        margin_method=method,
                    ),
                )
                row_vals.append(round(s_res["projected_cm_8w"] / 1000.0, 1))
            z_mat.append(row_vals)

        fig_hm = px.imshow(
            z_mat,
            x=[f"₹{f} Fee (0% Waiver)" for f in fees],
            y=[f"{s} Stores/City" for s in store_counts],
            text_auto=".0f",
            color_continuous_scale="RdYlGn",
            color_continuous_midpoint=0,
            aspect="auto",
        )
        fig_hm.update_traces(xgap=3, ygap=3)
        apply_plotly_theme(fig_hm, height=380)
        fig_hm.update_coloraxes(colorbar_title="CM (₹K)")
        st.plotly_chart(fig_hm, use_container_width=True)
