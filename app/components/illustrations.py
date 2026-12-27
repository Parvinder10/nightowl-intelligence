"""Original editorial SVG illustrations and hand-drawn doodles for NightOwl Intelligence."""

from __future__ import annotations

import base64
from html import escape

# Editorial Illustration Palette (harmonized with NightOwl midnight canvas)
INK = "#142238"
NAVY = "#1D3454"
COBALT = "#345FE3"
PORCELAIN = "#F3EEE3"
PAPER = "#FCFBF8"
GOLD = "#D4B779"
CORAL = "#D76D64"
FOREST = "#31765C"

MONO_FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"


def _compact(svg: str) -> str:
    return " ".join(svg.strip().split())


def svg_to_img(
    svg: str,
    *,
    css_class: str = "",
    alt: str = "",
    width: int | None = None,
    height: int | None = None,
) -> str:
    """Encode an inline SVG string as a base64 data-URI <img> so Streamlit DOMPurify preserves it."""
    if not svg:
        return ""
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    attrs = [f'src="data:image/svg+xml;base64,{b64}"', f'alt="{escape(alt)}"']
    if css_class:
        attrs.append(f'class="{escape(css_class)}"')
    if width is not None:
        attrs.append(f'width="{width}"')
    if height is not None:
        attrs.append(f'height="{height}"')
    attrs.append('decoding="async"')
    return f'<img {" ".join(attrs)} />'


SIDEBAR_EMBLEM_SVG = _compact(
    f"""
    <svg viewBox="0 0 46 32" width="46" height="32" fill="none" xmlns="http://www.w3.org/2000/svg">
      <style>@keyframes p{{0%,100%{{opacity:.95}}50%{{opacity:.4}}}} .dot{{animation:p 3.2s ease-in-out infinite}}</style>
      <rect x="1" y="1" width="44" height="30" rx="7" fill="{INK}" stroke="{GOLD}" stroke-opacity="0.45" stroke-width="1"/>
      <path d="M4 25H42" stroke="{PORCELAIN}" stroke-opacity="0.32" stroke-width="1" stroke-linecap="round"/>
      <rect x="7" y="14" width="6" height="11" fill="{NAVY}" stroke="{PORCELAIN}" stroke-opacity="0.65" stroke-width="1"/>
      <rect x="15" y="10" width="7" height="15" fill="{NAVY}" stroke="{PORCELAIN}" stroke-opacity="0.75" stroke-width="1"/>
      <rect x="24" y="16" width="6" height="9" fill="{NAVY}" stroke="{PORCELAIN}" stroke-opacity="0.6" stroke-width="1"/>
      <rect x="17" y="13" width="1.5" height="1.5" fill="{GOLD}"/>
      <rect x="19.5" y="17" width="1.5" height="1.5" fill="{GOLD}"/>
      <path d="M35.5 7.5A4.8 4.8 0 1 0 40 13.8A3.8 3.8 0 1 1 35.5 7.5Z" fill="{GOLD}" stroke="{PAPER}" stroke-width="0.8"/>
      <circle cx="34" cy="21" r="2.2" fill="{COBALT}" class="dot"/>
    </svg>
    """
)


HERO_ILLUSTRATIONS: dict[str, str] = {
    "executive_overview": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 240 88" width="240" height="88" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Midnight skyline, 00 to 04 IST clock, and grocery parcel sketch">
          <rect x="2" y="2" width="236" height="84" rx="10" fill="{INK}" fill-opacity="0.65" stroke="{PORCELAIN}" stroke-opacity="0.14" stroke-width="1"/>
          <path d="M12 72H148" stroke="{PORCELAIN}" stroke-opacity="0.28" stroke-width="1.2" stroke-linecap="round" stroke-dasharray="3 3"/>
          <!-- Midnight skyline silhouette -->
          <path d="M18 72V44H30V72M30 72V32H44V72M44 72V48H55V72M55 72V24H70V72M70 72V40H84V72" fill="{NAVY}" stroke="{PORCELAIN}" stroke-opacity="0.72" stroke-width="1.3" stroke-linejoin="round"/>
          <rect x="34" y="38" width="2.2" height="2.2" fill="{GOLD}"/><rect x="39" y="45" width="2.2" height="2.2" fill="{GOLD}"/>
          <rect x="59" y="30" width="2.2" height="2.2" fill="{GOLD}"/><rect x="64" y="37" width="2.2" height="2.2" fill="{GOLD}"/>
          <rect x="59" y="52" width="2.2" height="2.2" fill="{GOLD}"/>
          <path d="M22 19A5.5 5.5 0 1 0 28 26.2A4.4 4.4 0 1 1 22 19Z" fill="{GOLD}" opacity="0.9"/>
          <!-- Isometric grocery delivery bag & parcel -->
          <g transform="translate(96, 26)">
            <path d="M8 14L20 8L32 14V38L20 44L8 38V14Z" fill="{NAVY}" stroke="{PORCELAIN}" stroke-width="1.5" stroke-linejoin="round"/>
            <path d="M8 14L20 20L32 14" stroke="{PORCELAIN}" stroke-width="1.4"/>
            <path d="M20 20V44" stroke="{PORCELAIN}" stroke-opacity="0.65" stroke-width="1.2"/>
            <path d="M14 11C14 6.5 26 6.5 26 11" stroke="{GOLD}" stroke-width="1.5" stroke-linecap="round"/>
            <path d="M27 28L37 23L46 28V39L37 44L27 39V28Z" fill="{INK}" stroke="{COBALT}" stroke-width="1.4" stroke-linejoin="round"/>
            <path d="M27 28L37 33L46 28" stroke="{COBALT}" stroke-width="1.2"/>
          </g>
          <!-- 00:00 - 04:00 IST clock -->
          <g transform="translate(158, 18)">
            <circle cx="22" cy="22" r="19" fill="{INK}" stroke="{PORCELAIN}" stroke-opacity="0.82" stroke-width="1.5"/>
            <path d="M22 3A19 19 0 0 1 38.4 31.5L22 22Z" fill="{GOLD}" fill-opacity="0.22"/>
            <path d="M22 3A19 19 0 0 1 38.4 31.5" stroke="{GOLD}" stroke-width="2.2" stroke-linecap="round"/>
            <path d="M22 22V10M22 22L33 28.5" stroke="{PAPER}" stroke-width="1.6" stroke-linecap="round"/>
            <circle cx="22" cy="22" r="2" fill="{GOLD}"/>
            <text x="22" y="54" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7.5" font-weight="600">00–04 IST</text>
          </g>
          <!-- Editorial margin arrows (Vol up vs Margin down) -->
          <path d="M210 26L216 18L222 26M216 18V36" stroke="{FOREST}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M210 54L216 62L222 54M216 44V62" stroke="{CORAL}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        """
    ),
    "unit_economics": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 240 88" width="240" height="88" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Ledger receipt, stacked coins, rider cost, and contribution margin sketch">
          <rect x="2" y="2" width="236" height="84" rx="10" fill="{INK}" fill-opacity="0.65" stroke="{PORCELAIN}" stroke-opacity="0.14" stroke-width="1"/>
          <!-- Financial ledger receipt -->
          <path d="M16 12H70V74L64 70L58 74L52 70L46 74L40 70L34 74L28 70L22 74L16 70V12Z" fill="{NAVY}" stroke="{PORCELAIN}" stroke-width="1.4" stroke-linejoin="round"/>
          <path d="M24 22H54M24 30H62M24 38H48M24 46H58" stroke="{PORCELAIN}" stroke-opacity="0.68" stroke-width="1.3" stroke-linecap="round"/>
          <path d="M24 58H62" stroke="{GOLD}" stroke-width="1.4" stroke-dasharray="2 2"/>
          <text x="24" y="67" fill="{CORAL}" font-family="{MONO_FONT}" font-size="8" font-weight="700">-₹24.36</text>
          <!-- Stacked coins & parcel -->
          <g transform="translate(84, 24)">
            <ellipse cx="14" cy="34" rx="12" ry="4.5" fill="{INK}" stroke="{GOLD}" stroke-width="1.3"/>
            <path d="M2 27V34C2 36.5 7.4 38.5 14 38.5C20.6 38.5 26 36.5 26 34V27" stroke="{GOLD}" stroke-width="1.3"/>
            <ellipse cx="14" cy="27" rx="12" ry="4.5" fill="{NAVY}" stroke="{GOLD}" stroke-width="1.3"/>
            <ellipse cx="14" cy="20" rx="12" ry="4.5" fill="{NAVY}" stroke="{GOLD}" stroke-width="1.4"/>
            <text x="14" y="22.5" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7" font-weight="700">₹</text>
          </g>
          <!-- Mini delivery parcel & rider motion lines -->
          <g transform="translate(124, 20)">
            <path d="M4 18L16 12L28 18V32L16 38L4 32V18Z" fill="{NAVY}" stroke="{COBALT}" stroke-width="1.4" stroke-linejoin="round"/>
            <path d="M4 18L16 24L28 18M16 24V38" stroke="{COBALT}" stroke-width="1.2"/>
            <path d="M-4 24H1M-6 29H0" stroke="{PORCELAIN}" stroke-opacity="0.55" stroke-width="1.2" stroke-linecap="round"/>
            <text x="16" y="50" text-anchor="middle" fill="{PORCELAIN}" fill-opacity="0.8" font-family="{MONO_FONT}" font-size="7">₹58+₹7</text>
          </g>
          <!-- Circled contribution margin callout -->
          <g transform="translate(168, 16)">
            <path d="M6 34H58" stroke="{PORCELAIN}" stroke-opacity="0.4" stroke-width="1.1"/>
            <rect x="10" y="14" width="12" height="20" rx="2" fill="{FOREST}" fill-opacity="0.75" stroke="{PAPER}" stroke-opacity="0.7" stroke-width="1"/>
            <rect x="26" y="34" width="12" height="20" rx="2" fill="{CORAL}" fill-opacity="0.8" stroke="{PAPER}" stroke-opacity="0.7" stroke-width="1"/>
            <ellipse cx="47" cy="24" rx="14" ry="11" stroke="{GOLD}" stroke-width="1.4" stroke-dasharray="3 2" transform="rotate(-8 47 24)"/>
            <text x="47" y="27" text-anchor="middle" fill="{PAPER}" font-family="{MONO_FONT}" font-size="7.5" font-weight="700">+Var</text>
          </g>
        </svg>
        """
    ),
    "city_intelligence": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 240 88" width="240" height="88" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="4-city skyline network and dark-store delivery connections">
          <rect x="2" y="2" width="236" height="84" rx="10" fill="{INK}" fill-opacity="0.65" stroke="{PORCELAIN}" stroke-opacity="0.14" stroke-width="1"/>
          <!-- 4 Minimal City Skylines -->
          <path d="M16 68V42H26V68M26 68V34H38V68" fill="{NAVY}" stroke="{FOREST}" stroke-width="1.3"/>
          <path d="M68 68V38H78V68M78 68V28H90V68" fill="{NAVY}" stroke="{COBALT}" stroke-width="1.3"/>
          <path d="M126 68V46H136V68M136 68V40H148V68" fill="{NAVY}" stroke="{GOLD}" stroke-width="1.3"/>
          <path d="M180 68V48H190V68M190 68V42H204V68" fill="{NAVY}" stroke="{CORAL}" stroke-width="1.3"/>
          <!-- Connecting delivery network arcs -->
          <path d="M36 30C52 14 68 14 82 26" stroke="{COBALT}" stroke-width="1.4" stroke-dasharray="3 3" stroke-linecap="round"/>
          <path d="M88 26C106 12 122 18 138 36" stroke="{GOLD}" stroke-width="1.3" stroke-dasharray="3 3" stroke-linecap="round"/>
          <path d="M146 36C162 24 176 26 192 38" stroke="{CORAL}" stroke-width="1.3" stroke-dasharray="3 3" stroke-linecap="round"/>
          <!-- Location pins -->
          <circle cx="32" cy="28" r="3.5" fill="{FOREST}" stroke="{PAPER}" stroke-width="1"/>
          <circle cx="84" cy="24" r="3.5" fill="{COBALT}" stroke="{PAPER}" stroke-width="1"/>
          <circle cx="140" cy="34" r="3.5" fill="{GOLD}" stroke="{PAPER}" stroke-width="1"/>
          <circle cx="194" cy="36" r="3.5" fill="{CORAL}" stroke="{PAPER}" stroke-width="1"/>
          <text x="28" y="79" text-anchor="middle" fill="{PORCELAIN}" font-family="{MONO_FONT}" font-size="7">BEN</text>
          <text x="80" y="79" text-anchor="middle" fill="{PORCELAIN}" font-family="{MONO_FONT}" font-size="7">MUM</text>
          <text x="138" y="79" text-anchor="middle" fill="{PORCELAIN}" font-family="{MONO_FONT}" font-size="7">GUR</text>
          <text x="193" y="79" text-anchor="middle" fill="{PORCELAIN}" font-family="{MONO_FONT}" font-size="7">HYD</text>
          <path d="M214 22L220 16M220 16L220 22M220 16H214" stroke="{GOLD}" stroke-width="1.3" stroke-linecap="round"/>
          <text x="218" y="34" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="6.5">2.0x</text>
        </svg>
        """
    ),
    "experiment_analysis": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 240 88" width="240" height="88" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Randomized split-path A/B diagram and statistical curve">
          <rect x="2" y="2" width="236" height="84" rx="10" fill="{INK}" fill-opacity="0.65" stroke="{PORCELAIN}" stroke-opacity="0.14" stroke-width="1"/>
          <!-- Split randomization tree -->
          <circle cx="28" cy="44" r="10" fill="{NAVY}" stroke="{PORCELAIN}" stroke-width="1.4"/>
          <text x="28" y="47" text-anchor="middle" fill="{PAPER}" font-family="{MONO_FONT}" font-size="7" font-weight="700">42K</text>
          <path d="M38 40L68 24M38 48L68 64" stroke="{PORCELAIN}" stroke-opacity="0.75" stroke-width="1.5" stroke-linecap="round"/>
          <rect x="70" y="13" width="60" height="22" rx="6" fill="{NAVY}" stroke="{COBALT}" stroke-width="1.4"/>
          <text x="100" y="27" text-anchor="middle" fill="{PAPER}" font-family="{MONO_FONT}" font-size="7.5">FREE (₹0)</text>
          <rect x="70" y="53" width="60" height="22" rx="6" fill="{NAVY}" stroke="{GOLD}" stroke-width="1.4"/>
          <text x="100" y="67" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7.5">CTRL (₹25)</text>
          <!-- Statistical distribution curve & annotations -->
          <path d="M148 64C158 64 162 24 176 24C190 24 194 64 204 64" stroke="{PORCELAIN}" stroke-width="1.5" stroke-linecap="round"/>
          <path d="M162 64C172 64 178 30 190 30C202 30 208 64 218 64" stroke="{COBALT}" stroke-width="1.5" stroke-dasharray="3 2" stroke-linecap="round"/>
          <path d="M144 64H224" stroke="{PORCELAIN}" stroke-opacity="0.35" stroke-width="1.1"/>
          <text x="184" y="17" text-anchor="middle" fill="{FOREST}" font-family="{MONO_FONT}" font-size="8" font-weight="700">+14.85% Vol</text>
          <text x="184" y="77" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="7.5">-₹261K Margin</text>
        </svg>
        """
    ),
    "customer_behaviour": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 240 88" width="240" height="88" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Repeat customer journey loop, shopping basket, and 8-week cohort dots">
          <rect x="2" y="2" width="236" height="84" rx="10" fill="{INK}" fill-opacity="0.65" stroke="{PORCELAIN}" stroke-opacity="0.14" stroke-width="1"/>
          <!-- Shopping basket -->
          <g transform="translate(18, 22)">
            <path d="M4 18H40L35 40H9L4 18Z" fill="{NAVY}" stroke="{PORCELAIN}" stroke-width="1.5" stroke-linejoin="round"/>
            <path d="M12 18L18 7M32 18L26 7" stroke="{GOLD}" stroke-width="1.5" stroke-linecap="round"/>
            <path d="M14 25V33M22 25V33M30 25V33" stroke="{PORCELAIN}" stroke-opacity="0.5" stroke-width="1.2" stroke-linecap="round"/>
          </g>
          <!-- Repeat-order loop -->
          <g transform="translate(82, 18)">
            <path d="M12 26A18 18 0 1 1 42 36" stroke="{COBALT}" stroke-width="1.7" stroke-linecap="round"/>
            <path d="M38 30L43 37L49 32" stroke="{COBALT}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M42 16A18 18 0 0 0 10 22" stroke="{GOLD}" stroke-width="1.4" stroke-dasharray="3 2" stroke-linecap="round"/>
            <text x="27" y="30" text-anchor="middle" fill="{PAPER}" font-family="{MONO_FONT}" font-size="9" font-weight="700">85.7%</text>
            <text x="27" y="54" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="6.8">REPEAT 8W</text>
          </g>
          <!-- Cohort grid motif -->
          <g transform="translate(154, 18)">
            <rect x="0" y="0" width="68" height="52" rx="6" fill="{NAVY}" fill-opacity="0.8" stroke="{PORCELAIN}" stroke-opacity="0.22" stroke-width="1"/>
            <circle cx="14" cy="14" r="3.5" fill="{COBALT}"/><circle cx="28" cy="14" r="3.5" fill="{COBALT}"/><circle cx="42" cy="14" r="3.5" fill="{COBALT}" fill-opacity="0.5"/><circle cx="56" cy="14" r="3.5" fill="{COBALT}" fill-opacity="0.3"/>
            <circle cx="14" cy="27" r="3.5" fill="{GOLD}"/><circle cx="28" cy="27" r="3.5" fill="{GOLD}" fill-opacity="0.65"/><circle cx="42" cy="27" r="3.5" fill="{GOLD}" fill-opacity="0.35"/>
            <circle cx="14" cy="40" r="3.5" fill="{FOREST}"/><circle cx="28" cy="40" r="3.5" fill="{FOREST}" fill-opacity="0.55"/>
          </g>
        </svg>
        """
    ),
    "decision_studio": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 240 88" width="240" height="88" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Break-even financial modeling sketch and scenario sliders">
          <rect x="2" y="2" width="236" height="84" rx="10" fill="{INK}" fill-opacity="0.65" stroke="{PORCELAIN}" stroke-opacity="0.14" stroke-width="1"/>
          <!-- Break-even diagram -->
          <path d="M20 14V68H112" stroke="{PORCELAIN}" stroke-opacity="0.7" stroke-width="1.4" stroke-linecap="round"/>
          <!-- Fixed cost line -->
          <path d="M20 42H108" stroke="{CORAL}" stroke-width="1.4" stroke-dasharray="4 3"/>
          <!-- Variable CM slope crossing break-even -->
          <path d="M22 64L104 20" stroke="{FOREST}" stroke-width="1.8" stroke-linecap="round"/>
          <path d="M62 42L104 20V42H62Z" fill="{FOREST}" fill-opacity="0.24"/>
          <circle cx="62" cy="42" r="4" fill="{GOLD}" stroke="{PAPER}" stroke-width="1.2"/>
          <text x="62" y="79" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7">BEP: 38.8–50.1</text>
          <!-- Interactive modeling dials -->
          <g transform="translate(132, 18)">
            <path d="M0 10H84M0 28H84M0 46H84" stroke="{PORCELAIN}" stroke-opacity="0.35" stroke-width="1.6" stroke-linecap="round"/>
            <circle cx="24" cy="10" r="4.5" fill="{NAVY}" stroke="{COBALT}" stroke-width="1.6"/>
            <circle cx="58" cy="28" r="4.5" fill="{NAVY}" stroke="{GOLD}" stroke-width="1.6"/>
            <circle cx="42" cy="46" r="4.5" fill="{NAVY}" stroke="{FOREST}" stroke-width="1.6"/>
            <text x="42" y="61" text-anchor="middle" fill="{PORCELAIN}" fill-opacity="0.75" font-family="{MONO_FONT}" font-size="6.8">WHAT-IF LEVERS</text>
          </g>
        </svg>
        """
    ),
    "cfo_briefing": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 240 88" width="240" height="88" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Annotated financial briefing document with magnifying lens and verified evidence flow">
          <rect x="2" y="2" width="236" height="84" rx="10" fill="{INK}" fill-opacity="0.65" stroke="{PORCELAIN}" stroke-opacity="0.14" stroke-width="1"/>
          <!-- Document stack -->
          <rect x="24" y="16" width="58" height="60" rx="4" fill="{NAVY}" stroke="{PORCELAIN}" stroke-opacity="0.35" stroke-width="1"/>
          <rect x="18" y="11" width="58" height="60" rx="4" fill="{INK}" stroke="{PORCELAIN}" stroke-width="1.4"/>
          <path d="M26 22H60M26 30H68M26 38H52" stroke="{PORCELAIN}" stroke-opacity="0.65" stroke-width="1.3" stroke-linecap="round"/>
          <rect x="26" y="45" width="38" height="7" rx="2" fill="{GOLD}" fill-opacity="0.26" stroke="{GOLD}" stroke-width="0.9"/>
          <path d="M26 60H56" stroke="{PORCELAIN}" stroke-opacity="0.45" stroke-width="1.2" stroke-linecap="round"/>
          <!-- Editorial magnifying lens (no robot/chatbot imagery) -->
          <g transform="translate(66, 30)">
            <circle cx="18" cy="18" r="13" fill="{NAVY}" fill-opacity="0.88" stroke="{GOLD}" stroke-width="1.8"/>
            <path d="M12 18L16 22L24 14" stroke="{FOREST}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M27.5 27.5L36 36" stroke="{GOLD}" stroke-width="2.4" stroke-linecap="round"/>
          </g>
          <!-- Analytical evidence-flow nodes -->
          <g transform="translate(124, 18)">
            <rect x="0" y="6" width="34" height="16" rx="4" fill="{NAVY}" stroke="{COBALT}" stroke-width="1.3"/>
            <text x="17" y="16.5" text-anchor="middle" fill="{PAPER}" font-family="{MONO_FONT}" font-size="6.8">TOOLS</text>
            <path d="M34 14H50" stroke="{PORCELAIN}" stroke-width="1.3" stroke-dasharray="2 2"/>
            <rect x="50" y="6" width="44" height="16" rx="4" fill="{NAVY}" stroke="{FOREST}" stroke-width="1.3"/>
            <text x="72" y="16.5" text-anchor="middle" fill="{PAPER}" font-family="{MONO_FONT}" font-size="6.8">AUDIT ✓</text>
            <path d="M20 38H88" stroke="{GOLD}" stroke-opacity="0.55" stroke-width="1.2" stroke-dasharray="3 2"/>
            <text x="50" y="52" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7">0 UNVERIFIED</text>
          </g>
        </svg>
        """
    ),
    "data_methodology": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 240 88" width="240" height="88" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Database cylinder, UTC to IST clock normalization, and validation pipeline">
          <rect x="2" y="2" width="236" height="84" rx="10" fill="{INK}" fill-opacity="0.65" stroke="{PORCELAIN}" stroke-opacity="0.14" stroke-width="1"/>
          <!-- Database cylinder -->
          <g transform="translate(18, 16)">
            <ellipse cx="18" cy="10" rx="16" ry="5.5" fill="{NAVY}" stroke="{PORCELAIN}" stroke-width="1.4"/>
            <path d="M2 10V44C2 47 9.2 49.5 18 49.5C26.8 49.5 34 47 34 44V10" stroke="{PORCELAIN}" stroke-width="1.4"/>
            <path d="M2 21C2 24 9.2 26.5 18 26.5C26.8 26.5 34 24 34 21" stroke="{PORCELAIN}" stroke-opacity="0.55" stroke-width="1.1"/>
            <path d="M2 33C2 36 9.2 38.5 18 38.5C26.8 38.5 34 36 34 33" stroke="{PORCELAIN}" stroke-opacity="0.55" stroke-width="1.1"/>
            <text x="18" y="61" text-anchor="middle" fill="{PORCELAIN}" font-family="{MONO_FONT}" font-size="6.8">340.2K</text>
          </g>
          <!-- Flow arrow & +05:30 clock -->
          <path d="M60 40H78M74 36L78 40L74 44" stroke="{COBALT}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
          <g transform="translate(86, 20)">
            <circle cx="18" cy="18" r="15" fill="{NAVY}" stroke="{GOLD}" stroke-width="1.4"/>
            <path d="M18 18V10M18 18L25 22" stroke="{PAPER}" stroke-width="1.4" stroke-linecap="round"/>
            <text x="18" y="45" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="6.8">+05:30 IST</text>
          </g>
          <path d="M126 40H144M140 36L144 40L140 44" stroke="{COBALT}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
          <!-- Clean sheet + validation checkmark -->
          <g transform="translate(152, 16)">
            <rect x="0" y="2" width="66" height="44" rx="5" fill="{NAVY}" stroke="{FOREST}" stroke-width="1.4"/>
            <path d="M0 14H66M22 2V46M44 2V46" stroke="{PORCELAIN}" stroke-opacity="0.24" stroke-width="1"/>
            <circle cx="56" cy="36" r="10" fill="{FOREST}" stroke="{PAPER}" stroke-width="1.2"/>
            <path d="M51.5 36L54.8 39.2L61 33" stroke="{PAPER}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>
            <text x="26" y="59" text-anchor="middle" fill="{FOREST}" font-family="{MONO_FONT}" font-size="7.2" font-weight="700">8/8 PASS</text>
          </g>
        </svg>
        """
    ),
}


CALLOUT_DOODLES: dict[str, str] = {
    "executive_callout": _compact(
        f"""
        <svg viewBox="0 0 72 64" width="72" height="64" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          <ellipse cx="36" cy="24" rx="28" ry="15" stroke="{GOLD}" stroke-width="1.4" stroke-dasharray="3 2" transform="rotate(-6 36 24)"/>
          <path d="M18 26L28 19L37 25L50 15" stroke="{COBALT}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M45 15H50V20" stroke="{COBALT}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M16 46H56" stroke="{PORCELAIN}" stroke-opacity="0.35" stroke-width="1.1"/>
          <text x="36" y="57" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7.5">DECISION</text>
        </svg>
        """
    ),
    "margin_bridge": _compact(
        f"""
        <svg viewBox="0 0 72 64" width="72" height="64" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          <path d="M10 34H62" stroke="{PORCELAIN}" stroke-opacity="0.45" stroke-width="1.2"/>
          <rect x="14" y="14" width="12" height="20" rx="2" fill="{FOREST}" fill-opacity="0.8" stroke="{PAPER}" stroke-opacity="0.6"/>
          <rect x="30" y="34" width="12" height="19" rx="2" fill="{CORAL}" fill-opacity="0.8" stroke="{PAPER}" stroke-opacity="0.6"/>
          <rect x="46" y="24" width="12" height="10" rx="2" fill="{GOLD}" fill-opacity="0.7" stroke="{PAPER}" stroke-opacity="0.6"/>
          <path d="M12 10C26 4 46 6 58 14" stroke="{GOLD}" stroke-width="1.2" stroke-dasharray="2 2"/>
        </svg>
        """
    ),
    "city_network": _compact(
        f"""
        <svg viewBox="0 0 72 64" width="72" height="64" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          <path d="M14 48C22 24 48 18 58 34" stroke="{COBALT}" stroke-width="1.5" stroke-dasharray="3 2" stroke-linecap="round"/>
          <circle cx="14" cy="48" r="5" fill="{FOREST}" stroke="{PAPER}" stroke-width="1.2"/>
          <circle cx="38" cy="24" r="4" fill="{GOLD}" stroke="{PAPER}" stroke-width="1.2"/>
          <circle cx="58" cy="34" r="5" fill="{CORAL}" stroke="{PAPER}" stroke-width="1.2"/>
          <text x="36" y="59" text-anchor="middle" fill="{PORCELAIN}" fill-opacity="0.7" font-family="{MONO_FONT}" font-size="7">DENSITY</text>
        </svg>
        """
    ),
    "rct_split": _compact(
        f"""
        <svg viewBox="0 0 72 64" width="72" height="64" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          <path d="M14 44H58M36 16V44" stroke="{PORCELAIN}" stroke-opacity="0.6" stroke-width="1.3" stroke-linecap="round"/>
          <path d="M18 22L54 18" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round"/>
          <path d="M18 22L14 34H22L18 22Z" fill="{FOREST}" fill-opacity="0.75" stroke="{PAPER}" stroke-opacity="0.7"/>
          <path d="M54 18L50 30H58L54 18Z" fill="{CORAL}" fill-opacity="0.75" stroke="{PAPER}" stroke-opacity="0.7"/>
          <text x="36" y="57" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7">ITT ROI</text>
        </svg>
        """
    ),
    "repeat_loop": _compact(
        f"""
        <svg viewBox="0 0 72 64" width="72" height="64" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          <path d="M22 28A14 14 0 1 1 48 34" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round"/>
          <path d="M44 29L49 35L55 30" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
          <text x="35" y="31" text-anchor="middle" fill="{PAPER}" font-family="{MONO_FONT}" font-size="8" font-weight="700">8W</text>
          <text x="36" y="57" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="6.8">SHORT WINDOW</text>
        </svg>
        """
    ),
    "breakeven_sketch": _compact(
        f"""
        <svg viewBox="0 0 72 64" width="72" height="64" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          <path d="M12 12V48H62" stroke="{PORCELAIN}" stroke-opacity="0.6" stroke-width="1.3"/>
          <path d="M12 32H60" stroke="{CORAL}" stroke-width="1.3" stroke-dasharray="3 2"/>
          <path d="M14 46L58 16" stroke="{FOREST}" stroke-width="1.7" stroke-linecap="round"/>
          <circle cx="35" cy="32" r="3.5" fill="{GOLD}"/>
          <text x="36" y="59" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7">SIMULATION</text>
        </svg>
        """
    ),
    "grounding_seal": _compact(
        f"""
        <svg viewBox="0 0 72 64" width="72" height="64" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          <circle cx="32" cy="28" r="15" fill="{NAVY}" stroke="{GOLD}" stroke-width="1.6"/>
          <path d="M25 28L30 33L39 23" stroke="{FOREST}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M43 39L53 49" stroke="{GOLD}" stroke-width="2.4" stroke-linecap="round"/>
          <text x="36" y="59" text-anchor="middle" fill="{PORCELAIN}" fill-opacity="0.75" font-family="{MONO_FONT}" font-size="6.8">GROUNDED</text>
        </svg>
        """
    ),
    "refund_shift": _compact(
        f"""
        <svg viewBox="0 0 72 64" width="72" height="64" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          <circle cx="18" cy="28" r="9" fill="{NAVY}" stroke="{COBALT}" stroke-width="1.4"/>
          <circle cx="54" cy="28" r="9" fill="{NAVY}" stroke="{CORAL}" stroke-width="1.4"/>
          <path d="M26 20C34 12 38 12 46 20" stroke="{GOLD}" stroke-width="1.4" stroke-dasharray="2 2" stroke-linecap="round"/>
          <path d="M29 19L25 21L26 16" stroke="{GOLD}" stroke-width="1.4" stroke-linecap="round"/>
          <text x="36" y="13" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7.5">+6.0h</text>
          <text x="18" y="47" text-anchor="middle" fill="{PORCELAIN}" font-family="{MONO_FONT}" font-size="6.5">PARENT</text>
          <text x="54" y="47" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="6.5">-R</text>
        </svg>
        """
    ),
}


SECTION_MARKS: dict[str, str] = {
    "timeline": _compact(
        f'<svg viewBox="0 0 20 20" width="18" height="18" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M2 15L7 10L11 12L18 5" stroke="{GOLD}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/><path d="M14 5H18V9" stroke="{GOLD}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    ),
    "ledger": _compact(
        f'<svg viewBox="0 0 20 20" width="18" height="18" fill="none" xmlns="http://www.w3.org/2000/svg"><rect x="3" y="2" width="14" height="16" rx="2" stroke="{PORCELAIN}" stroke-width="1.4"/><path d="M6 7H14M6 10.5H12M6 14H10" stroke="{GOLD}" stroke-width="1.4" stroke-linecap="round"/></svg>'
    ),
    "network": _compact(
        f'<svg viewBox="0 0 20 20" width="18" height="18" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="4" cy="14" r="2.2" stroke="{FOREST}" stroke-width="1.5"/><circle cx="10" cy="5" r="2.2" stroke="{GOLD}" stroke-width="1.5"/><circle cx="16" cy="14" r="2.2" stroke="{CORAL}" stroke-width="1.5"/><path d="M5.5 12L8.8 7M11.2 7L14.5 12" stroke="{COBALT}" stroke-width="1.3" stroke-dasharray="2 1.5"/></svg>'
    ),
    "split": _compact(
        f'<svg viewBox="0 0 20 20" width="18" height="18" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M3 10H8L15 5M8 10L15 15" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round"/><circle cx="16" cy="5" r="1.8" fill="{COBALT}"/><circle cx="16" cy="15" r="1.8" fill="{CORAL}"/></svg>'
    ),
    "loop": _compact(
        f'<svg viewBox="0 0 20 20" width="18" height="18" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M4 10A6 6 0 1 1 15 13" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round"/><path d="M13 11L15.5 14L17.5 11.5" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round"/></svg>'
    ),
    "sliders": _compact(
        f'<svg viewBox="0 0 20 20" width="18" height="18" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M3 6H17M3 14H17" stroke="{PORCELAIN}" stroke-opacity="0.7" stroke-width="1.4" stroke-linecap="round"/><circle cx="7" cy="6" r="2.2" fill="{INK}" stroke="{GOLD}" stroke-width="1.5"/><circle cx="13" cy="14" r="2.2" fill="{INK}" stroke="{COBALT}" stroke-width="1.5"/></svg>'
    ),
    "audit": _compact(
        f'<svg viewBox="0 0 20 20" width="18" height="18" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="10" cy="10" r="7.5" stroke="{FOREST}" stroke-width="1.5"/><path d="M6.5 10L9 12.5L14 7.5" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    ),
}
