"""Page 3: City Intelligence (city comparison, cost drivers, hourly night mix, and operational levers)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from analytics.metrics import compute_city_net_gmv_ranking, compute_hourly_profile
from analytics.profitability import compute_city_profitability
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

    method = filters["margin_method"]
    start_dt, end_dt = filters["date_range"]
    cm_key = "cm_per_order_a" if method == "method_a" else "cm_per_order_b"
    vcm_key = "variable_cm_per_order_a" if method == "method_a" else "variable_cm_per_order_b"

    city_night = compute_city_profitability(
        orders, stores, cost_params, daypart="Night", start_date=start_dt, end_date=end_dt
    )
    city_day = compute_city_profitability(
        orders, stores, cost_params, daypart="Day", start_date=start_dt, end_date=end_dt
    )
    city_gmv = compute_city_net_gmv_ranking(orders, post_launch_only=True)

    worst = city_night.iloc[0]
    best = city_night.iloc[-1]

    render_page_header(
        "City Intelligence",
        "City-by-city operational density, cost drivers, hourly demand shape, and targeted expansion vs consolidation priorities.",
        badges=[
            ("4 Cities x 7 Stores (4 Night-Enabled/City)", "violet"),
            ("No Fabricated Coordinates", "cyan"),
        ],
        illustration_key="city_intelligence",
    )

    render_kpi_grid(
        [
            KpiCardSpec(
                label="#1 Net GMV City (All Dayparts)",
                value=str(city_gmv.iloc[0]["city"]),
                delta=f"₹{city_gmv.iloc[0]['net_gmv']:,.0f}",
                subtitle=f"{int(city_gmv.iloc[0]['delivered_orders']):,} orders",
                tone="pos",
                accent=PALETTE["green"],
            ),
            KpiCardSpec(
                label="Best Night Unit Economics",
                value=str(best["city"]),
                delta=f"₹{best[cm_key]:,.2f}/ord",
                subtitle=f"{best['orders_per_store_night']:.1f} orders/store-night",
                tone="warn" if best[cm_key] < 0 else "pos",
                accent=PALETTE["cyan"],
            ),
            KpiCardSpec(
                label="Worst Night Unit Economics",
                value=str(worst["city"]),
                delta=f"₹{worst[cm_key]:,.2f}/ord",
                subtitle=f"{worst['orders_per_store_night']:.1f} orders/store-night",
                tone="neg",
                accent=PALETTE["red"],
            ),
            KpiCardSpec(
                label="Density Spread (BEN vs HYD)",
                value=f"{best['orders_per_store_night'] / max(worst['orders_per_store_night'], 0.1):.2f}x",
                delta=f"₹{best['night_store_cost_per_order']:.0f} vs ₹{worst['night_store_cost_per_order']:.0f} fixed/ord",
                subtitle="Same ₹2,300/night store cost",
                tone="neu",
                accent=PALETTE["violet"],
            ),
        ]
    )

    col1, col2 = st.columns([1.05, 0.95], gap="large")

    with col1:
        render_section_title("Store-Night Density vs Variable Margin (with ₹2,300 Break-Even Curve)", icon_key="network")
        x_curve = np.linspace(18, 60, 120)
        y_be = cost_params.night_store_cost_per_store_per_night_inr / x_curve

        fig_q = go.Figure()
        fig_q.add_vrect(
            x0=18,
            x1=35,
            fillcolor="rgba(244, 63, 94, 0.08)",
            line_width=0,
            annotation_text="Under-Utilized Zone",
            annotation_position="top left",
            annotation_font=dict(color="#FDA4AF", size=10),
        )
        fig_q.add_trace(
            go.Scatter(
                x=x_curve,
                y=y_be,
                mode="lines",
                name="Break-Even Curve (Orders x VarCM = ₹2,300)",
                line=dict(color="#FBBF24", dash="dash", width=2.6),
            )
        )
        short_map = {
            "Hyderabad": "HYD",
            "Gurugram": "GUR",
            "Mumbai": "MUM",
            "Bengaluru": "BEN",
        }
        pos_map = {
            "Hyderabad": "bottom left",
            "Gurugram": "bottom right",
            "Mumbai": "bottom left",
            "Bengaluru": "bottom right",
        }
        fig_q.add_trace(
            go.Scatter(
                x=city_night["orders_per_store_night"],
                y=city_night[vcm_key],
                mode="markers+text",
                text=[short_map.get(c, c[:3].upper()) for c in city_night["city"]],
                customdata=list(zip(city_night["city"], city_night["orders_per_store_night"])),
                textposition=[pos_map.get(c, "bottom center") for c in city_night["city"]],
                textfont=dict(size=10.5, color="#E2E8F0"),
                name="Actual Blended Night Ops",
                marker=dict(
                    size=np.sqrt(city_night["delivered_orders"]) * 0.35,
                    color=[PALETTE["green"] if c in ("Bengaluru", "Mumbai") else PALETTE["red"] for c in city_night["city"]],
                    line=dict(width=1.5, color="#F8FAFC"),
                ),
                hovertemplate="%{customdata[0]} (%{customdata[1]:.1f} ord/store-night)<br>Var CM: ₹%{y:.2f}/ord<extra></extra>",
            )
        )
        # Counterfactual point if ₹25 free delivery removed (~+₹13.4/ord var CM & ~-7% vol)
        fig_q.add_trace(
            go.Scatter(
                x=city_night["orders_per_store_night"] * 0.93,
                y=city_night[vcm_key] + 13.4,
                mode="markers",
                customdata=city_night["city"],
                name="Est. Without Free-Delivery Subsidy",
                marker=dict(size=10, symbol="diamond", color=PALETTE["cyan"], line=dict(width=1, color="#F8FAFC")),
                hovertemplate="%{customdata} (No Subsidy Est.)<br>Density: %{x:.1f} ord/store-night<br>Var CM: ₹%{y:.2f}/ord<extra></extra>",
            )
        )
        apply_plotly_theme(fig_q, height=400)
        fig_q.update_xaxes(title_text="Orders per Store-Night", range=[10, 58])
        fig_q.update_yaxes(title_text="Variable CM / Order (₹)", range=[24, 136])
        st.plotly_chart(fig_q, use_container_width=True)

    with col2:
        render_section_title("Night Demand Drop-Off by Hour (00:00–03:59 IST)", icon_key="clock")
        city_hourly_rows = []
        for city in ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"]:
            hp = compute_hourly_profile(orders, post_launch_only=True, cities=[city])
            hp_n = hp.loc[hp["order_hour_ist"] < 4].copy()
            hp_n["city"] = city
            city_hourly_rows.append(hp_n)
        ch_df = pd.concat(city_hourly_rows, ignore_index=True)

        fig_hr = go.Figure()
        for city, color in [
            ("Bengaluru", PALETTE["green"]),
            ("Mumbai", PALETTE["cyan"]),
            ("Gurugram", PALETTE["amber"]),
            ("Hyderabad", PALETTE["red"]),
        ]:
            sub = ch_df.loc[ch_df["city"] == city]
            fig_hr.add_trace(
                go.Bar(
                    x=[f"{h:02d}:00" for h in sub["order_hour_ist"]],
                    y=sub["delivered_orders"],
                    name=city,
                    marker_color=color,
                )
            )
        fig_hr.add_vrect(
            x0=-0.45,
            x1=1.45,
            fillcolor="rgba(139, 92, 246, 0.13)",
            line_width=0,
            annotation_text="Peak 00:00–01:59 (71.9% Vol)",
            annotation_position="top left",
            annotation_font=dict(color="#DDD6FE", size=10.5),
        )
        apply_plotly_theme(fig_hr, height=400)
        fig_hr.update_layout(barmode="group")
        fig_hr.update_xaxes(title_text="IST Hour Window")
        fig_hr.update_yaxes(title_text="Post-Launch Night Orders")
        st.plotly_chart(fig_hr, use_container_width=True)

    render_callout(
        "Operational Levers by City Tier",
        "<b>Tier 1 (Bengaluru & Mumbai):</b> Average 44.9 and 40.1 orders/store-night. Ending the blanket ₹25 free-delivery waiver raises variable margin by ~₹13–14/order, pushing Bengaluru profitable and Mumbai right to break-even.<br>"
        "<b>Tier 2 (Gurugram & Hyderabad):</b> Average only 23.4 and 22.6 orders/store-night (~₹100/order fixed overhead). Even with ₹25 fees restored, 4 night stores per city cannot clear break-even without consolidating to 2 night-hub stores per city or curtailing 02:00–04:00 shifts.",
        tone="violet",
        doodle_key="city_network",
    )
    render_story_panel(
        "city_story",
        "Geographic Utilization Split: Tier-1 markets hold 64.9% of night order volume while Tier-2 dark stores incur identical ₹2,300/night fixed costs on half the throughput.",
    )

    render_section_title("Full City Scorecard: Night vs Day Comparison")
    score = city_night[
        [
            "city",
            "delivered_orders",
            "orders_per_store_night",
            "aov",
            "on_time_pct",
            "refund_rate_pct",
            "night_store_cost_per_order",
            vcm_key,
            cm_key,
            "breakeven_orders_per_store_night_a",
        ]
    ].merge(
        city_day[["city", "delivered_orders", "aov", "on_time_pct", cm_key]].rename(
            columns={
                "delivered_orders": "Day Orders",
                "aov": "Day AOV (₹)",
                "on_time_pct": "Day On-Time %",
                cm_key: "Day CM/Ord (₹)",
            }
        ),
        on="city",
    ).rename(
        columns={
            "city": "City",
            "delivered_orders": "Night Orders",
            "orders_per_store_night": "Ord / Store-Night",
            "aov": "Night AOV (₹)",
            "on_time_pct": "Night On-Time %",
            "refund_rate_pct": "Night Refund %",
            "night_store_cost_per_order": "Store Fixed/Ord (₹)",
            vcm_key: "Night Var CM/Ord (₹)",
            cm_key: "Night CM/Ord (₹)",
            "breakeven_orders_per_store_night_a": "Break-Even Ord/Night",
        }
    )
    st.dataframe(
        score.style.format(
            {
                "Night Orders": "{:,}",
                "Ord / Store-Night": "{:.1f}",
                "Night AOV (₹)": "₹{:,.2f}",
                "Night On-Time %": "{:.2f}%",
                "Night Refund %": "{:.2f}%",
                "Store Fixed/Ord (₹)": "₹{:,.2f}",
                "Night Var CM/Ord (₹)": "₹{:,.2f}",
                "Night CM/Ord (₹)": "₹{:,.2f}",
                "Break-Even Ord/Night": "{:.1f}",
                "Day Orders": "{:,}",
                "Day AOV (₹)": "₹{:,.2f}",
                "Day On-Time %": "{:.2f}%",
                "Day CM/Ord (₹)": "₹{:,.2f}",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )
