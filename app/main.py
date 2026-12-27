"""NightOwl Intelligence — Main Streamlit Application Entry Point."""

from __future__ import annotations

import sys
from pathlib import Path

# Ensure project root is on sys.path for both local and cloud Streamlit runs
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="NightOwl Intelligence | Zippto Decision Platform",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="expanded",
)

from analytics.config import CANONICAL_CITIES
from app.components.illustrations import SIDEBAR_EMBLEM_SVG, svg_to_img
from app.data_loader import load_nightowl_workspace
from app.pages import (
    cfo_briefing_room,
    city_intelligence,
    customer_intelligence,
    data_quality_lab,
    decision_studio,
    executive_command_center,
    experimentation_lab,
    unit_economics_lab,
)
from app.styles.theme import inject_global_styles

PAGES = {
    "Executive Command Center": executive_command_center,
    "Unit Economics Lab": unit_economics_lab,
    "City Intelligence": city_intelligence,
    "Experimentation Lab": experimentation_lab,
    "Customer Intelligence": customer_intelligence,
    "What-if Decision Studio": decision_studio,
    "CFO Briefing Room": cfo_briefing_room,
    "Data Quality Lab": data_quality_lab,
}


def main() -> None:
    inject_global_styles()

    try:
        ctx = load_nightowl_workspace()
    except Exception as exc:
        st.error(
            f"Unable to initialize NightOwl analytical pipeline: {exc}. "
            "Ensure raw dataset files exist in data/raw/unpacked/ or set AUTO_DOWNLOAD_DATASET=true."
        )
        st.stop()

    orders: pd.DataFrame = ctx["bundle"]["orders"]
    post_orders = orders.loc[orders["is_post_launch"]]
    min_post = pd.to_datetime(post_orders["order_date_ist"]).min().date()
    max_post = pd.to_datetime(post_orders["order_date_ist"]).max().date()

    with st.sidebar:
        emblem_img = svg_to_img(
            SIDEBAR_EMBLEM_SVG,
            css_class="no-brand-svg",
            alt="NightOwl crest",
            width=46,
            height=32,
        )
        st.html(
            '<div class="no-brand-box"><div class="no-brand-row">'
            f'{emblem_img}'
            '<div><div class="no-brand-title">NIGHTOWL<br/>INTELLIGENCE</div>'
            '<div class="no-brand-sub">Beyond the night shift. Into the numbers.</div></div>'
            '</div></div>'
        )

        selected_page = st.radio(
            "Navigation",
            options=list(PAGES.keys()),
            index=0,
            label_visibility="collapsed",
        )

        st.markdown("---")
        st.markdown("##### Global Analysis Controls")

        selected_cities = st.multiselect(
            "Cities",
            options=list(CANONICAL_CITIES),
            default=list(CANONICAL_CITIES),
        )
        if not selected_cities:
            selected_cities = list(CANONICAL_CITIES)

        date_selection = st.date_input(
            "Post-Launch Window (IST)",
            value=(min_post, max_post),
            min_value=min_post,
            max_value=max_post,
        )
        if isinstance(date_selection, tuple) and len(date_selection) == 2:
            start_dt, end_dt = date_selection
        else:
            start_dt, end_dt = min_post, max_post

        margin_choice = st.radio(
            "Contribution Margin Accounting",
            options=["Method A: 22% of Net GMV (Primary)", "Method B: 100% Refund Loss (Sensitivity)"],
            index=0,
        )
        margin_method = "method_a" if margin_choice.startswith("Method A") else "method_b"

        st.markdown("---")
        all_ok = all(c.passed for c in ctx["validations"])
        st.caption(
            f"Pipeline Status: {'Verified (' + str(len(ctx['validations'])) + '/' + str(len(ctx['validations'])) + ' PASS)' if all_ok else 'Check Data Quality Lab'}"
        )
        st.caption("Engine: Python Analytical Pipeline & SQL")

    filters = {
        "cities": selected_cities,
        "date_range": (start_dt, end_dt),
        "margin_method": margin_method,
    }

    PAGES[selected_page].render(ctx, filters)


if __name__ == "__main__":
    main()
