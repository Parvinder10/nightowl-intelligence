"""Cached analytical pipeline loader for Streamlit UI."""

from __future__ import annotations

from typing import Any

import streamlit as st

from analytics.pipeline import run_full_pipeline


@st.cache_resource(show_spinner="Initializing NightOwl analytical engine & DuckDB store...")
def load_nightowl_workspace() -> dict[str, Any]:
    """Load and validate the complete NightOwl analytical pipeline once per server session."""
    return run_full_pipeline(persist=True)
