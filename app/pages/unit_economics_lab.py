"""Page 2: Unit Economics Lab (Night vs Day P&L waterfall, store-night allocation, and reconciliation)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from analytics.profitability import (
    build_store_night_spine,
    compute_night_vs_day_profitability,
    compute_profitability_driver_bridge,
    compute_store_night_profitability,
)
from app.components.ui_cards import (
    KpiCardSpec,
    render_callout,
    render_kpi_grid,
    render_page_header,
    render_section_title,
    render_story_panel,
)
from app.styles.theme import PALETTE, apply_plotly_theme


def render(ctx: dict[str, Any], filters: dict[str, Any]) -> None:
    orders: pd.DataFrame = ctx["bundle"]["orders"]
    stores: pd.DataFrame = ctx["bundle"]["stores"]
    cost_params = ctx["bundle"]["cost_params"]

    cities = filters["cities"]
    method = filters["margin_method"]
    start_dt, end_dt = filters["date_range"]

    prof = compute_night_vs_day_profitability(
        orders, stores, cost_params, cities=cities, start_date=start_dt, end_date=end_dt
    )
    bridge = compute_profitability_driver_bridge(prof, cost_params)
    spine = build_store_night_spine(
        orders, stores, cost_params, cities=cities, start_date=start_dt, end_date=end_dt
    )
    store_df = compute_store_night_profitability(orders, stores, cost_params, cities=cities)

    n = prof["night"]
    d = prof["day"]
    cm_key = "cm_per_order_a" if method == "method_a" else "cm_per_order_b"
    tot_key = (
        "contribution_margin_method_a"
        if method == "method_a"
        else "contribution_margin_method_b"
    )
    nr_key = "net_revenue_per_order_a" if method == "method_a" else "net_revenue_per_order_b"
    vcm_key = "variable_cm_per_order_a" if method == "method_a" else "variable_cm_per_order_b"
    be_key = (
        "breakeven_orders_per_store_night_a"
        if method == "method_a"
        else "breakeven_orders_per_store_night_b"
    )

    render_page_header(
        "Unit Economics Lab",
        "Deep P&L decomposition from Gross GMV through variable fulfillment costs and night fixed store overhead.",
        badges=[
            (f"Store-Nights: {n['store_nights']:,} (Zero-Order: {n['zero_order_store_nights']})", "cyan"),
            (f"Break-Even: {prof[be_key]:.1f} ord/store-night", "violet"),
            (f"Actual: {prof['actual_orders_per_store_night']:.1f} ord/store-night", "neutral"),
        ],
        illustration_key="unit_economics",
    )

    render_kpi_grid(
        [
            KpiCardSpec(
                label="Night Variable CM / Order",
                value=f"₹{n[vcm_key]:,.2f}",
                delta="Positive before fixed cost",
                subtitle=f"Net Rev ₹{n[nr_key]:,.2f} - Rider ₹{n['rider_cost_per_order']:.0f} - Pkg ₹{n['packaging_cost_per_order']:.0f}",
                tone="pos" if n[vcm_key] > 0 else "neg",
                accent=PALETTE["cyan"],
            ),
            KpiCardSpec(
                label="Night Fixed Store Overhead",
                value=f"₹{n['night_store_cost_per_order']:,.2f}/ord",
                delta=f"₹{n['night_store_cost_inr']:,.0f} total",
                subtitle=f"{n['store_nights']:,} store-nights x ₹{cost_params.night_store_cost_per_store_per_night_inr:,.0f}",
                tone="warn",
                accent=PALETTE["amber"],
            ),
            KpiCardSpec(
                label="Night Contribution Margin",
                value=f"₹{n[cm_key]:,.2f}/ord",
                delta=f"₹{n[tot_key]:,.2f} total",
                subtitle=f"Method B sensitivity: ₹{n['cm_per_order_b']:,.2f}/ord",
                tone="neg" if n[cm_key] < 0 else "pos",
                accent=PALETTE["red"] if n[cm_key] < 0 else PALETTE["green"],
            ),
            KpiCardSpec(
                label="Day Contribution Margin",
                value=f"₹{d[cm_key]:,.2f}/ord",
                delta=f"₹{d[tot_key]:,.2f} total",
                subtitle=f"Method B sensitivity: ₹{d['cm_per_order_b']:,.2f}/ord",
                tone="pos",
                accent=PALETTE["green"],
            ),
        ]
    )

    render_callout(
        "Core Unit Economics Insight: Night Orders Are Variable-Margin Positive, Fixed-Overhead Negative",
        f"Every night order contributes <b>+₹{n[vcm_key]:,.2f}</b> before store fixed rent/staffing — meaning night delivery is NOT inherently unviable at the basket level. "
        f"However, spreading <b>₹{cost_params.night_store_cost_per_store_per_night_inr:,.0f}/store-night</b> across only <b>{prof['actual_orders_per_store_night']:.1f} orders/store-night</b> "
        f"(vs <b>{prof[be_key]:.1f}</b> needed to break even) produces a <b>₹{n['night_store_cost_per_order']:,.2f}/order</b> fixed-cost burden.",
        tone="info",
        doodle_key="margin_bridge",
    )
    render_story_panel(
        "unit_story",
        "Store Density Leverage: Fixed ₹2,300/store-night overhead falls from ₹101.80/order in Hyderabad to ₹51.16/order in Bengaluru as nightly store throughput doubles.",
    )

    col1, col2 = st.columns([1.15, 0.95], gap="large")

    with col1:
        render_section_title("Day-to-Night Contribution Margin Bridge (₹ / Order, Method A)", icon_key="ledger")
        short_labels = [
            "Day CM",
            "Lower AOV",
            "Discounts",
            "Refunds",
            "Fee Waiver",
            "Rider Cost",
            "Packaging",
            "Store Fixed",
            "Night CM",
        ]
        x_labels = short_labels if len(bridge) == len(short_labels) else bridge["driver"].tolist()
        measures = ["absolute"] + ["relative"] * (len(bridge) - 2) + ["total"]
        fig_wf = go.Figure(
            go.Waterfall(
                orientation="v",
                measure=measures,
                x=x_labels,
                y=bridge["impact_inr_per_order"],
                text=[f"₹{v:+.1f}" if m == "relative" else f"₹{v:.1f}" for v, m in zip(bridge["impact_inr_per_order"], measures)],
                textposition="outside",
                cliponaxis=False,
                increasing=dict(marker=dict(color=PALETTE["green"])),
                decreasing=dict(marker=dict(color=PALETTE["red"])),
                totals=dict(marker=dict(color=PALETTE["violet"])),
                connector=dict(line=dict(color="rgba(148,163,184,0.3)")),
                hovertext=bridge["driver"],
            )
        )
        apply_plotly_theme(fig_wf, height=430)
        fig_wf.update_yaxes(title_text="₹ per Delivered Order", range=[-55, 120])
        fig_wf.update_xaxes(tickangle=-30)
        st.plotly_chart(fig_wf, use_container_width=True)

    with col2:
        render_section_title("Night vs Day Per-Order Economics Comparison")
        comp_cats = [
            "Net Revenue",
            "Rider Cost",
            "Packaging",
            "Store Fixed Cost",
            "Contribution Margin",
        ]
        night_vals = [
            n[nr_key],
            -n["rider_cost_per_order"],
            -n["packaging_cost_per_order"],
            -n["night_store_cost_per_order"],
            n[cm_key],
        ]
        day_vals = [
            d[nr_key],
            -d["rider_cost_per_order"],
            -d["packaging_cost_per_order"],
            0.0,
            d[cm_key],
        ]
        fig_cmp = go.Figure()
        fig_cmp.add_trace(
            go.Bar(
                name="Night (00–04 IST)",
                x=comp_cats,
                y=night_vals,
                marker_color=PALETTE["violet"],
                text=[f"₹{v:+,.0f}" for v in night_vals],
                textposition="outside",
                textfont=dict(color="#DDD6FE", size=10.5),
                cliponaxis=False,
            )
        )
        fig_cmp.add_trace(
            go.Bar(
                name="Day (04–24 IST)",
                x=comp_cats,
                y=day_vals,
                marker_color=PALETTE["cyan"],
                text=[f"₹{v:+,.0f}" for v in day_vals],
                textposition="outside",
                textfont=dict(color="#A5F3FC", size=10.5),
                cliponaxis=False,
            )
        )
        fig_cmp.add_hline(y=0, line_color="#94A3B8", line_width=1.2)
        apply_plotly_theme(fig_cmp, height=430)
        fig_cmp.update_layout(barmode="group")
        fig_cmp.update_yaxes(title_text="₹ per Delivered Order", range=[-95, 168])
        st.plotly_chart(fig_cmp, use_container_width=True)

    render_section_title("Store-Night Volume Distribution vs Break-Even Threshold (All 16 Night Stores)", icon_key="store")
    fig_hist = go.Figure()
    for city, col in [
        ("Bengaluru", PALETTE["green"]),
        ("Mumbai", PALETTE["cyan"]),
        ("Gurugram", PALETTE["amber"]),
        ("Hyderabad", PALETTE["red"]),
    ]:
        sub = spine.loc[spine["city"] == city]
        if not sub.empty:
            fig_hist.add_trace(
                go.Histogram(
                    x=sub["order_count"],
                    name=city,
                    opacity=0.74,
                    marker_color=col,
                    nbinsx=25,
                )
            )
    if np.isfinite(prof[be_key]):
        fig_hist.add_vrect(
            x0=prof[be_key],
            x1=72,
            fillcolor="rgba(16, 185, 129, 0.11)",
            line_width=0,
            annotation_text="Profitable Zone",
            annotation_position="top right",
            annotation_font=dict(color="#6EE7B7", size=10.5),
        )
        fig_hist.add_vline(
            x=prof[be_key],
            line_dash="dash",
            line_color="#FBBF24",
            line_width=1.8,
            annotation_text=f"Blended Break-Even ({prof[be_key]:.1f} ord/night)",
            annotation_position="top left",
            annotation_font=dict(color="#FDE68A", size=11),
        )
    apply_plotly_theme(fig_hist, height=340)
    fig_hist.update_layout(barmode="overlay")
    fig_hist.update_xaxes(title_text="Night Orders per Store-Night")
    fig_hist.update_yaxes(title_text="Store-Nights Count")
    st.plotly_chart(fig_hist, use_container_width=True)

    render_section_title("Store-Level Night P&L Breakdown (All Night-Enabled Stores)")
    st_disp = store_df[
        [
            "store_id",
            "city",
            "night_orders",
            "orders_per_night",
            "aov",
            "variable_cm_per_order_a",
            "night_store_cost_inr",
            "cm_a",
            "cm_per_order_a",
            "cm_per_order_b",
        ]
    ].rename(
        columns={
            "store_id": "Store ID",
            "city": "City",
            "night_orders": "Night Orders",
            "orders_per_night": "Orders / Night",
            "aov": "Night AOV (₹)",
            "variable_cm_per_order_a": "Var CM/Ord (₹)",
            "night_store_cost_inr": "Fixed Store Cost (₹)",
            "cm_a": "Total CM (Method A, ₹)",
            "cm_per_order_a": "CM/Ord (Method A, ₹)",
            "cm_per_order_b": "CM/Ord (Method B, ₹)",
        }
    )
    st.dataframe(
        st_disp.style.format(
            {
                "Night Orders": "{:,}",
                "Orders / Night": "{:.1f}",
                "Night AOV (₹)": "₹{:,.2f}",
                "Var CM/Ord (₹)": "₹{:,.2f}",
                "Fixed Store Cost (₹)": "₹{:,.0f}",
                "Total CM (Method A, ₹)": "₹{:,.2f}",
                "CM/Ord (Method A, ₹)": "₹{:,.2f}",
                "CM/Ord (Method B, ₹)": "₹{:,.2f}",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

    render_section_title("Automated Accounting Reconciliation Status")
    checks = [c for c in ctx["validations"] if c.category in {"Financial Integrity", "Cost Allocation", "Reproducibility"}]
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Check": c.name,
                    "Status": "PASS" if c.passed else "FAIL",
                    "Expected": c.expected,
                    "Observed": c.actual,
                    "Detail": c.details,
                }
                for c in checks
            ]
        ),
        use_container_width=True,
        hide_index=True,
    )
