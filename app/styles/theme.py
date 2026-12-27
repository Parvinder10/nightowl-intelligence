"""Design system, midnight navy palette, typography, and Plotly chart styling."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

PALETTE = {
    "bg_primary": "#070B14",
    "bg_surface": "#0E1526",
    "bg_card": "#131C31",
    "bg_card_alt": "#17223B",
    "border": "rgba(148, 163, 184, 0.16)",
    "border_strong": "rgba(139, 92, 246, 0.38)",
    "text_primary": "#F1F5F9",
    "text_secondary": "#94A3B8",
    "text_muted": "#64748B",
    "violet": "#8B5CF6",
    "violet_soft": "rgba(139, 92, 246, 0.16)",
    "cyan": "#06B6D4",
    "cyan_soft": "rgba(6, 182, 212, 0.14)",
    "green": "#10B981",
    "green_soft": "rgba(16, 185, 129, 0.14)",
    "red": "#EF4444",
    "red_soft": "rgba(239, 68, 68, 0.14)",
    "amber": "#F59E0B",
    "amber_soft": "rgba(245, 158, 11, 0.14)",
}


def inject_global_styles() -> None:
    """Apply enterprise dark B2B SaaS CSS without hiding mobile sidebar controls."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            color: #F1F5F9;
        }

        .stApp {
            background: radial-gradient(circle at 12% 0%, rgba(139, 92, 246, 0.10), transparent 36%),
                        radial-gradient(circle at 88% 4%, rgba(6, 182, 212, 0.08), transparent 34%),
                        #070B14;
        }

        /* Clean chrome while keeping mobile sidebar button accessible */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        [data-testid="stToolbar"] {right: 1rem;}
        header[data-testid="stHeader"] {
            background: rgba(7, 11, 20, 0.65);
            backdrop-filter: blur(8px);
        }

        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0B1020 0%, #090E1B 100%);
            border-right: 1px solid rgba(148, 163, 184, 0.14);
        }

        .stMainBlockContainer,
        [data-testid="stMainBlockContainer"],
        .block-container {
            padding-top: 3.9rem !important;
            padding-bottom: 3rem;
            padding-left: 2rem !important;
            padding-right: 2rem !important;
            max-width: 1440px !important;
            width: 100% !important;
        }

        .no-brand-box {
            padding: 0.9rem 1rem;
            border-radius: 14px;
            background: linear-gradient(135deg, rgba(139,92,246,0.16), rgba(6,182,212,0.10));
            border: 1px solid rgba(139, 92, 246, 0.30);
            margin-bottom: 1rem;
        }
        .no-brand-row {
            display: flex;
            align-items: center;
            gap: 0.65rem;
        }
        .no-brand-svg {
            flex: 0 0 auto;
            display: block;
        }
        .no-brand-title {
            font-size: 1.05rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            color: #F8FAFC;
            margin: 0;
        }
        .no-brand-sub {
            font-size: 0.76rem;
            color: #94A3B8;
            margin-top: 0.22rem;
        }

        .no-page-header {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 1rem;
            padding-bottom: 1rem;
            margin-bottom: 1.25rem;
            border-bottom: 1px solid rgba(148, 163, 184, 0.14);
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
            font-size: 1.7rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: #F8FAFC;
            margin: 0;
            line-height: 1.2;
        }
        .no-page-sub {
            font-size: 0.92rem;
            color: #94A3B8;
            margin-top: 0.3rem;
        }
        .no-badge-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.45rem;
            margin-top: 0.65rem;
        }
        .no-badge {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            padding: 0.28rem 0.62rem;
            border-radius: 999px;
            background: rgba(19, 28, 49, 0.95);
            border: 1px solid rgba(148, 163, 184, 0.22);
            color: #CBD5E1;
            white-space: nowrap;
        }
        .no-badge-violet {
            border-color: rgba(139, 92, 246, 0.45);
            background: rgba(139, 92, 246, 0.14);
            color: #DDD6FE;
        }
        .no-badge-cyan {
            border-color: rgba(6, 182, 212, 0.45);
            background: rgba(6, 182, 212, 0.12);
            color: #A5F3FC;
        }

        .no-kpi-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
            gap: 0.85rem;
            margin-bottom: 1.25rem;
        }
        .no-kpi-card {
            background: linear-gradient(180deg, rgba(19, 28, 49, 0.96) 0%, rgba(14, 21, 38, 0.96) 100%);
            border: 1px solid rgba(148, 163, 184, 0.15);
            border-radius: 14px;
            padding: 1rem 1.1rem;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.24);
            position: relative;
            overflow: hidden;
        }
        .no-kpi-card::before {
            content: "";
            position: absolute;
            top: 0; left: 0; right: 0;
            height: 2px;
            background: var(--accent-color, #8B5CF6);
            opacity: 0.85;
        }
        .no-kpi-label {
            font-size: 0.74rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #94A3B8;
            margin-bottom: 0.4rem;
        }
        .no-kpi-value {
            font-family: 'JetBrains Mono', monospace;
            font-size: 1.48rem;
            font-weight: 700;
            color: #F8FAFC;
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
            padding: 0.15rem 0.48rem;
            border-radius: 6px;
        }
        .no-delta-pos { background: rgba(16, 185, 129, 0.16); color: #34D399; }
        .no-delta-neg { background: rgba(239, 68, 68, 0.16); color: #F87171; }
        .no-delta-warn { background: rgba(245, 158, 11, 0.16); color: #FBBF24; }
        .no-delta-neu { background: rgba(6, 182, 212, 0.14); color: #67E8F9; }
        .no-kpi-sub {
            font-size: 0.75rem;
            color: #94A3B8;
        }

        .no-callout {
            border-radius: 14px;
            padding: 1.05rem 1.2rem;
            margin: 0.85rem 0 1.15rem 0;
            border: 1px solid rgba(148, 163, 184, 0.16);
            background: rgba(19, 28, 49, 0.88);
        }
        .no-callout-flex {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1.1rem;
        }
        .no-callout-copy {
            flex: 1 1 auto;
            min-width: 0;
        }
        .no-callout-art {
            flex: 0 0 auto;
            opacity: 0.92;
        }
        .no-callout-title {
            font-size: 0.96rem;
            font-weight: 700;
            margin-bottom: 0.35rem;
            color: #F8FAFC;
        }
        .no-callout-body {
            font-size: 0.88rem;
            color: #CBD5E1;
            line-height: 1.55;
        }
        .no-tone-info { border-left: 3px solid #06B6D4; }
        .no-tone-violet { border-left: 3px solid #8B5CF6; }
        .no-tone-warning { border-left: 3px solid #F59E0B; background: rgba(245, 158, 11, 0.06); }
        .no-tone-positive { border-left: 3px solid #10B981; background: rgba(16, 185, 129, 0.06); }
        .no-tone-negative { border-left: 3px solid #EF4444; background: rgba(239, 68, 68, 0.06); }

        .no-section-title {
            display: flex;
            align-items: center;
            gap: 0.48rem;
            font-size: 1.05rem;
            font-weight: 600;
            color: #F8FAFC;
            margin: 1.15rem 0 0.55rem 0;
            letter-spacing: -0.01em;
        }
        .no-section-mark {
            display: inline-flex;
            align-items: center;
            flex: 0 0 auto;
        }
        .no-vignette-wrap {
            margin: 1.15rem auto 0.5rem auto;
            text-align: center;
            opacity: 0.92;
        }
        .no-vignette-svg {
            max-width: 100%;
            height: auto;
            display: inline-block;
        }
        .no-vignette-cap {
            font-size: 0.78rem;
            color: #94A3B8;
            margin-top: 0.45rem;
        }

        @keyframes noPulseBeacon {
            0%, 100% { opacity: 0.95; }
            50% { opacity: 0.42; }
        }
        .no-svg-pulse {
            animation: noPulseBeacon 3.2s ease-in-out infinite;
        }
        @media (prefers-reduced-motion: reduce) {
            .no-svg-pulse { animation: none; }
        }

        .stDataFrame {
            border-radius: 12px;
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
                padding-top: 3.7rem !important;
            }
            .no-page-title { font-size: 1.35rem; }
            .no-kpi-value { font-size: 1.25rem; }
            .no-header-art { width: 100%; justify-content: flex-start; }
            .no-hero-svg { width: 256px; max-width: 100%; height: auto; }
            .no-callout-art { display: none; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def apply_plotly_theme(fig: go.Figure, title: str | None = None, height: int = 380) -> go.Figure:
    """Apply consistent dark analytical styling to Plotly figures."""
    fig.update_layout(
        title=dict(
            text=title or "",
            font=dict(family="Inter, sans-serif", size=15, color=PALETTE["text_primary"]),
            x=0.01,
            xanchor="left",
        )
        if title
        else None,
        paper_bgcolor="rgba(19, 28, 49, 0.45)",
        plot_bgcolor="rgba(11, 16, 32, 0.35)",
        font=dict(family="Inter, sans-serif", size=12, color=PALETTE["text_secondary"]),
        height=height,
        margin=dict(l=52, r=28, t=56 if title else 44, b=52),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0.0,
            bgcolor="rgba(11, 16, 32, 0.72)",
            bordercolor="rgba(148, 163, 184, 0.16)",
            borderwidth=1,
            font=dict(size=11, color=PALETTE["text_primary"]),
        ),
        hoverlabel=dict(
            bgcolor="#0F172A",
            bordercolor="#8B5CF6",
            font=dict(family="JetBrains Mono, monospace", size=12, color="#F8FAFC"),
        ),
    )
    fig.update_xaxes(
        automargin=True,
        gridcolor="rgba(148, 163, 184, 0.09)",
        zerolinecolor="rgba(148, 163, 184, 0.18)",
        tickfont=dict(color=PALETTE["text_secondary"]),
    )
    fig.update_yaxes(
        automargin=True,
        gridcolor="rgba(148, 163, 184, 0.09)",
        zerolinecolor="rgba(148, 163, 184, 0.18)",
        tickfont=dict(color=PALETTE["text_secondary"]),
    )
    return fig
