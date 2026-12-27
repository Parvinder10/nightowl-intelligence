"""Reusable HTML KPI cards, page headers, editorial illustrations, and evidence callouts."""

from __future__ import annotations

from dataclasses import dataclass
from html import escape

import streamlit as st

from app.components.illustrations import (
    CALLOUT_DOODLES,
    EMPTY_DESK_ILLUSTRATION,
    HERO_ILLUSTRATIONS,
    KPI_ICONS,
    SECTION_MARKS,
    STORY_PANELS,
    build_animated_midnight_scene_svg,
    svg_to_img,
)


@dataclass(frozen=True)
class KpiCardSpec:
    label: str
    value: str
    delta: str
    subtitle: str
    tone: str = "neu"  # pos | neg | warn | neu
    accent: str = "#8B5CF6"
    icon_key: str | None = None


def render_page_header(
    title: str,
    subtitle: str,
    badges: list[tuple[str, str]] | None = None,
    illustration_key: str | None = None,
) -> None:
    """Render standardized enterprise page header with scope badges and editorial hero illustration."""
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

    art_svg = HERO_ILLUSTRATIONS.get(illustration_key or "", "")
    art_img = (
        svg_to_img(
            art_svg,
            css_class="no-hero-svg",
            alt=f"{title} editorial illustration",
            width=304,
            height=108,
        )
        if art_svg
        else ""
    )
    art_html = f'<div class="no-header-art">{art_img}</div>' if art_img else ""

    html = (
        f'<div class="no-page-header">'
        f'<div class="no-header-copy"><h1 class="no-page-title">{escape(title)}</h1>'
        f'<div class="no-page-sub">{escape(subtitle)}</div>{badge_html}</div>'
        f'{art_html}'
        f'</div>'
    )
    st.html(html)


def render_kpi_grid(cards: list[KpiCardSpec]) -> None:
    """Render responsive CSS grid of animated KPI cards with optional micro-illustrations."""
    blocks = []
    for idx, c in enumerate(cards):
        tone_cls = f"no-delta-{c.tone}"
        icon_svg = KPI_ICONS.get(c.icon_key or "", "")
        icon_html = (
            f'<span class="no-kpi-icon">{svg_to_img(icon_svg, css_class="no-kpi-icon-svg", alt="", width=16, height=16)}</span>'
            if icon_svg
            else ""
        )
        delay_ms = idx * 45
        blocks.append(
            f'<div class="no-kpi-card" style="--accent-color: {escape(c.accent)}; animation-delay: {delay_ms}ms;">'
            f'<div class="no-kpi-head"><div class="no-kpi-label">{escape(c.label)}</div>{icon_html}</div>'
            f'<div class="no-kpi-value">{escape(c.value)}</div>'
            f'<div class="no-kpi-meta">'
            f'<span class="no-delta-pill {tone_cls}">{escape(c.delta)}</span>'
            f'<span class="no-kpi-sub">{escape(c.subtitle)}</span>'
            f'</div>'
            f'</div>'
        )
    st.html(f'<div class="no-kpi-grid">{"".join(blocks)}</div>')


def render_callout(
    title: str,
    body_html: str,
    tone: str = "info",
    doodle_key: str | None = None,
) -> None:
    """Render semantic executive callout box with optional editorial margin doodle."""
    doodle_svg = CALLOUT_DOODLES.get(doodle_key or "", "")
    if doodle_svg:
        doodle_img = svg_to_img(
            doodle_svg,
            css_class="no-callout-svg",
            alt="",
            width=92,
            height=74,
        )
        inner = (
            f'<div class="no-callout-flex">'
            f'<div class="no-callout-copy">'
            f'<div class="no-callout-title">{escape(title)}</div>'
            f'<div class="no-callout-body">{body_html}</div>'
            f'</div>'
            f'<div class="no-callout-art">{doodle_img}</div>'
            f'</div>'
        )
    else:
        inner = (
            f'<div class="no-callout-title">{escape(title)}</div>'
            f'<div class="no-callout-body">{body_html}</div>'
        )

    st.html(f'<div class="no-callout no-tone-{escape(tone)}">{inner}</div>')


def render_section_title(text: str, icon_key: str | None = None) -> None:
    mark_svg = SECTION_MARKS.get(icon_key or "", "")
    mark_img = (
        svg_to_img(mark_svg, css_class="no-section-svg", alt="", width=20, height=20)
        if mark_svg
        else ""
    )
    mark_html = f'<span class="no-section-mark">{mark_img}</span>' if mark_img else ""
    st.html(f'<div class="no-section-title">{mark_html}<span>{escape(text)}</span></div>')


def render_story_panel(story_key: str, caption: str = "") -> None:
    """Render wide grey-and-white visual storytelling schematic across section whitespace."""
    svg = STORY_PANELS.get(story_key, "")
    if not svg:
        return
    img_html = svg_to_img(
        svg,
        css_class="no-story-svg",
        alt=caption or "Analytical storytelling diagram",
        width=760,
        height=112,
    )
    cap_html = f'<div class="no-story-cap">{escape(caption)}</div>' if caption else ""
    st.html(f'<div class="no-story-card">{img_html}{cap_html}</div>')


def render_empty_vignette(caption: str = "") -> None:
    """Render editorial briefing desk vignette in empty conversational whitespace."""
    img_html = svg_to_img(
        EMPTY_DESK_ILLUSTRATION,
        css_class="no-vignette-svg",
        alt="Editorial analytical briefing workflow illustration",
        width=560,
        height=134,
    )
    cap_html = f'<div class="no-vignette-cap">{escape(caption)}</div>' if caption else ""
    st.html(f'<div class="no-vignette-wrap">{img_html}{cap_html}</div>')


def render_midnight_story_stage(
    *,
    night_share_pct: float,
    var_cm_ord: float,
    fixed_per_ord: float,
    net_cm_ord: float,
    best_city: str,
    best_city_cm: float,
    best_city_density: float,
    worst_city: str,
    worst_city_cm: float,
    worst_city_density: float,
    itt_lift_pct: float,
    itt_margin_diff: float,
    store_nights_count: int,
) -> None:
    """Render an animated 3-act midnight delivery storytelling centerpiece synced to live metrics."""
    scene_svg = build_animated_midnight_scene_svg(
        night_share_pct=night_share_pct,
        var_cm_ord=var_cm_ord,
        fixed_per_ord=fixed_per_ord,
        net_cm_ord=net_cm_ord,
        best_city=best_city,
        worst_city=worst_city,
    )
    scene_img = svg_to_img(
        scene_svg,
        css_class="no-stage-scene",
        alt="Animated midnight delivery story from 00:00 to 04:00 IST",
        width=880,
        height=124,
    )
    st.html(
        f"""
        <div class="no-story-stage">
          <div class="no-stage-top">
            <span class="no-live-dot"></span>
            <span class="no-stage-kicker">THE MIDNIGHT ECONOMY STORY — LIVE FILTERED TELEMETRY</span>
          </div>
          {scene_img}
          <div class="no-act-grid">
            <div class="no-act-card no-act-emerald">
              <div class="no-act-tag">ACT 1 • UNIT BASKET HEALTH</div>
              <div class="no-act-metric">+₹{var_cm_ord:,.2f} / order</div>
              <div class="no-act-desc">Variable contribution before fixed rent is healthy across {night_share_pct:.2f}% night order share.</div>
            </div>
            <div class="no-act-card no-act-amber">
              <div class="no-act-tag">ACT 2 • DARK-STORE DENSITY</div>
              <div class="no-act-metric">-₹{abs(fixed_per_ord):,.2f} / order</div>
              <div class="no-act-desc">{store_nights_count:,} store-nights split unevenly: {escape(best_city)} ({best_city_density:.1f}/night, ₹{best_city_cm:,.2f}) vs {escape(worst_city)} ({worst_city_density:.1f}/night, ₹{worst_city_cm:,.2f}).</div>
            </div>
            <div class="no-act-card no-act-violet">
              <div class="no-act-tag">ACT 3 • EXPERIMENT REALITY</div>
              <div class="no-act-metric">+{itt_lift_pct:.2f}% Vol | -₹{abs(itt_margin_diff):,.0f}</div>
              <div class="no-act-desc">Free delivery boosted order frequency without building daytime habits, pulling net margin to ₹{net_cm_ord:,.2f}/ord.</div>
            </div>
          </div>
        </div>
        """
    )
