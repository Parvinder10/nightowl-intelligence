"""Design system: clean Grey & White executive SaaS theme, typography, and Plotly chart styling."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

PALETTE = {
    "bg_primary": "#FFFFFF",
    "bg_surface": "#F9FAFB",
    "bg_card": "#FFFFFF",
    "bg_card_alt": "#F3F4F6",
    "border": "#E5E7EB",
    "border_strong": "#9CA3AF",
    "text_primary": "#111827",
    "text_secondary": "#4B5563",
    "text_muted": "#6B7280",
    # Monochrome charcoal/slate accents mapped to existing chart keys for clean consistency
    "violet": "#1F2937",
    "violet_soft": "#F3F4F6",
    "cyan": "#6B7280",
    "cyan_soft": "#F9FAFB",
    "green": "#374151",
    "green_soft": "#F3F4F6",
    "red": "#6B7280",
    "red_soft": "#F3F4F6",
    "amber": "#4B5563",
    "amber_soft": "#F3F4F6",
    # Semantic financial indicator tones (restrained light-mode safe grey/slate/muted status)
    "pos": "#1F2937",
    "neg": "#991B1B",
    "warn": "#4B5563",
}


def inject_global_styles() -> None:
    """Apply crisp Grey & White enterprise SaaS CSS while preserving mobile sidebar controls."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            color: #111827;
        }

        .stApp {
            background: linear-gradient(180deg, #F9FAFB 0%, #FFFFFF 22%, #FFFFFF 100%);
        }

        /* Minimal chrome while keeping sidebar toggle cleanly accessible */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        [data-testid="stToolbar"] {right: 1rem;}
        header[data-testid="stHeader"] {
            background: rgba(255, 255, 255, 0.88);
            backdrop-filter: blur(8px);
            border-bottom: 1px solid #E5E7EB;
        }

        section[data-testid="stSidebar"] {
            background: #F3F4F6;
            border-right: 1px solid #D1D5DB;
        }
        section[data-testid="stSidebar"] * {
            color: #111827;
        }
        section[data-testid="stSidebar"] .stCaption,
        section[data-testid="stSidebar"] small {
            color: #4B5563 !important;
        }

        /* Clean grey multiselect pills */
        [data-baseweb="tag"] {
            background-color: #E5E7EB !important;
            color: #111827 !important;
            border: 1px solid #D1D5DB !important;
            border-radius: 6px !important;
        }
        [data-baseweb="tag"] span {
            color: #111827 !important;
        }

        /* Clean grey secondary/primary buttons */
        .stButton > button,
        .stDownloadButton > button {
            background-color: #FFFFFF;
            color: #111827;
            border: 1px solid #D1D5DB;
            border-radius: 8px;
            font-weight: 500;
            transition: background-color 0.15s ease, border-color 0.15s ease;
        }
        .stButton > button:hover,
        .stDownloadButton > button:hover {
            background-color: #F3F4F6;
            border-color: #6B7280;
            color: #111827;
        }

        .stMainBlockContainer,
        [data-testid="stMainBlockContainer"],
        .block-container {
            padding-top: 4.1rem !important;
            padding-bottom: 3rem;
            padding-left: 2rem !important;
            padding-right: 2rem !important;
            max-width: 1440px !important;
            width: 100% !important;
        }

        .no-brand-box {
            padding: 0.9rem 1rem;
            border-radius: 12px;
            background: #FFFFFF;
            border: 1px solid #D1D5DB;
            box-shadow: 0 1px 3px rgba(17, 24, 39, 0.05);
            margin-bottom: 1rem;
        }
        .no-brand-row {
            display: flex;
            align-items: center;
            gap: 0.68rem;
        }
        .no-brand-svg {
            flex: 0 0 auto;
            display: block;
        }
        .no-brand-title {
            font-size: 0.98rem;
            font-weight: 700;
            letter-spacing: 0.05em;
            color: #111827;
            margin: 0;
        }
        .no-brand-sub {
            font-size: 0.74rem;
            color: #6B7280;
            margin-top: 0.2rem;
        }

        .no-page-header {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 1.1rem;
            padding-bottom: 1.05rem;
            margin-bottom: 1.25rem;
            border-bottom: 1px solid #E5E7EB;
        }
        .no-header-copy {
            flex: 1 1 360px;
            min-width: 240px;
        }
        .no-header-art {
            flex: 0 0 auto;
            display: flex;
            align-items: center;
            justify-content: flex-end;
        }
        .no-hero-svg {
            max-width: 100%;
            height: auto;
            display: block;
        }
        .no-page-title {
            font-size: 1.72rem;
            font-weight: 700;
            letter-spacing: -0.025em;
            color: #111827;
            margin: 0;
            line-height: 1.2;
        }
        .no-page-sub {
            font-size: 0.92rem;
            color: #4B5563;
            margin-top: 0.35rem;
            line-height: 1.45;
        }
        .no-badge-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.45rem;
            margin-top: 0.7rem;
        }
        .no-badge {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            padding: 0.26rem 0.62rem;
            border-radius: 999px;
            background: #F3F4F6;
            border: 1px solid #D1D5DB;
            color: #374151;
            white-space: nowrap;
        }
        .no-badge-violet {
            border-color: #9CA3AF;
            background: #F9FAFB;
            color: #1F2937;
            font-weight: 500;
        }
        .no-badge-cyan {
            border-color: #D1D5DB;
            background: #FFFFFF;
            color: #374151;
        }

        .no-kpi-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(215px, 1fr));
            gap: 0.85rem;
            margin-bottom: 1.25rem;
        }
        .no-kpi-card {
            background: #FFFFFF;
            border: 1px solid #E5E7EB;
            border-radius: 12px;
            padding: 1rem 1.1rem;
            box-shadow: 0 1px 4px rgba(17, 24, 39, 0.04);
            position: relative;
            overflow: hidden;
        }
        .no-kpi-card::before {
            content: "";
            position: absolute;
            top: 0; left: 0; right: 0;
            height: 2.5px;
            background: var(--accent-color, #374151);
        }
        .no-kpi-label {
            font-size: 0.73rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #6B7280;
            margin-bottom: 0.38rem;
        }
        .no-kpi-value {
            font-family: 'JetBrains Mono', monospace;
            font-size: 1.46rem;
            font-weight: 700;
            color: #111827;
            line-height: 1.15;
            margin-bottom: 0.45rem;
        }
        .no-kpi-meta {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 0.4rem;
            flex-wrap: wrap;
        }
        .no-delta-pill {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            font-weight: 600;
            padding: 0.16rem 0.5rem;
            border-radius: 6px;
            border: 1px solid #E5E7EB;
        }
        .no-delta-pos { background: #F3F4F6; color: #111827; border-color: #9CA3AF; }
        .no-delta-neg { background: #F9FAFB; color: #991B1B; border-color: #D1D5DB; }
        .no-delta-warn { background: #F3F4F6; color: #374151; border-color: #D1D5DB; }
        .no-delta-neu { background: #F9FAFB; color: #4B5563; border-color: #E5E7EB; }
        .no-kpi-sub {
            font-size: 0.74rem;
            color: #6B7280;
        }

        .no-callout {
            border-radius: 12px;
            padding: 1.05rem 1.2rem;
            margin: 0.85rem 0 1.15rem 0;
            border: 1px solid #E5E7EB;
            background: #F9FAFB;
        }
        .no-callout-flex {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1.15rem;
        }
        .no-callout-copy {
            flex: 1 1 auto;
            min-width: 0;
        }
        .no-callout-art {
            flex: 0 0 auto;
        }
        .no-callout-title {
            font-size: 0.96rem;
            font-weight: 700;
            margin-bottom: 0.35rem;
            color: #111827;
        }
        .no-callout-body {
            font-size: 0.88rem;
            color: #374151;
            line-height: 1.58;
        }
        .no-tone-info { border-left: 3.5px solid #4B5563; background: #F9FAFB; }
        .no-tone-violet { border-left: 3.5px solid #1F2937; background: #F9FAFB; }
        .no-tone-warning { border-left: 3.5px solid #6B7280; background: #F3F4F6; }
        .no-tone-positive { border-left: 3.5px solid #1F2937; background: #F9FAFB; }
        .no-tone-negative { border-left: 3.5px solid #991B1B; background: #F9FAFB; }

        .no-section-title {
            display: flex;
            align-items: center;
            gap: 0.48rem;
            font-size: 1.03rem;
            font-weight: 600;
            color: #111827;
            margin: 1.15rem 0 0.55rem 0;
            letter-spacing: -0.01em;
        }
        .no-section-mark {
            display: inline-flex;
            align-items: center;
            flex: 0 0 auto;
        }

        .no-story-card {
            background: #FFFFFF;
            border: 1px solid #E5E7EB;
            border-radius: 12px;
            padding: 0.85rem 1rem 0.7rem 1rem;
            margin: 0.4rem 0 1.1rem 0;
            text-align: center;
            box-shadow: 0 1px 3px rgba(17, 24, 39, 0.03);
        }
        .no-story-svg {
            max-width: 100%;
            height: auto;
            display: inline-block;
        }
        .no-story-cap {
            font-size: 0.77rem;
            color: #4B5563;
            margin-top: 0.42rem;
            line-height: 1.4;
        }

        .no-vignette-wrap {
            margin: 1.05rem auto 0.5rem auto;
            text-align: center;
        }
        .no-vignette-svg {
            max-width: 100%;
            height: auto;
            display: inline-block;
        }
        .no-vignette-cap {
            font-size: 0.78rem;
            color: #6B7280;
            margin-top: 0.45rem;
        }

        .stDataFrame {
            border-radius: 10px;
            border: 1px solid #E5E7EB;
            overflow: hidden;
        }

        @media (max-width: 1024px) {
            .no-hero-svg { width: 236px; height: auto; }
        }

        @media (max-width: 768px) {
            .stMainBlockContainer,
            [data-testid="stMainBlockContainer"],
            .block-container {
                padding-left: 0.9rem !important;
                padding-right: 0.9rem !important;
                padding-top: 3.9rem !important;
            }
            .no-page-title { font-size: 1.35rem; }
            .no-kpi-value { font-size: 1.24rem; }
            .no-header-art { width: 100%; justify-content: flex-start; }
            .no-hero-svg { width: 260px; max-width: 100%; height: auto; }
            .no-callout-art { display: none; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def apply_plotly_theme(fig: go.Figure, title: str | None = None, height: int = 380) -> go.Figure:
    """Apply crisp Grey & White analytical styling to Plotly figures."""
    fig.update_layout(
        title=dict(
            text=title or "",
            font=dict(family="Inter, sans-serif", size=14, color=PALETTE["text_primary"]),
            x=0.01,
            xanchor="left",
        )
        if title
        else None,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F9FAFB",
        font=dict(family="Inter, sans-serif", size=12, color=PALETTE["text_secondary"]),
        height=height,
        margin=dict(l=52, r=28, t=54 if title else 42, b=52),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0.0,
            bgcolor="rgba(255, 255, 255, 0.92)",
            bordercolor="#E5E7EB",
            borderwidth=1,
            font=dict(size=11, color=PALETTE["text_primary"]),
        ),
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            bordercolor="#374151",
            font=dict(family="JetBrains Mono, monospace", size=12, color="#111827"),
        ),
    )
    fig.update_xaxes(
        automargin=True,
        gridcolor="#E5E7EB",
        zerolinecolor="#D1D5DB",
        tickfont=dict(color=PALETTE["text_secondary"]),
        title_font=dict(color=PALETTE["text_primary"]),
    )
    fig.update_yaxes(
        automargin=True,
        gridcolor="#E5E7EB",
        zerolinecolor="#D1D5DB",
        tickfont=dict(color=PALETTE["text_secondary"]),
        title_font=dict(color=PALETTE["text_primary"]),
    )
    return fig
