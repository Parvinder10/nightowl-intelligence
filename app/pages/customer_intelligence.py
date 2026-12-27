"""Page 5: Customer Intelligence (night repeat behavior, Pareto concentration, cohorts, and caveats)."""

from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from analytics.segmentation import analyze_customer_behavior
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
    customers: pd.DataFrame = ctx["bundle"]["customers"]
    cities = filters["cities"]

    res = analyze_customer_behavior(orders, customers, cities=cities)
    freq_df = res["frequency_distribution"]
    seg_df = res["segment_summary"]
    cohort_pct = res["cohort_retention_pct"]
    obs_df = res["observational_day_comparison"]

    render_page_header(
        "Customer Intelligence",
        "Night adoption, repeat frequency distribution, cohort retention over 8 weeks, and observational daytime comparisons.",
        badges=[
            (f"Customer Base: {res['total_customers']:,}", "cyan"),
            (f"Night Buyers: {res['night_buyers']:,} ({res['night_penetration_pct']:.2f}%)", "violet"),
        ],
        illustration_key="customer_behaviour",
    )

    render_kpi_grid(
        [
            KpiCardSpec(
                label="Night Repeat Rate (Q8)",
                value=f"{res['night_repeat_rate_pct']:.2f}%",
                delta=f"{res['repeat_night_buyers']:,} / {res['night_buyers']:,}",
                subtitle=">=2 night orders since launch",
                tone="pos",
                accent=PALETTE["violet"],
            ),
            KpiCardSpec(
                label="Night Buyer Penetration",
                value=f"{res['night_penetration_pct']:.2f}%",
                delta=f"{res['night_buyers']:,} buyers",
                subtitle=f"out of {res['total_customers']:,} total users",
                tone="neu",
                accent=PALETTE["cyan"],
            ),
            KpiCardSpec(
                label="Top 20% Buyer Order Share",
                value=f"{res['top_20_pct_order_share']:.2f}%",
                delta=f"{res['top_20_pct_gmv_share']:.2f}% of night GMV",
                subtitle="Pareto concentration",
                tone="warn",
                accent=PALETTE["amber"],
            ),
            KpiCardSpec(
                label="One-Time Night Buyers",
                value=f"{res['one_time_night_buyers']:,}",
                delta=f"{100.0 - res['night_repeat_rate_pct']:.2f}% of night buyers",
                subtitle="Exactly 1 night order",
                tone="neu",
                accent=PALETTE["cyan"],
            ),
        ]
    )

    render_callout(
        "Methodological Guardrail: Short-Window Repeat Rate Does Not Prove Habit Formation",
        "An 85.72% repeat rate over an 8-week launch window reflects repeat purchasing within a concentrated 21.35% night-owl sub-cohort — "
        "<b>not</b> a proven causal habit shift. Weekly night order volume tapered -10.3% from Week 9 (3,946) to Week 16 (3,538), "
        "and daytime order frequency of night buyers (3.44 orders) is virtually identical to day-only customers (3.44 orders).",
        tone="warning",
        doodle_key="repeat_loop",
    )
    render_story_panel(
        "customer_story",
        "Customer Reality Check: Strong 8-week repeat buying sits inside a small niche (21.4% of users) that shows gradual volume fade and no lift in daytime ordering.",
    )

    col1, col2 = st.columns(2, gap="large")

    with col1:
        render_section_title("Night Order Frequency Distribution (Orders per Buyer, W9–W16)", icon_key="loop")
        fig_freq = go.Figure()
        fig_freq.add_trace(
            go.Bar(
                x=freq_df["night_orders_placed"],
                y=freq_df["customer_count"],
                name="Customers",
                marker_color=PALETTE["violet"],
                text=[f"{c:,}" for c in freq_df["customer_count"]],
                textposition="outside",
            )
        )
        fig_freq.add_vrect(
            x0=1.5,
            x1=float(freq_df["night_orders_placed"].max()) + 0.5,
            fillcolor="rgba(139, 92, 246, 0.12)",
            line_width=0,
            annotation_text="Repeat Buyers (85.72%)",
            annotation_position="top right",
            annotation_font=dict(color="#DDD6FE", size=10.5),
        )
        apply_plotly_theme(fig_freq, height=360)
        fig_freq.update_xaxes(title_text="Night Orders Placed Since Launch", dtick=1)
        fig_freq.update_yaxes(title_text="Number of Night Buyers")
        st.plotly_chart(fig_freq, use_container_width=True)

    with col2:
        render_section_title("Weekly Night Cohort Retention (% Active by Weeks Since First Night Order)")
        if not cohort_pct.empty:
            z = cohort_pct.values
            x_labels = [f"Week +{int(c)}" for c in cohort_pct.columns]
            y_labels = [f"Cohort W{int(r)}" for r in cohort_pct.index]
            fig_coh = px.imshow(
                z,
                x=x_labels,
                y=y_labels,
                text_auto=".1f",
                color_continuous_scale="Purples",
                aspect="auto",
            )
            fig_coh.update_traces(xgap=2, ygap=2)
            apply_plotly_theme(fig_coh, height=360)
            fig_coh.update_coloraxes(colorbar_title="% Active")
            st.plotly_chart(fig_coh, use_container_width=True)

    col3, col4 = st.columns(2, gap="large")

    with col3:
        render_section_title("Night Buyer Segments", icon_key="basket")
        st.dataframe(
            seg_df.rename(
                columns={
                    "segment": "Frequency Segment",
                    "customers": "Customers",
                    "night_orders": "Night Orders",
                    "night_gmv": "Night GMV (₹)",
                    "customer_share_pct": "Buyer Share %",
                    "order_share_pct": "Order Share %",
                    "avg_orders_per_customer": "Avg Orders/User",
                    "avg_spend_per_customer": "Avg Spend/User (₹)",
                }
            ).style.format(
                {
                    "Customers": "{:,}",
                    "Night Orders": "{:,}",
                    "Night GMV (₹)": "₹{:,.2f}",
                    "Buyer Share %": "{:.2f}%",
                    "Order Share %": "{:.2f}%",
                    "Avg Orders/User": "{:.2f}",
                    "Avg Spend/User (₹)": "₹{:,.2f}",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )

    with col4:
        render_section_title("Observational Comparison: Daytime Ordering (Non-Causal)")
        st.dataframe(
            obs_df[
                ["cohort_label", "customers", "avg_pre_orders", "avg_post_day_orders"]
            ]
            .rename(
                columns={
                    "cohort_label": "Customer Group",
                    "customers": "Customers",
                    "avg_pre_orders": "Pre-Launch Day Ord/User (W1–W8)",
                    "avg_post_day_orders": "Post-Launch Day Ord/User (W9–W16)",
                }
            )
            .style.format(
                {
                    "Customers": "{:,}",
                    "Pre-Launch Day Ord/User (W1–W8)": "{:.3f}",
                    "Post-Launch Day Ord/User (W9–W16)": "{:.3f}",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )
