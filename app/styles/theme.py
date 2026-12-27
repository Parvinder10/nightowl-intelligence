"""Design system: vibrant NightOwl midnight navy palette, interactive hover states, and Plotly styling."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

PALETTE = {
    "bg_primary": "#070B14",
    "bg_surface": "#0E1629",
    "bg_card": "#131D35",
    "bg_card_alt": "#182542",
    "border": "rgba(148, 163, 184, 0.18)",
    "border_strong": "rgba(139, 92, 246, 0.48)",
    "text_primary": "#F8FAFC",
    "text_secondary": "#CBD5E1",
    "text_muted": "#94A3B8",
    # Signature NightOwl Nocturnal Accents
    "violet": "#8B5CF6",
    "violet_soft": "rgba(139, 92, 246, 0.18)",
    "cyan": "#06B6D4",
    "cyan_soft": "rgba(6, 182, 212, 0.16)",
    "green": "#10B981",
    "green_soft": "rgba(16, 185, 129, 0.16)",
    "red": "#F43F5E",
    "red_soft": "rgba(244, 63, 94, 0.16)",
    "amber": "#F59E0B",
    "amber_soft": "rgba(245, 158, 11, 0.16)",
    "indigo": "#6366F1",
}


def inject_global_styles() -> None:
    """Apply rich, interactive NightOwl midnight CSS while preserving responsive sidebar controls."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            color: #F8FAFC;
        }

        .stApp {
            background: radial-gradient(circle at 12% 0%, rgba(139, 92, 246, 0.15), transparent 40%),
                        radial-gradient(circle at 86% 6%, rgba(6, 182, 212, 0.12), transparent 36%),
                        radial-gradient(circle at 50% 95%, rgba(245, 158, 11, 0.05), transparent 42%),
                        #070B14;
        }

        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        [data-testid="stToolbar"] {right: 1rem;}
        header[data-testid="stHeader"] {
            background: rgba(7, 11, 20, 0.72);
            backdrop-filter: blur(10px);
            border-bottom: 1px solid rgba(139, 92, 246, 0.18);
        }

        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0B1222 0%, #070B15 100%);
            border-right: 1px solid rgba(139, 92, 246, 0.22);
        }
        section[data-testid="stSidebar"] .stCaption,
        section[data-testid="stSidebar"] small {
            color: #94A3B8 !important;
        }

        /* NightOwl violet-tinted multiselect chips */
        [data-baseweb="tag"] {
            background: linear-gradient(135deg, rgba(139, 92, 246, 0.26), rgba(6, 182, 212, 0.18)) !important;
            color: #F5F3FF !important;
            border: 1px solid rgba(139, 92, 246, 0.45) !important;
            border-radius: 7px !important;
        }
        [data-baseweb="tag"] span {
            color: #F5F3FF !important;
        }

        /* Interactive glowing buttons */
        .stButton > button,
        .stDownloadButton > button {
            background: linear-gradient(135deg, rgba(19, 29, 53, 0.96), rgba(14, 22, 41, 0.96));
            color: #F8FAFC;
            border: 1px solid rgba(139, 92, 246, 0.36);
            border-radius: 9px;
            font-weight: 500;
            transition: transform 0.16s ease, border-color 0.16s ease, box-shadow 0.16s ease;
        }
        .stButton > button:hover,
        .stDownloadButton > button:hover {
            transform: translateY(-1px);
            border-color: #22D3EE;
            box-shadow: 0 4px 16px rgba(6, 182, 212, 0.22);
            color: #FFFFFF;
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
            padding: 0.78rem 0.85rem;
            border-radius: 12px;
            background: linear-gradient(135deg, rgba(139,92,246,0.20), rgba(6,182,212,0.12));
            border: 1px solid rgba(139, 92, 246, 0.38);
            box-shadow: 0 6px 20px rgba(7, 11, 20, 0.45);
            margin-bottom: 1rem;
            box-sizing: border-box;
            max-width: 100%;
            overflow: hidden;
        }
        .no-brand-row {
            display: flex;
            align-items: center;
            gap: 0.58rem;
            min-width: 0;
        }
        .no-brand-row > div {
            flex: 1 1 auto;
            min-width: 0;
        }
        .no-brand-svg {
            flex: 0 0 auto;
            display: block;
            width: 38px;
            height: auto;
        }
        .no-brand-title {
            font-size: 0.84rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            line-height: 1.2;
            color: #F8FAFC;
            margin: 0;
            word-break: break-word;
        }
        .no-brand-sub {
            font-size: 0.71rem;
            line-height: 1.3;
            color: #CBD5E1;
            margin-top: 0.18rem;
        }

        .no-page-header {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 1.1rem;
            padding-bottom: 1.05rem;
            margin-bottom: 1.25rem;
            border-bottom: 1px solid rgba(148, 163, 184, 0.16);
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
            filter: drop-shadow(0 8px 20px rgba(6, 182, 212, 0.16));
            transition: transform 0.22s ease, filter 0.22s ease;
        }
        .no-hero-svg:hover {
            transform: scale(1.018);
            filter: drop-shadow(0 10px 26px rgba(139, 92, 246, 0.28));
        }
        .no-page-title {
            font-size: 1.74rem;
            font-weight: 700;
            letter-spacing: -0.025em;
            background: linear-gradient(90deg, #F8FAFC 0%, #E0E7FF 55%, #A5F3FC 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin: 0;
            line-height: 1.22;
        }
        .no-page-sub {
            font-size: 0.92rem;
            color: #94A3B8;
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
            padding: 0.27rem 0.65rem;
            border-radius: 999px;
            background: rgba(19, 29, 53, 0.95);
            border: 1px solid rgba(245, 158, 11, 0.38);
            color: #FDE68A;
            white-space: nowrap;
        }
        .no-badge-violet {
            border-color: rgba(139, 92, 246, 0.50);
            background: rgba(139, 92, 246, 0.16);
            color: #DDD6FE;
        }
        .no-badge-cyan {
            border-color: rgba(6, 182, 212, 0.48);
            background: rgba(6, 182, 212, 0.14);
            color: #A5F3FC;
        }

        @keyframes noCardIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        @keyframes noDotPulse {
            0%, 100% { box-shadow: 0 0 0 0 rgba(34, 211, 238, 0.55); opacity: 1; }
            50% { box-shadow: 0 0 0 6px rgba(34, 211, 238, 0); opacity: 0.72; }
        }

        .no-kpi-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0.9rem;
            margin-bottom: 1.25rem;
        }
        .no-kpi-card {
            background: linear-gradient(180deg, rgba(20, 30, 56, 0.96) 0%, rgba(13, 20, 38, 0.96) 100%);
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 14px;
            padding: 1rem 1.1rem;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.28);
            position: relative;
            overflow: hidden;
            animation: noCardIn 0.32s cubic-bezier(0.22, 1, 0.36, 1) both;
            transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
        }
        .no-kpi-card:hover {
            transform: translateY(-3px);
            border-color: var(--accent-color, #8B5CF6);
            box-shadow: 0 14px 32px rgba(7, 11, 20, 0.52);
        }
        .no-kpi-card::before {
            content: "";
            position: absolute;
            top: 0; left: 0; right: 0;
            height: 2.5px;
            background: linear-gradient(90deg, var(--accent-color, #8B5CF6), rgba(248, 250, 252, 0.45), var(--accent-color, #8B5CF6));
        }
        .no-kpi-head {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.45rem;
            margin-bottom: 0.35rem;
        }
        .no-kpi-label {
            font-size: 0.72rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #94A3B8;
            margin: 0;
        }
        .no-kpi-icon {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 24px;
            height: 24px;
            border-radius: 7px;
            background: rgba(15, 23, 42, 0.78);
            border: 1px solid rgba(148, 163, 184, 0.20);
            flex: 0 0 auto;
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
            padding: 0.16rem 0.5rem;
            border-radius: 6px;
        }
        .no-delta-pos { background: rgba(16, 185, 129, 0.16); color: #34D399; }
        .no-delta-neg { background: rgba(244, 63, 94, 0.16); color: #FDA4AF; }
        .no-delta-warn { background: rgba(245, 158, 11, 0.16); color: #FCD34D; }
        .no-delta-neu { background: rgba(6, 182, 212, 0.15); color: #67E8F9; }
        .no-kpi-sub {
            font-size: 0.74rem;
            color: #94A3B8;
        }

        .no-callout {
            border-radius: 14px;
            padding: 1.05rem 1.2rem;
            margin: 0.85rem 0 1.15rem 0;
            border: 1px solid rgba(148, 163, 184, 0.16);
            background: rgba(19, 29, 53, 0.88);
            transition: border-color 0.18s ease;
        }
        .no-callout:hover {
            border-color: rgba(139, 92, 246, 0.38);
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
            color: #F8FAFC;
        }
        .no-callout-body {
            font-size: 0.88rem;
            color: #CBD5E1;
            line-height: 1.58;
        }
        .no-tone-info { border-left: 3.5px solid #06B6D4; }
        .no-tone-violet { border-left: 3.5px solid #8B5CF6; background: linear-gradient(90deg, rgba(139,92,246,0.08), rgba(19,29,53,0.9)); }
        .no-tone-warning { border-left: 3.5px solid #F59E0B; background: rgba(245, 158, 11, 0.06); }
        .no-tone-positive { border-left: 3.5px solid #10B981; background: rgba(16, 185, 129, 0.06); }
        .no-tone-negative { border-left: 3.5px solid #F43F5E; background: rgba(244, 63, 94, 0.06); }

        .no-section-title {
            display: flex;
            align-items: center;
            gap: 0.48rem;
            font-size: 1.04rem;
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

        .no-story-card {
            background: linear-gradient(135deg, rgba(16, 26, 48, 0.96) 0%, rgba(10, 16, 32, 0.98) 100%);
            border: 1.5px solid rgba(34, 211, 238, 0.38);
            border-radius: 15px;
            padding: 0.9rem 1rem 0.78rem 1rem;
            margin: 0.45rem 0 1.2rem 0;
            text-align: center;
            box-shadow: 0 10px 28px rgba(0, 0, 0, 0.38), 0 0 22px rgba(139, 92, 246, 0.10);
            transition: border-color 0.2s ease, box-shadow 0.2s ease;
        }
        .no-story-card:hover {
            border-color: rgba(34, 211, 238, 0.68);
            box-shadow: 0 14px 34px rgba(0, 0, 0, 0.45), 0 0 28px rgba(6, 182, 212, 0.18);
        }
        .no-story-svg {
            max-width: 100%;
            height: auto;
            display: inline-block;
        }
        .no-story-cap {
            font-size: 0.78rem;
            color: #CBD5E1;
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
            font-size: 0.79rem;
            color: #94A3B8;
            margin-top: 0.45rem;
        }

        .no-story-stage {
            background: linear-gradient(155deg, rgba(16, 25, 48, 0.96) 0%, rgba(9, 14, 28, 0.98) 100%);
            border: 1.5px solid rgba(139, 92, 246, 0.48);
            border-radius: 16px;
            padding: 1rem 1.1rem 1.05rem 1.1rem;
            margin-bottom: 1.2rem;
            box-shadow: 0 12px 32px rgba(0, 0, 0, 0.42), 0 0 24px rgba(139, 92, 246, 0.12);
            animation: noCardIn 0.42s ease both;
        }

        [data-testid="stPlotlyChart"] {
            background: linear-gradient(160deg, rgba(16, 26, 48, 0.95) 0%, rgba(10, 16, 32, 0.98) 100%);
            border: 1.5px solid rgba(139, 92, 246, 0.40);
            border-radius: 16px;
            padding: 0.72rem 0.75rem 0.38rem 0.75rem;
            box-shadow: 0 12px 30px rgba(0, 0, 0, 0.42), 0 0 20px rgba(6, 182, 212, 0.08);
            transition: border-color 0.2s ease, box-shadow 0.2s ease;
            margin-bottom: 0.65rem;
        }
        [data-testid="stPlotlyChart"]:hover {
            border-color: rgba(34, 211, 238, 0.66);
            box-shadow: 0 14px 36px rgba(0, 0, 0, 0.48), 0 0 26px rgba(6, 182, 212, 0.16);
        }
        .no-stage-top {
            display: flex;
            align-items: center;
            gap: 0.52rem;
            margin-bottom: 0.68rem;
        }
        .no-live-dot {
            width: 8px;
            height: 8px;
            border-radius: 999px;
            background: #22D3EE;
            animation: noDotPulse 2.4s ease-in-out infinite;
            flex: 0 0 auto;
        }
        .no-stage-kicker {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.73rem;
            font-weight: 600;
            letter-spacing: 0.08em;
            color: #A5F3FC;
        }
        .no-stage-scene {
            width: 100%;
            max-width: 100%;
            height: auto;
            display: block;
            margin: 0 auto 0.85rem auto;
            border-radius: 10px;
        }
        .no-act-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 0.75rem;
        }
        .no-act-card {
            background: rgba(15, 23, 42, 0.86);
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 11px;
            padding: 0.72rem 0.9rem;
            transition: transform 0.18s ease, border-color 0.18s ease;
        }
        .no-act-card:hover {
            transform: translateY(-2px);
        }
        .no-act-emerald { border-top: 2px solid #10B981; }
        .no-act-amber { border-top: 2px solid #F59E0B; }
        .no-act-violet { border-top: 2px solid #8B5CF6; }
        .no-act-tag {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.68rem;
            font-weight: 600;
            letter-spacing: 0.06em;
            color: #94A3B8;
            margin-bottom: 0.25rem;
        }
        .no-act-metric {
            font-family: 'JetBrains Mono', monospace;
            font-size: 1.06rem;
            font-weight: 700;
            color: #F8FAFC;
            margin-bottom: 0.22rem;
        }
        .no-act-desc {
            font-size: 0.78rem;
            color: #CBD5E1;
            line-height: 1.42;
        }

        @media (prefers-reduced-motion: reduce) {
            .no-kpi-card, .no-story-stage, .no-live-dot { animation: none !important; }
        }

        .stDataFrame {
            border-radius: 12px;
            border: 1px solid rgba(148, 163, 184, 0.16);
            overflow: hidden;
        }

        @media (max-width: 1024px) {
            .no-hero-svg { width: 236px; height: auto; }
            .no-kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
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
            .no-kpi-grid { grid-template-columns: 1fr; }
            .no-kpi-value { font-size: 1.24rem; }
            .no-header-art { width: 100%; justify-content: flex-start; }
            .no-hero-svg { width: 260px; max-width: 100%; height: auto; }
            .no-act-grid { grid-template-columns: 1fr; }
            .no-callout-art { display: none; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def apply_plotly_theme(fig: go.Figure, title: str | None = None, height: int = 380) -> go.Figure:
    """Apply highlighted NightOwl midnight styling to interactive Plotly visualizations."""
    fig.update_layout(
        title=dict(
            text=title or "",
            font=dict(family="Inter, sans-serif", size=14, color=PALETTE["text_primary"]),
            x=0.01,
            xanchor="left",
        )
        if title
        else None,
        paper_bgcolor="rgba(0, 0, 0, 0)",
        plot_bgcolor="rgba(8, 13, 27, 0.68)",
        font=dict(family="Inter, sans-serif", size=12, color=PALETTE["text_secondary"]),
        height=height,
        margin=dict(l=52, r=28, t=54 if title else 42, b=52),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0.0,
            bgcolor="rgba(11, 16, 32, 0.86)",
            bordercolor="rgba(139, 92, 246, 0.34)",
            borderwidth=1,
            font=dict(size=11, color=PALETTE["text_primary"]),
        ),
        hoverlabel=dict(
            bgcolor="#0F172A",
            bordercolor="#22D3EE",
            font=dict(family="JetBrains Mono, monospace", size=12, color="#F8FAFC"),
        ),
    )
    fig.update_xaxes(
        automargin=True,
        gridcolor="rgba(148, 163, 184, 0.14)",
        zerolinecolor="rgba(148, 163, 184, 0.28)",
        tickfont=dict(color="#E2E8F0"),
        title_font=dict(color=PALETTE["text_primary"]),
    )
    fig.update_yaxes(
        automargin=True,
        gridcolor="rgba(148, 163, 184, 0.14)",
        zerolinecolor="rgba(148, 163, 184, 0.28)",
        tickfont=dict(color="#E2E8F0"),
        title_font=dict(color=PALETTE["text_primary"]),
    )
    return fig
