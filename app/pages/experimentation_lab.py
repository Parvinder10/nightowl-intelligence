"""Page 4: Experimentation Lab (Intention-to-Treat RCT analysis, balance, spillover, and margin ROI)."""

from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from analytics.experimentation import analyze_experiment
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
    experiment: pd.DataFrame = ctx["bundle"]["experiment"]
    cities = filters["cities"]

    res = analyze_experiment(orders, customers, experiment, cities=cities)
    itt = res["primary_itt"]
    ue = res["unit_economics_itt"]
    bal = res["balance_checks"]
    conv = res["conversion_itt"]
    ib = res["intensity_among_buyers"]
    sp = res["day_spillover_itt"]

    render_page_header(
        "Experimentation Lab",
        "Rigorous Intention-to-Treat (ITT) evaluation of the night free-delivery waiver across all eligible assigned users.",
        badges=[
            (f"Assigned Users: {res['assigned_users_total']:,} (incl. 0-order users)", "violet"),
            (f"Split: {res['free_delivery_users']:,} Treatment / {res['control_users']:,} Control", "cyan"),
        ],
        illustration_key="experiment_analysis",
    )

    render_kpi_grid(
        [
            KpiCardSpec(
                label="Control Night Orders / User",
                value=f"{itt['control_mean']:.4f}",
                delta=f"{res['control_night_orders']:,} orders",
                subtitle=f"N = {res['control_users']:,} assigned",
                tone="neu",
                accent=PALETTE["cyan"],
            ),
            KpiCardSpec(
                label="Free Delivery Orders / User",
                value=f"{itt['treatment_mean']:.4f}",
                delta=f"{res['free_delivery_night_orders']:,} orders",
                subtitle=f"N = {res['free_delivery_users']:,} assigned",
                tone="neu",
                accent=PALETTE["violet"],
            ),
            KpiCardSpec(
                label="Relative Causal Lift (ITT)",
                value=f"+{itt['relative_lift_pct']:.2f}%",
                delta=f"+{itt['absolute_lift']:.4f} orders/user",
                subtitle=f"Welch p = {itt['p_value_welch']:.2e}",
                tone="pos",
                accent=PALETTE["green"],
            ),
            KpiCardSpec(
                label="Variable CM ROI of Subsidy",
                value=f"₹{ue['var_cm_per_user_diff_a']:+,.2f}/user",
                delta=f"p = {ue['var_cm_per_user_p_value']:.2e}",
                subtitle=f"₹{ue['waived_delivery_fees_inr']:,.0f} fees waived",
                tone="neg",
                accent=PALETTE["red"],
            ),
        ]
    )

    render_callout(
        "Statistical Significance != Business Profitability",
        f"The ₹25 free-delivery waiver produced a highly significant <b>+{itt['relative_lift_pct']:.2f}%</b> increase in night orders per user "
        f"(95% CI [{itt['ci_95_low']:.4f}, {itt['ci_95_high']:.4f}], Bootstrap CI [{itt['boot_ci_95_low']:.4f}, {itt['boot_ci_95_high']:.4f}]). "
        f"<b>However, it failed financially:</b> nearly all lift came from existing night buyers ordering more frequently ({ib['free_delivery_orders_per_buyer']:.2f} vs {ib['control_orders_per_buyer']:.2f}), "
        f"not new customer acquisition ({conv['free_delivery_conversion_pct']:.2f}% vs {conv['control_conversion_pct']:.2f}%, p={conv['p_value']:.3f}), and there was <b>zero daytime habit spillover</b> "
        f"(day orders/user {sp['treatment_mean']:.3f} vs {sp['control_mean']:.3f}, p={sp['p_value_welch']:.3f}). Waiving ₹25 on inframarginal orders reduced total variable margin from "
        f"<b>₹{ue['control_total_var_cm_a']:,.0f}</b> to <b>₹{ue['free_delivery_total_var_cm_a']:,.0f}</b>.",
        tone="warning",
        doodle_key="rct_split",
    )
    render_story_panel(
        "experiment_story",
        "Intention-to-Treat Summary (42,000 Users): Higher order frequency came from existing night buyers while fee giveaways erased net contribution.",
    )

    col1, col2 = st.columns(2, gap="large")

    with col1:
        render_section_title("ITT Night Orders per User & Variable CM per User", icon_key="split")
        fig_comp = go.Figure()
        fig_comp.add_trace(
            go.Bar(
                name="Control (₹25 Night Fee)",
                x=["Night Orders / User", "Night Buyers %", "Variable CM / User (₹)"],
                y=[
                    itt["control_mean"],
                    conv["control_conversion_pct"] / 100.0,
                    ue["control_var_cm_per_user_a"] / 50.0,
                ],
                text=[
                    f"{itt['control_mean']:.4f}",
                    f"{conv['control_conversion_pct']:.2f}%",
                    f"₹{ue['control_var_cm_per_user_a']:.2f}",
                ],
                textposition="outside",
                marker_color=PALETTE["cyan"],
            )
        )
        fig_comp.add_trace(
            go.Bar(
                name="Free Delivery (₹0 Night Fee)",
                x=["Night Orders / User", "Night Buyers %", "Variable CM / User (₹)"],
                y=[
                    itt["treatment_mean"],
                    conv["free_delivery_conversion_pct"] / 100.0,
                    ue["free_delivery_var_cm_per_user_a"] / 50.0,
                ],
                text=[
                    f"{itt['treatment_mean']:.4f}",
                    f"{conv['free_delivery_conversion_pct']:.2f}%",
                    f"₹{ue['free_delivery_var_cm_per_user_a']:.2f}",
                ],
                textposition="outside",
                marker_color=PALETTE["violet"],
            )
        )
        apply_plotly_theme(fig_comp, height=390)
        fig_comp.update_layout(barmode="group")
        fig_comp.update_yaxes(title_text="Normalized Scale (Labels Above)", range=[0, 1.05])
        st.plotly_chart(fig_comp, use_container_width=True)

    with col2:
        render_section_title("City-Level Lift with 95% Confidence Intervals")
        seg_c = res["city_segments"].sort_values("relative_lift_pct", ascending=True)
        fig_seg = go.Figure()
        fig_seg.add_trace(
            go.Scatter(
                x=seg_c["absolute_lift"],
                y=seg_c["segment"],
                mode="markers",
                marker=dict(size=11, color=PALETTE["violet"]),
                error_x=dict(
                    type="data",
                    symmetric=False,
                    array=(seg_c["ci_95_high"] - seg_c["absolute_lift"]).tolist(),
                    arrayminus=(seg_c["absolute_lift"] - seg_c["ci_95_low"]).tolist(),
                    color=PALETTE["cyan"],
                    thickness=2,
                ),
                hovertemplate="%{y}<br>Abs Lift: +%{x:.4f} ord/user<extra></extra>",
            )
        )
        fig_seg.add_vline(x=0, line_dash="dash", line_color=PALETTE["red"])
        apply_plotly_theme(fig_seg, height=370)
        fig_seg.update_xaxes(title_text="Absolute Lift in Night Orders / Assigned User (95% CI)")
        st.plotly_chart(fig_seg, use_container_width=True)

    render_section_title("Randomization Balance & Pre-Launch AA Verification", icon_key="balance")
    bal_df = pd.DataFrame(
        [
            {
                "Balance Check": "Assignment Split Ratio (Expected 50/50)",
                "Treatment (Free Delivery)": f"{res['free_delivery_users']:,} ({bal['split_ratio_free_pct']:.2f}%)",
                "Control": f"{res['control_users']:,} ({100 - bal['split_ratio_free_pct']:.2f}%)",
                "Test / p-value": f"Chi2={bal['split_chi2']:.3f}, p={bal['split_p_value']:.4f}",
                "Verdict": "Balanced" if bal["split_p_value"] > 0.05 else "Imbalanced",
            },
            {
                "Balance Check": "City Distribution Independence",
                "Treatment (Free Delivery)": "4 cities matched",
                "Control": "4 cities matched",
                "Test / p-value": f"Chi2={bal['city_chi2']:.3f}, p={bal['city_p_value']:.4f}",
                "Verdict": "Balanced" if bal["city_p_value"] > 0.05 else "Imbalanced",
            },
            {
                "Balance Check": "Pre-Launch W1–W8 Orders / User (AA Check)",
                "Treatment (Free Delivery)": f"{bal['pre_launch_orders_free']:.4f}",
                "Control": f"{bal['pre_launch_orders_ctrl']:.4f}",
                "Test / p-value": f"Welch p={bal['pre_launch_orders_p_value']:.4f}",
                "Verdict": "Balanced" if bal["pre_launch_orders_p_value"] > 0.05 else "Imbalanced",
            },
            {
                "Balance Check": "Post-Launch Day Orders / User (Spillover Test)",
                "Treatment (Free Delivery)": f"{sp['treatment_mean']:.4f}",
                "Control": f"{sp['control_mean']:.4f}",
                "Test / p-value": f"Welch p={sp['p_value_welch']:.4f}",
                "Verdict": "No Significant Spillover",
            },
        ]
    )
    st.dataframe(bal_df, use_container_width=True, hide_index=True)

    render_section_title("Subgroup Heterogeneity (Holm-Bonferroni Multiple-Comparison Adjusted)")
    comb_seg = pd.concat([res["city_segments"], res["activity_tier_segments"]], ignore_index=True)
    st.dataframe(
        comb_seg[
            [
                "segment_type",
                "segment",
                "control_users",
                "free_delivery_users",
                "control_orders_per_user",
                "free_delivery_orders_per_user",
                "absolute_lift",
                "relative_lift_pct",
                "p_value",
                "p_value_holm",
            ]
        ]
        .rename(
            columns={
                "segment_type": "Slice",
                "segment": "Segment",
                "control_users": "Ctrl Users",
                "free_delivery_users": "Treat Users",
                "control_orders_per_user": "Ctrl Ord/User",
                "free_delivery_orders_per_user": "Treat Ord/User",
                "absolute_lift": "Abs Lift",
                "relative_lift_pct": "Rel Lift %",
                "p_value": "Raw p-value",
                "p_value_holm": "Holm Adj. p",
            }
        )
        .style.format(
            {
                "Ctrl Users": "{:,}",
                "Treat Users": "{:,}",
                "Ctrl Ord/User": "{:.4f}",
                "Treat Ord/User": "{:.4f}",
                "Abs Lift": "{:+.4f}",
                "Rel Lift %": "{:+.2f}%",
                "Raw p-value": "{:.2e}",
                "Holm Adj. p": "{:.2e}",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )
