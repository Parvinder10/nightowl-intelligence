"""Cached analytical pipeline loader for Streamlit UI."""

from __future__ import annotations

from typing import Any

import streamlit as st

from analytics.pipeline import load_or_run_pipeline


@st.cache_resource(show_spinner="Initializing NightOwl analytical engine & DuckDB store...")
def load_nightowl_workspace() -> dict[str, Any]:
    """Load prebuilt processed analytical store or build it once on cold start."""
    return load_or_run_pipeline()
