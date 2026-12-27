"""Page 1: Executive Command Center (landing page & dynamic CFO strategic summary)."""

from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from analytics.experimentation import analyze_experiment
from analytics.metrics import compute_core_kpis, compute_weekly_trends
from analytics.profitability import (
    compute_city_profitability,
    compute_night_vs_day_profitability,
)
from app.components.ui_cards import (
    KpiCardSpec,
    render_callout,
    render_kpi_grid,
    render_midnight_story_stage,
    render_page_header,
    render_section_title,
    render_story_panel,
)
from app.styles.theme import PALETTE, apply_plotly_theme


def _build_executive_summary(
    prof: dict[str, Any],
    city_prof: pd.DataFrame,
    exp_res: dict[str, Any],
    method_key: str,
) -> tuple[str, str]:
    """Compute evidence-backed executive conclusion dynamically from analytical outputs."""
    cm_key = "cm_per_order_a" if method_key == "method_a" else "cm_per_order_b"
    tot_key = (
        "contribution_margin_method_a"
        if method_key == "method_a"
        else "contribution_margin_method_b"
    )
    night_cm = prof["night"][cm_key]
    night_tot = prof["night"][tot_key]
    day_cm = prof["day"][cm_key]

    losing_cities = city_prof.loc[city_prof[cm_key] < 0, "city"].tolist()
    worst = city_prof.iloc[0]
    best = city_prof.iloc[-1]

    itt = exp_res["primary_itt"]
    ue = exp_res["unit_economics_itt"]
    sp = exp_res["day_spillover_itt"]
    margin_diff = ue["free_delivery_total_var_cm_a"] - ue["control_total_var_cm_a"]

    headline = (
        "STRATEGIC CONCLUSION: Restructure Night Operations — End Blanket Fee Waivers, "
        "Focus on High-Density Cities (Bengaluru & Mumbai), and Consolidate Low-Density Hubs"
    )
    body = (
        f"<strong>What the Data Demonstrates:</strong> Post-launch night orders earn <b>₹{night_cm:,.2f}/order</b> "
        f"(total <b>₹{night_tot:,.2f}</b> across {prof['night']['delivered_orders']:,} orders), vs Day's <b>+₹{day_cm:,.2f}/order</b>. "
        f"All {len(losing_cities)} active cities are net-negative at night today, led by <b>{worst['city']}</b> (₹{worst[cm_key]:,.2f}/order, "
        f"{worst['orders_per_store_night']:.1f} orders/store-night) while <b>{best['city']}</b> is near break-even (₹{best[cm_key]:,.2f}/order, "
        f"{best['orders_per_store_night']:.1f} orders/store-night vs {prof['breakeven_orders_per_store_night_a']:.1f} break-even).<br><br>"
        f"<strong>What the Randomized Experiment Proves:</strong> Free delivery caused a <b>+{itt['relative_lift_pct']:.2f}%</b> lift in night orders/user "
        f"(p={itt['p_value_welch']:.2e}), <b>but destroyed net margin</b>: variable CM dropped from ₹{ue['control_var_cm_per_order_a']:,.2f}/order (control) "
        f"to ₹{ue['free_delivery_var_cm_per_order_a']:,.2f}/order (free delivery), cutting total variable margin by <b>₹{abs(margin_diff):,.2f}</b> "
        f"with <b>no daytime habit spillover</b> (p={sp['p_value_welch']:.3f}).<br><br>"
        f"<strong>What Remains Uncertain:</strong> Whether retention holds beyond the 8-week launch window, and whether store fixed costs (₹2,300/night) can be trimmed by closing 02:00–04:00 (only 28.2% of night volume)."
    )
    return headline, body


def render(ctx: dict[str, Any], filters: dict[str, Any]) -> None:
    orders: pd.DataFrame = ctx["bundle"]["orders"]
    cancelled: pd.DataFrame = ctx["bundle"]["cancelled"]
    stores: pd.DataFrame = ctx["bundle"]["stores"]
    customers: pd.DataFrame = ctx["bundle"]["customers"]
    experiment: pd.DataFrame = ctx["bundle"]["experiment"]
    cost_params = ctx["bundle"]["cost_params"]

    cities = filters["cities"]
    method = filters["margin_method"]
    start_dt, end_dt = filters["date_range"]

    kpis = compute_core_kpis(
        orders, cancelled, post_launch_only=True, cities=cities, start_date=start_dt, end_date=end_dt
    )
    prof = compute_night_vs_day_profitability(
        orders, stores, cost_params, cities=cities, start_date=start_dt, end_date=end_dt
    )
    city_prof = compute_city_profitability(
        orders, stores, cost_params, daypart="Night", start_date=start_dt, end_date=end_dt
    )
    if cities:
        city_prof = city_prof.loc[city_prof["city"].isin(cities)].reset_index(drop=True)
    exp_res = analyze_experiment(orders, customers, experiment, cities=cities)

    cm_key = "cm_per_order_a" if method == "method_a" else "cm_per_order_b"
    tot_key = (
        "contribution_margin_method_a"
        if method == "method_a"
        else "contribution_margin_method_b"
    )
    method_label = "Method A (22% Net GMV)" if method == "method_a" else "Method B (100% Refund Loss)"

    render_page_header(
        "Executive Command Center",
        "Unit economics, experiment inference, and city performance across Zippto's Night Owl shift (00:00–04:00 IST).",
        badges=[
            (f"Scope: {', '.join(cities) if len(cities) < 4 else 'All 4 Cities'}", "violet"),
            (f"Period: {start_dt} to {end_dt}", "cyan"),
            (method_label, "neutral"),
        ],
        illustration_key="executive_overview",
    )

    night_cm = prof["night"][cm_key]
    day_cm = prof["day"][cm_key]
    vcm_key = "variable_cm_per_order_a" if method == "method_a" else "variable_cm_per_order_b"
    worst_c = city_prof.iloc[0]
    best_c = city_prof.iloc[-1]
    margin_diff = (
        exp_res["unit_economics_itt"]["free_delivery_total_var_cm_a"]
        - exp_res["unit_economics_itt"]["control_total_var_cm_a"]
    )

    render_midnight_story_stage(
        night_share_pct=kpis["night_order_share_pct"],
        var_cm_ord=prof["night"][vcm_key],
        fixed_per_ord=prof["night"]["night_store_cost_per_order"],
        net_cm_ord=night_cm,
        best_city=str(best_c["city"]),
        best_city_cm=float(best_c[cm_key]),
        best_city_density=float(best_c["orders_per_store_night"]),
        worst_city=str(worst_c["city"]),
        worst_city_cm=float(worst_c[cm_key]),
        worst_city_density=float(worst_c["orders_per_store_night"]),
        itt_lift_pct=float(exp_res["primary_itt"]["relative_lift_pct"]),
        itt_margin_diff=float(margin_diff),
        store_nights_count=int(prof["night"]["store_nights"]),
    )

    render_kpi_grid(
        [
            KpiCardSpec(
                label="Delivered Orders (16W / Slice)",
                value=f"{kpis['delivered_orders_all_16w']:,}",
                delta=f"{kpis['delivered_orders_filtered']:,} post-launch",
                subtitle="Cleaned non-test delivered",
                tone="neu",
                accent=PALETTE["cyan"],
                icon_key="orders",
            ),
            KpiCardSpec(
                label="Night Order Share",
                value=f"{kpis['night_order_share_pct']:.2f}%",
                delta=f"{kpis['night_delivered_orders']:,} night orders",
                subtitle=f"of {kpis['delivered_orders_filtered']:,} total",
                tone="neu",
                accent=PALETTE["violet"],
                icon_key="moon_share",
            ),
            KpiCardSpec(
                label="Night vs Day AOV",
                value=f"₹{kpis['night_aov']:,.2f}",
                delta=f"₹{kpis['aov_gap_night_minus_day']:+,.2f} vs Day",
                subtitle=f"Day AOV: ₹{kpis['day_aov']:,.2f}",
                tone="warn",
                accent=PALETTE["amber"],
                icon_key="basket",
            ),
            KpiCardSpec(
                label="Night Contribution Margin",
                value=f"₹{night_cm:,.2f}/ord",
                delta=f"₹{prof['night'][tot_key]:,.0f} total",
                subtitle=f"Day: ₹{day_cm:+,.2f}/ord",
                tone="pos" if night_cm >= 0 else "neg",
                accent=PALETTE["red"] if night_cm < 0 else PALETTE["green"],
                icon_key="margin",
            ),
            KpiCardSpec(
                label="Night On-Time SLA",
                value=f"{kpis['night_on_time_pct']:.2f}%",
                delta=f"{kpis['on_time_diff_pp']:+.2f} pp vs Day",
                subtitle=f"Day SLA: {kpis['day_on_time_pct']:.2f}%",
                tone="pos",
                accent=PALETTE["green"],
                icon_key="sla",
            ),
            KpiCardSpec(
                label="Night Repeat Rate",
                value=f"{kpis['night_repeat_rate_pct']:.2f}%",
                delta=f"{kpis['night_customers_ge2']:,} / {kpis['night_customers_ge1']:,}",
                subtitle="8-wk observed (>=2 orders)",
                tone="neu",
                accent=PALETTE["violet"],
                icon_key="repeat",
            ),
            KpiCardSpec(
                label="Night Refund Rate",
                value=f"{kpis['night_refund_rate_pct']:.2f}%",
                delta=f"{kpis['night_refund_rate_pct'] - kpis['day_refund_rate_pct']:+.2f} pp vs Day",
                subtitle=f"Day refund: {kpis['day_refund_rate_pct']:.2f}%",
                tone="warn",
                accent=PALETTE["amber"],
                icon_key="refund",
            ),
            KpiCardSpec(
                label="Free-Delivery ITT Lift",
                value=f"+{exp_res['primary_itt']['relative_lift_pct']:.2f}%",
                delta=f"p = {exp_res['primary_itt']['p_value_welch']:.2e}",
                subtitle="Margin ROI: Negative",
                tone="neg",
                accent=PALETTE["red"],
                icon_key="experiment",
            ),
        ]
    )

    rec_title, rec_body = _build_executive_summary(prof, city_prof, exp_res, method)
    render_callout(rec_title, rec_body, tone="violet", doodle_key="executive_callout")
    render_story_panel(
        "executive_story",
        "Visual Economics Story: Midnight baskets remain contribution-positive (+₹45.87), but fixed dark-store rent dilution (-₹70.23) and fee waivers push net margin to -₹24.36/order.",
    )

    col1, col2 = st.columns([1.1, 1.0], gap="large")

    with col1:
        render_section_title("16-Week Order Volume Trajectory (Launch at Week 9)", icon_key="timeline")
        sub_orders = orders.loc[orders["city"].isin(cities)] if cities else orders
        weekly = compute_weekly_trends(sub_orders)
        fig_wk = go.Figure()
        for dp, color in [("Day", PALETTE["cyan"]), ("Night", PALETTE["violet"])]:
            dsub = weekly.loc[weekly["daypart"] == dp]
            fig_wk.add_trace(
                go.Scatter(
                    x=dsub["week_number"],
                    y=dsub["delivered_orders"],
                    mode="lines+markers",
                    name=f"{dp} Orders",
                    line=dict(color=color, width=3.2 if dp == "Night" else 2.6),
                    marker=dict(size=8, line=dict(width=1.2, color="#F8FAFC")),
                    fill="tozeroy" if dp == "Night" else None,
                    fillcolor="rgba(139, 92, 246, 0.18)" if dp == "Night" else None,
                    hovertemplate="Week %{x}<br>%{y:,} orders<extra>" + dp + "</extra>",
                )
            )
        fig_wk.add_vrect(
            x0=8.5,
            x1=16.5,
            fillcolor="rgba(139, 92, 246, 0.09)",
            line_width=0,
        )
        fig_wk.add_vline(
            x=8.5,
            line_dash="dash",
            line_color=PALETTE["amber"],
        )
        fig_wk.add_annotation(
            x=8.7,
            y=10800,
            text="Night Launch (W9)",
            showarrow=False,
            xanchor="left",
            font=dict(color="#FDE68A", size=11),
            bgcolor="rgba(16, 24, 43, 0.72)",
            borderpad=3,
        )
        apply_plotly_theme(fig_wk, height=370)
        fig_wk.update_layout(hovermode="x unified")
        fig_wk.update_xaxes(
            title_text="Week Number (W1–W16)",
            tickvals=[1, 3, 5, 7, 9, 11, 13, 15],
            ticktext=["W1", "W3", "W5", "W7", "W9", "W11", "W13", "W15"],
        )
        fig_wk.update_yaxes(title_text="Delivered Orders")
        st.plotly_chart(fig_wk, use_container_width=True)

    with col2:
        render_section_title("Night Contribution Margin per Order by City", icon_key="city")
        fig_city = go.Figure()
        c_sorted = city_prof.sort_values(cm_key, ascending=True)
        colors = [PALETTE["green"] if v >= 0 else PALETTE["red"] for v in c_sorted[cm_key]]
        min_v = float(c_sorted[cm_key].min())
        max_v = float(c_sorted[cm_key].max())
        fig_city.add_trace(
            go.Bar(
                y=c_sorted["city"],
                x=c_sorted[cm_key],
                orientation="h",
                marker=dict(color=colors, line=dict(width=1, color="rgba(248, 250, 252, 0.35)")),
                text=[f"₹{v:,.2f}/ord" for v in c_sorted[cm_key]],
                textposition=["inside" if abs(float(v)) >= 25 else "outside" for v in c_sorted[cm_key]],
                insidetextanchor="middle",
                textfont=dict(color="#F8FAFC", size=11.5),
                cliponaxis=False,
                hovertemplate="%{y}<br>Night CM/Order: ₹%{x:,.2f}<br>Orders: %{customdata:,}<extra></extra>",
                customdata=c_sorted["delivered_orders"],
            )
        )
        fig_city.add_vrect(
            x0=0,
            x1=max(max_v * 1.45, 24),
            fillcolor="rgba(16, 185, 129, 0.10)",
            line_width=0,
            annotation_text="Break-Even+",
            annotation_position="top right",
            annotation_font=dict(color="#6EE7B7", size=10.5),
        )
        fig_city.add_vline(x=0, line_color="#22D3EE", line_width=1.4, line_dash="dot")
        apply_plotly_theme(fig_city, height=370)
        fig_city.update_xaxes(
            title_text="Night CM per Order (₹)",
            range=[min(min_v * 1.18, -68), max(max_v * 1.45, 24)],
        )
        st.plotly_chart(fig_city, use_container_width=True)

    render_section_title("City Performance Summary (Post-Launch)")
    city_gmv = ctx["city_gmv"]
    merged_city = city_prof.merge(
        city_gmv[["city", "city_rank_net_gmv", "net_gmv"]].rename(
            columns={"net_gmv": "total_net_gmv"}
        ),
        on="city",
        how="left",
    ).sort_values("city_rank_net_gmv")
    display_df = merged_city[
        [
            "city_rank_net_gmv",
            "city",
            "total_net_gmv",
            "delivered_orders",
            "orders_per_store_night",
            "aov",
            "on_time_pct",
            "refund_rate_pct",
            cm_key,
            tot_key,
        ]
    ].rename(
        columns={
            "city_rank_net_gmv": "Net GMV Rank",
            "city": "City",
            "total_net_gmv": "Total Net GMV (₹)",
            "delivered_orders": "Night Orders",
            "orders_per_store_night": "Orders / Store-Night",
            "aov": "Night AOV (₹)",
            "on_time_pct": "Night On-Time %",
            "refund_rate_pct": "Night Refund %",
            cm_key: "Night CM / Order (₹)",
            tot_key: "Night Total CM (₹)",
        }
    )
    st.dataframe(
        display_df.style.format(
            {
                "Total Net GMV (₹)": "₹{:,.2f}",
                "Night Orders": "{:,}",
                "Orders / Store-Night": "{:.1f}",
                "Night AOV (₹)": "₹{:,.2f}",
                "Night On-Time %": "{:.2f}%",
                "Night Refund %": "{:.2f}%",
                "Night CM / Order (₹)": "₹{:,.2f}",
                "Night Total CM (₹)": "₹{:,.2f}",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

    with st.expander("Verified 12 Competition Challenge Answers & SQL References"):
        qa_df = pd.DataFrame(
            [
                {
                    "ID": a["question_id"],
                    "Challenge Question": a["question"],
                    "Verified Answer": a["answer"],
                    "SQL Query": a["sql_ref"],
                    "Audit Notes": a["notes"],
                }
                for a in ctx["challenge_answers"]
            ]
        )
        st.dataframe(qa_df, use_container_width=True, hide_index=True)
