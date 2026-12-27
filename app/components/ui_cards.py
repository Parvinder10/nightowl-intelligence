"""Reusable HTML KPI cards, page headers, and evidence callouts."""

from __future__ import annotations

from dataclasses import dataclass
from html import escape

import streamlit as st


@dataclass(frozen=True)
class KpiCardSpec:
    label: str
    value: str
    delta: str
    subtitle: str
    tone: str = "neu"  # pos | neg | warn | neu
    accent: str = "#8B5CF6"


def render_page_header(title: str, subtitle: str, badges: list[tuple[str, str]] | None = None) -> None:
    """Render standardized SaaS page header with contextual scope badges."""
    badge_html = ""
    if badges:
        items = []
        for text, kind in badges:
            cls = "no-badge"
            if kind == "violet":
                cls += " no-badge-violet"
            elif kind == "cyan":
                cls += " no-badge-cyan"
            items.append(f'<span class="{cls}">{escape(text)}</span>')
        badge_html = f'<div class="no-badge-row">{"".join(items)}</div>'

    html = (
        f'<div class="no-page-header">'
        f'<div><h1 class="no-page-title">{escape(title)}</h1>'
        f'<div class="no-page-sub">{escape(subtitle)}</div></div>'
        f'{badge_html}'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def render_kpi_grid(cards: list[KpiCardSpec]) -> None:
    """Render responsive CSS grid of KPI cards (zero-indentation HTML prevents Markdown code blocks)."""
    blocks = []
    for c in cards:
        tone_cls = f"no-delta-{c.tone}"
        blocks.append(
            f'<div class="no-kpi-card" style="--accent-color: {escape(c.accent)};">'
            f'<div class="no-kpi-label">{escape(c.label)}</div>'
            f'<div class="no-kpi-value">{escape(c.value)}</div>'
            f'<div class="no-kpi-meta">'
            f'<span class="no-delta-pill {tone_cls}">{escape(c.delta)}</span>'
            f'<span class="no-kpi-sub">{escape(c.subtitle)}</span>'
            f'</div>'
            f'</div>'
        )
    st.markdown(f'<div class="no-kpi-grid">{"".join(blocks)}</div>', unsafe_allow_html=True)


def render_callout(title: str, body_html: str, tone: str = "info") -> None:
    """Render semantic executive callout box (info | violet | warning | positive | negative)."""
    html = (
        f'<div class="no-callout no-tone-{escape(tone)}">'
        f'<div class="no-callout-title">{escape(title)}</div>'
        f'<div class="no-callout-body">{body_html}</div>'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def render_section_title(text: str) -> None:
    st.markdown(f'<div class="no-section-title">{escape(text)}</div>', unsafe_allow_html=True)
