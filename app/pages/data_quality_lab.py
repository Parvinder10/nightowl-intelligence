"""Page 8: Data Quality Lab (cleaning funnel, duplicate/UTC audits, refund forensics, and SQL parity)."""

from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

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
    bundle = ctx["bundle"]
    audit = bundle["audit"]
    orders: pd.DataFrame = bundle["orders"]
    refunds: pd.DataFrame = bundle["refunds"]
    validations = ctx["validations"]
    sql_results = ctx["sql_results"]

    render_page_header(
        "Data Quality Lab",
        "Full forensics from 340,249 raw records to 316,981 validated delivered orders — duplicates, UTC normalization, refunds, and SQL checks.",
        badges=[
            (f"Validation Checks: {sum(c.passed for c in validations)}/{len(validations)} PASS", "cyan"),
            (f"True Conflicts: {audit.true_conflicting_order_ids}", "violet"),
        ],
        illustration_key="data_methodology",
    )

    render_kpi_grid(
        [
            KpiCardSpec(
                label="Raw Order Rows",
                value=f"{audit.raw_rows:,}",
                delta=f"{audit.unique_order_id_rows:,} unique IDs",
                subtitle="Source: orders.csv",
                tone="neu",
                accent=PALETTE["cyan"],
            ),
            KpiCardSpec(
                label="Duplicate Rows Removed (Q10)",
                value=f"{audit.duplicate_rows_removed:,}",
                delta=f"{audit.exact_duplicate_rows:,} exact + {audit.normalized_equivalent_duplicate_rows:,} norm",
                subtitle=f"{audit.duplicate_non_test_rows:,} non-test + {audit.duplicate_test_rows:,} test",
                tone="warn",
                accent=PALETTE["amber"],
            ),
            KpiCardSpec(
                label="Raw UTC Rows (Q11)",
                value=f"{audit.raw_utc_rows:,}",
                delta=f"{audit.raw_utc_rows / audit.raw_rows * 100:.1f}% of raw rows",
                subtitle="100% legacy_pos ('Z' suffix)",
                tone="neu",
                accent=PALETTE["violet"],
            ),
            KpiCardSpec(
                label="Final Cleaned Delivered Orders (Q1)",
                value=f"{audit.cleaned_delivered_orders_16w:,}",
                delta=f"{audit.cleaned_delivered_orders_post_launch:,} post-launch",
                subtitle=f"{audit.refund_rows_linked:,} refunds linked 1:1",
                tone="pos",
                accent=PALETTE["green"],
            ),
        ]
    )

    render_story_panel(
        "data_story",
        "Record Lineage Audit: Every raw order is timezone-normalized (+05:30 IST), deduplicated without losing conflicting records, and joined 1:1 to parent-linked -R refunds.",
    )

    col1, col2 = st.columns(2, gap="large")

    with col1:
        render_section_title("Record Cleaning Funnel (Raw -> Delivered Analytical Population)", icon_key="funnel")
        stages = [
            "Raw CSV Rows",
            "Deduplicated (Unique order_id)",
            "Non-Test Orders",
            "Non-Cancelled Orders",
            "Delivered Orders (Refunds Linked)",
        ]
        counts = [
            audit.raw_rows,
            audit.unique_order_id_rows,
            audit.unique_non_test_rows,
            audit.unique_non_test_rows - audit.cancelled_orders_excluded,
            audit.cleaned_delivered_orders_16w,
        ]
        fig_fun = go.Figure(
            go.Funnel(
                y=stages,
                x=counts,
                textinfo="value+percent initial",
                marker=dict(color=[PALETTE["cyan"], PALETTE["violet"], PALETTE["amber"], PALETTE["violet"], PALETTE["green"]]),
            )
        )
        apply_plotly_theme(fig_fun, height=370)
        st.plotly_chart(fig_fun, use_container_width=True)

    with col2:
        render_section_title("UTC-to-IST Proof: Hourly Distribution (app IST vs legacy_pos Converted vs Raw UTC)", icon_key="clock")
        app_hr = (
            orders.loc[orders["source_system"] == "app", "order_hour_ist"]
            .value_counts(normalize=True)
            .sort_index()
            * 100.0
        )
        pos_ist_hr = (
            orders.loc[orders["source_system"] == "legacy_pos", "order_hour_ist"]
            .value_counts(normalize=True)
            .sort_index()
            * 100.0
        )
        raw_utc_dt = pd.to_datetime(
            orders.loc[orders["source_system"] == "legacy_pos", "raw_created_at"].astype(str).str.rstrip("Z")
        )
        pos_raw_hr = raw_utc_dt.dt.hour.value_counts(normalize=True).sort_index() * 100.0
        hrs = list(range(24))

        fig_tz = go.Figure()
        fig_tz.add_trace(
            go.Scatter(x=hrs, y=[app_hr.get(h, 0.0) for h in hrs], mode="lines+markers", name="app (Native IST)", line=dict(color=PALETTE["cyan"], width=2.5))
        )
        fig_tz.add_trace(
            go.Scatter(x=hrs, y=[pos_ist_hr.get(h, 0.0) for h in hrs], mode="lines", name="legacy_pos (Converted +05:30 IST)", line=dict(color=PALETTE["green"], width=2, dash="dot"))
        )
        fig_tz.add_trace(
            go.Scatter(x=hrs, y=[pos_raw_hr.get(h, 0.0) for h in hrs], mode="lines", name="legacy_pos (Unconverted UTC — Misaligned)", line=dict(color=PALETTE["red"], width=1.8, dash="dash"))
        )
        fig_tz.add_vrect(
            x0=3.7,
            x1=5.3,
            fillcolor="rgba(245,158,11,0.18)",
            line_width=0,
            annotation_text="04–06 IST Closed",
            annotation_font=dict(color="#FDE68A", size=10.5),
        )
        apply_plotly_theme(fig_tz, height=370)
        fig_tz.update_xaxes(title_text="Hour of Day (00–23)", dtick=2)
        fig_tz.update_yaxes(title_text="Share of Orders (%)")
        st.plotly_chart(fig_tz, use_container_width=True)

    render_callout(
        "Critical Forensic Discovery: Why Refund Rows (-R) Must Link to Parent order_id",
        "Every <code>REFUNDED</code> row (<code>Oxxxxxx-R</code>) is stamped exactly <b>+6.0 hours</b> after its parent order. "
        "As a result, <b>2,946 evening day-order refunds</b> (18:00–21:59 IST + 6h = 00:00–03:59 IST) fall into night hours by their own timestamp, "
        "while <b>1,357 night-order refunds</b> fall into morning hours (06:00–09:59 IST). Linking 1:1 by parent <code>order_id</code> prevents a major false inflation of night refund rate.",
        tone="violet",
        doodle_key="refund_shift",
    )

    c_left, c_right = st.columns(2, gap="large")
    with c_left:
        render_section_title("City Spelling Normalization Audit")
        city_df = pd.DataFrame(
            [
                {"Raw City String": k, "Raw Row Count": v}
                for k, v in sorted(audit.city_variants_normalized.items(), key=lambda x: -x[1])
            ]
        )
        st.dataframe(city_df, use_container_width=True, hide_index=True)

    with c_right:
        render_section_title("Automated Validation & Reconciliation Checks", icon_key="audit")
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Check": v.name,
                        "Category": v.category,
                        "Status": "PASS" if v.passed else "FAIL",
                        "Actual": v.actual,
                    }
                    for v in validations
                ]
            ),
            use_container_width=True,
            hide_index=True,
        )

    with st.expander("Executed SQL Challenge Queries & Live Outputs"):
        for qname, qobj in sql_results.items():
            st.markdown(f"**`{qname}`** (`sql/{qobj['sql_file']}`)")
            st.code(qobj["sql"], language="sql")
            st.dataframe(pd.DataFrame(qobj["records"]), use_container_width=True, hide_index=True)
