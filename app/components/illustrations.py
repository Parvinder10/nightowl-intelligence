"""Original editorial SVG illustrations and hand-drawn doodles for NightOwl Intelligence."""

from __future__ import annotations

import base64
from html import escape

# Editorial Illustration Palette (strictly aligned with NOCTURNE visual identity)
INK = "#142238"        # Midnight Ink
NAVY = "#1D3454"       # Deep Navy
COBALT = "#345FE3"     # Royal Cobalt
PORCELAIN = "#F3EEE3"  # Warm Porcelain
PAPER = "#FCFBF8"      # Pure Paper
GOLD = "#D4B779"       # Champagne Gold
CORAL = "#D76D64"      # Muted Coral
FOREST = "#31765C"     # Deep Forest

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
      <rect x="1" y="1" width="44" height="30" rx="7" fill="{INK}" stroke="{GOLD}" stroke-opacity="0.5" stroke-width="1"/>
      <path d="M4 25H42" stroke="{PORCELAIN}" stroke-opacity="0.34" stroke-width="1" stroke-linecap="round"/>
      <rect x="7" y="14" width="6" height="11" fill="{NAVY}" stroke="{PORCELAIN}" stroke-opacity="0.65" stroke-width="1"/>
      <rect x="15" y="10" width="7" height="15" fill="{NAVY}" stroke="{PORCELAIN}" stroke-opacity="0.8" stroke-width="1"/>
      <rect x="24" y="16" width="6" height="9" fill="{NAVY}" stroke="{PORCELAIN}" stroke-opacity="0.6" stroke-width="1"/>
      <rect x="17" y="13" width="1.5" height="1.5" fill="{GOLD}"/>
      <rect x="19.5" y="17" width="1.5" height="1.5" fill="{GOLD}"/>
      <path d="M35.5 7.5A4.8 4.8 0 1 0 40 13.8A3.8 3.8 0 1 1 35.5 7.5Z" fill="{GOLD}" stroke="{PAPER}" stroke-width="0.75"/>
      <circle cx="34" cy="21" r="2.2" fill="{COBALT}"/>
    </svg>
    """
)


HERO_ILLUSTRATIONS: dict[str, str] = {
    "executive_overview": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 304 108" width="304" height="108" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Midnight city skyline, 00 to 04 IST clock, grocery delivery rider on scooter, and financial margin annotations">
          <rect x="1.5" y="1.5" width="301" height="105" rx="11" fill="{INK}" fill-opacity="0.78" stroke="{PORCELAIN}" stroke-opacity="0.18" stroke-width="1.2"/>
          <!-- Subtle editorial ledger ruled lines -->
          <path d="M12 24H292M12 52H186M12 86H292" stroke="{PORCELAIN}" stroke-opacity="0.06" stroke-width="1"/>
          <!-- Starfield & crescent moon -->
          <circle cx="48" cy="14" r="1.1" fill="{GOLD}" opacity="0.8"/>
          <circle cx="88" cy="17" r="1" fill="{PORCELAIN}" opacity="0.55"/>
          <circle cx="132" cy="13" r="1.2" fill="{GOLD}" opacity="0.7"/>
          <path d="M21 13A6.2 6.2 0 1 0 28.2 21A5 5 0 1 1 21 13Z" fill="{GOLD}" stroke="{PAPER}" stroke-opacity="0.6" stroke-width="0.6"/>
          <!-- Midnight skyline with warm dark-store window lights -->
          <path d="M14 86V54H26V86M26 86V40H40V86M40 86V58H51V86M51 86V31H66V86M66 86V47H80V86M80 86V61H93V86" fill="{NAVY}" stroke="{PORCELAIN}" stroke-opacity="0.72" stroke-width="1.25" stroke-linejoin="round"/>
          <rect x="30" y="46" width="2.3" height="2.3" fill="{GOLD}"/><rect x="34.5" y="53" width="2.3" height="2.3" fill="{GOLD}"/>
          <rect x="55" y="38" width="2.3" height="2.3" fill="{GOLD}"/><rect x="60" y="46" width="2.3" height="2.3" fill="{GOLD}"/>
          <rect x="55" y="58" width="2.3" height="2.3" fill="{GOLD}"/><rect x="70" y="54" width="2.3" height="2.3" fill="{GOLD}"/>
          <!-- Horizon street dashed line -->
          <path d="M12 86H192" stroke="{PORCELAIN}" stroke-opacity="0.34" stroke-width="1.2" stroke-linecap="round"/>
          <path d="M98 86H186" stroke="{GOLD}" stroke-opacity="0.5" stroke-width="1" stroke-dasharray="4 3"/>
          <!-- Midnight scooter rider & insulated grocery delivery pack -->
          <g transform="translate(96, 48)">
            <!-- Speed lines -->
            <path d="M-8 20H1M-12 25H-2" stroke="{COBALT}" stroke-width="1.2" stroke-linecap="round"/>
            <!-- Delivery backpack box -->
            <rect x="3" y="9" width="12" height="12" rx="2.5" fill="{COBALT}" stroke="{PAPER}" stroke-width="1.15"/>
            <path d="M6 15H12" stroke="{GOLD}" stroke-width="1.2" stroke-linecap="round"/>
            <!-- Rider torso, helmet & arms -->
            <circle cx="21" cy="7" r="4" fill="{NAVY}" stroke="{PORCELAIN}" stroke-width="1.2"/>
            <path d="M19 6.5H25.2" stroke="{GOLD}" stroke-width="1.3" stroke-linecap="round"/>
            <path d="M18 12L25 20L32 18" stroke="{PORCELAIN}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
            <!-- Scooter chassis & wheels -->
            <path d="M10 29H28L33 17H36" stroke="{PORCELAIN}" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M12 24C16 24 20 26 22 29" stroke="{NAVY}" stroke-width="2"/>
            <circle cx="11" cy="32" r="5" fill="{INK}" stroke="{GOLD}" stroke-width="1.4"/>
            <circle cx="34" cy="32" r="5" fill="{INK}" stroke="{GOLD}" stroke-width="1.4"/>
            <circle cx="39" cy="21" r="1.6" fill="{GOLD}"/>
          </g>
          <!-- Isometric kraft grocery delivery bag -->
          <g transform="translate(148, 52)">
            <path d="M4 11L14 6L24 11V30L14 34L4 30V11Z" fill="{NAVY}" stroke="{PORCELAIN}" stroke-width="1.25" stroke-linejoin="round"/>
            <path d="M4 11L14 16L24 11M14 16V34" stroke="{PORCELAIN}" stroke-opacity="0.7" stroke-width="1.1"/>
            <path d="M9.5 8.5C9.5 4.8 18.5 4.8 18.5 8.5" stroke="{GOLD}" stroke-width="1.35" stroke-linecap="round"/>
          </g>
          <!-- Midnight 00:00 - 04:00 IST Clock -->
          <g transform="translate(186, 17)">
            <circle cx="25" cy="25" r="22" fill="{NAVY}" fill-opacity="0.55" stroke="{PORCELAIN}" stroke-opacity="0.78" stroke-width="1.4"/>
            <path d="M25 3A22 22 0 0 1 44.1 36L25 25Z" fill="{GOLD}" fill-opacity="0.22"/>
            <path d="M25 3A22 22 0 0 1 44.1 36" stroke="{GOLD}" stroke-width="2.4" stroke-linecap="round"/>
            <path d="M25 25V10M25 25L38 32.5" stroke="{PAPER}" stroke-width="1.6" stroke-linecap="round"/>
            <circle cx="25" cy="25" r="2.1" fill="{GOLD}"/>
            <text x="25" y="59" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7.4" font-weight="700">00–04 IST</text>
          </g>
          <!-- Editorial hand-drawn financial annotations -->
          <g transform="translate(242, 18)">
            <path d="M8 17L15 10L22 17M15 10V28" stroke="{FOREST}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>
            <text x="33" y="21" fill="{FOREST}" font-family="{MONO_FONT}" font-size="7.6" font-weight="700">+14.8%</text>
            <text x="33" y="30" fill="{PORCELAIN}" fill-opacity="0.65" font-family="{MONO_FONT}" font-size="6.2">VOL RCT</text>
            <path d="M6 46H52" stroke="{PORCELAIN}" stroke-opacity="0.2" stroke-width="1" stroke-dasharray="2 2"/>
            <ellipse cx="29" cy="61" rx="22" ry="11" stroke="{CORAL}" stroke-width="1.35" stroke-dasharray="3 2" transform="rotate(-5 29 61)"/>
            <text x="29" y="63.5" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="8.2" font-weight="700">-₹24.36</text>
            <text x="29" y="81" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="6.3">NIGHT CM/ORD</text>
          </g>
        </svg>
        """
    ),
    "unit_economics": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 304 108" width="304" height="108" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Midnight receipt ledger, coins, rider scooter cost, dark store fixed overhead, and circled contribution margin sketch">
          <rect x="1.5" y="1.5" width="301" height="105" rx="11" fill="{INK}" fill-opacity="0.78" stroke="{PORCELAIN}" stroke-opacity="0.18" stroke-width="1.2"/>
          <!-- Financial ledger receipt with zig-zag tear -->
          <path d="M14 14H74V89L68 84.5L62 89L56 84.5L50 89L44 84.5L38 89L32 84.5L26 89L20 84.5L14 89V14Z" fill="{NAVY}" stroke="{PORCELAIN}" stroke-width="1.3" stroke-linejoin="round"/>
          <path d="M22 25H54M22 34H65M22 43H49M22 52H62" stroke="{PORCELAIN}" stroke-opacity="0.65" stroke-width="1.25" stroke-linecap="round"/>
          <path d="M22 65H66" stroke="{GOLD}" stroke-width="1.2" stroke-dasharray="2.5 2"/>
          <text x="44" y="78" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="8.4" font-weight="700">-₹24.36</text>
          <!-- Stacked rupee coins & grocery parcel -->
          <g transform="translate(88, 22)">
            <ellipse cx="14" cy="40" rx="12" ry="4.5" fill="{INK}" stroke="{GOLD}" stroke-width="1.3"/>
            <path d="M2 33V40C2 42.5 7.4 44.5 14 44.5C20.6 44.5 26 42.5 26 40V33" stroke="{GOLD}" stroke-width="1.3"/>
            <ellipse cx="14" cy="33" rx="12" ry="4.5" fill="{NAVY}" stroke="{GOLD}" stroke-width="1.3"/>
            <ellipse cx="14" cy="26" rx="12" ry="4.5" fill="{NAVY}" stroke="{GOLD}" stroke-width="1.35"/>
            <text x="14" y="28.5" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7.4" font-weight="700">₹</text>
            <text x="14" y="56" text-anchor="middle" fill="{PORCELAIN}" fill-opacity="0.72" font-family="{MONO_FONT}" font-size="6.4">22% NET</text>
          </g>
          <!-- Rider & packaging cost sketch -->
          <g transform="translate(128, 20)">
            <path d="M4 22L16 16L28 22V37L16 43L4 37V22Z" fill="{NAVY}" stroke="{COBALT}" stroke-width="1.35" stroke-linejoin="round"/>
            <path d="M4 22L16 28L28 22M16 28V43" stroke="{COBALT}" stroke-width="1.15"/>
            <path d="M-3 28H2M-5 33H1" stroke="{GOLD}" stroke-width="1.2" stroke-linecap="round"/>
            <text x="16" y="56" text-anchor="middle" fill="{PORCELAIN}" fill-opacity="0.82" font-family="{MONO_FONT}" font-size="6.7">₹58 + ₹7</text>
            <text x="16" y="65" text-anchor="middle" fill="{COBALT}" font-family="{MONO_FONT}" font-size="6.2">RIDER+PKG</text>
          </g>
          <!-- Dark-store fixed night cost sketch -->
          <g transform="translate(174, 21)">
            <rect x="4" y="14" width="38" height="28" rx="3" fill="{NAVY}" stroke="{GOLD}" stroke-width="1.3"/>
            <path d="M2 14L8 7H38L44 14Z" fill="{INK}" stroke="{GOLD}" stroke-width="1.2" stroke-linejoin="round"/>
            <rect x="17" y="26" width="12" height="16" fill="{INK}" stroke="{PORCELAIN}" stroke-opacity="0.7" stroke-width="1.1"/>
            <circle cx="35" cy="23" r="3" fill="{GOLD}"/>
            <text x="23" y="54" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="6.8" font-weight="700">₹2,300/N</text>
            <text x="23" y="63" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="6.2">-₹70.2/ORD</text>
          </g>
          <!-- Circled Variable vs Final Margin sketch -->
          <g transform="translate(232, 16)">
            <path d="M4 44H60" stroke="{PORCELAIN}" stroke-opacity="0.4" stroke-width="1.1"/>
            <rect x="10" y="18" width="13" height="26" rx="2" fill="{FOREST}" fill-opacity="0.8" stroke="{PAPER}" stroke-opacity="0.75" stroke-width="1"/>
            <rect x="28" y="44" width="13" height="18" rx="2" fill="{CORAL}" fill-opacity="0.85" stroke="{PAPER}" stroke-opacity="0.75" stroke-width="1"/>
            <ellipse cx="32" cy="25" rx="24" ry="12" stroke="{GOLD}" stroke-width="1.4" stroke-dasharray="3 2" transform="rotate(-7 32 25)"/>
            <text x="34" y="13" text-anchor="middle" fill="{FOREST}" font-family="{MONO_FONT}" font-size="7.3" font-weight="700">+₹45.87 VAR</text>
            <text x="34" y="75" text-anchor="middle" fill="{PORCELAIN}" fill-opacity="0.7" font-family="{MONO_FONT}" font-size="6.5">BEP 50.1/N</text>
          </g>
        </svg>
        """
    ),
    "city_intelligence": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 304 108" width="304" height="108" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="4-city skyline silhouettes, store-to-customer network routes, and density spread sketch">
          <rect x="1.5" y="1.5" width="301" height="105" rx="11" fill="{INK}" fill-opacity="0.78" stroke="{PORCELAIN}" stroke-opacity="0.18" stroke-width="1.2"/>
          <path d="M12 78H254" stroke="{PORCELAIN}" stroke-opacity="0.24" stroke-width="1.1"/>
          <!-- BEN Skyline -->
          <path d="M16 78V48H27V78M27 78V36H41V78M41 78V54H52V78" fill="{NAVY}" stroke="{FOREST}" stroke-width="1.3"/>
          <circle cx="34" cy="26" r="4" fill="{FOREST}" stroke="{PAPER}" stroke-width="1.1"/>
          <path d="M22 39L34 26L47 42" stroke="{FOREST}" stroke-opacity="0.65" stroke-width="1" stroke-dasharray="2 2"/>
          <!-- MUM Skyline -->
          <path d="M72 78V42H83V78M83 78V29H97V78M97 78V49H108V78" fill="{NAVY}" stroke="{COBALT}" stroke-width="1.3"/>
          <circle cx="90" cy="21" r="4" fill="{COBALT}" stroke="{PAPER}" stroke-width="1.1"/>
          <path d="M78 36L90 21L103 39" stroke="{COBALT}" stroke-opacity="0.65" stroke-width="1" stroke-dasharray="2 2"/>
          <!-- GUR Skyline -->
          <path d="M132 78V51H143V78M143 78V42H157V78M157 78V56H167V78" fill="{NAVY}" stroke="{GOLD}" stroke-width="1.3"/>
          <circle cx="150" cy="34" r="3.6" fill="{GOLD}" stroke="{PAPER}" stroke-width="1.1"/>
          <!-- HYD Skyline -->
          <path d="M190 78V54H202V78M202 78V46H216V78M216 78V57H228V78" fill="{NAVY}" stroke="{CORAL}" stroke-width="1.3"/>
          <circle cx="209" cy="38" r="3.6" fill="{CORAL}" stroke="{PAPER}" stroke-width="1.1"/>
          <!-- Store-to-customer network arcs -->
          <path d="M38 24C54 11 72 11 86 20" stroke="{COBALT}" stroke-width="1.45" stroke-dasharray="3.5 2.5" stroke-linecap="round"/>
          <path d="M94 20C114 10 132 18 146 32" stroke="{GOLD}" stroke-width="1.35" stroke-dasharray="3.5 2.5" stroke-linecap="round"/>
          <path d="M154 34C172 24 188 26 205 37" stroke="{CORAL}" stroke-width="1.35" stroke-dasharray="3.5 2.5" stroke-linecap="round"/>
          <!-- City Labels & Density Spread Bracket -->
          <text x="34" y="92" text-anchor="middle" fill="{FOREST}" font-family="{MONO_FONT}" font-size="7.2" font-weight="700">BEN 45/N</text>
          <text x="90" y="92" text-anchor="middle" fill="{COBALT}" font-family="{MONO_FONT}" font-size="7.2" font-weight="700">MUM 40/N</text>
          <text x="150" y="92" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7.2" font-weight="700">GUR 23/N</text>
          <text x="209" y="92" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="7.2" font-weight="700">HYD 23/N</text>
          <!-- Right editorial comparison sketch -->
          <g transform="translate(244, 18)">
            <rect x="4" y="6" width="44" height="58" rx="6" fill="{NAVY}" fill-opacity="0.7" stroke="{PORCELAIN}" stroke-opacity="0.22" stroke-width="1"/>
            <path d="M14 26L26 15L38 26M26 15V41" stroke="{GOLD}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
            <text x="26" y="53" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="8.4" font-weight="700">2.0×</text>
            <text x="26" y="61" text-anchor="middle" fill="{PORCELAIN}" fill-opacity="0.75" font-family="{MONO_FONT}" font-size="6.1">DENSITY</text>
          </g>
        </svg>
        """
    ),
    "experiment_analysis": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 304 108" width="304" height="108" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Randomized 42K assignment fork splitting into two distinct delivery paths and statistical curves">
          <rect x="1.5" y="1.5" width="301" height="105" rx="11" fill="{INK}" fill-opacity="0.78" stroke="{PORCELAIN}" stroke-opacity="0.18" stroke-width="1.2"/>
          <!-- Assigned Population & Coin Randomization -->
          <circle cx="34" cy="54" r="15" fill="{NAVY}" stroke="{PORCELAIN}" stroke-width="1.4"/>
          <text x="34" y="52" text-anchor="middle" fill="{PAPER}" font-family="{MONO_FONT}" font-size="8.2" font-weight="700">42K</text>
          <text x="34" y="61" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="6">50 / 50</text>
          <!-- Two distinct split delivery paths -->
          <path d="M49 48C64 38 72 28 84 28H176" stroke="{COBALT}" stroke-width="1.7" stroke-dasharray="4 2.5" stroke-linecap="round"/>
          <path d="M49 60C64 70 72 80 84 80H176" stroke="{GOLD}" stroke-width="1.7" stroke-linecap="round"/>
          <!-- Path 1 Pill & Parcel -->
          <rect x="86" y="16" width="76" height="24" rx="6" fill="{NAVY}" stroke="{COBALT}" stroke-width="1.35"/>
          <text x="124" y="27" text-anchor="middle" fill="{PAPER}" font-family="{MONO_FONT}" font-size="7.4" font-weight="700">FREE DEL (₹0)</text>
          <text x="124" y="36" text-anchor="middle" fill="{COBALT}" font-family="{MONO_FONT}" font-size="6.2">WAIVED FEE PATH</text>
          <!-- Path 2 Pill & Parcel -->
          <rect x="86" y="68" width="76" height="24" rx="6" fill="{NAVY}" stroke="{GOLD}" stroke-width="1.35"/>
          <text x="124" y="79" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7.4" font-weight="700">CTRL (₹25)</text>
          <text x="124" y="88" text-anchor="middle" fill="{PORCELAIN}" fill-opacity="0.7" font-family="{MONO_FONT}" font-size="6.2">PAID FEE PATH</text>
          <!-- Mini route nodes on paths -->
          <circle cx="176" cy="28" r="3" fill="{COBALT}" stroke="{PAPER}" stroke-width="1"/>
          <circle cx="176" cy="80" r="3" fill="{GOLD}" stroke="{PAPER}" stroke-width="1"/>
          <!-- Distribution shift & ROI contrast sketch -->
          <g transform="translate(192, 18)">
            <path d="M4 54C16 54 22 18 37 18C52 18 58 54 70 54" stroke="{PORCELAIN}" stroke-opacity="0.8" stroke-width="1.45" stroke-linecap="round"/>
            <path d="M22 54C34 54 42 22 56 22C70 22 76 54 88 54" stroke="{COBALT}" stroke-width="1.5" stroke-dasharray="3 2" stroke-linecap="round"/>
            <path d="M2 54H94" stroke="{PORCELAIN}" stroke-opacity="0.3" stroke-width="1"/>
            <text x="48" y="12" text-anchor="middle" fill="{FOREST}" font-family="{MONO_FONT}" font-size="8" font-weight="700">+14.85% VOL</text>
            <text x="48" y="67" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="7.6" font-weight="700">-₹261K ROI</text>
            <text x="48" y="77" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="6.2">p = 1.66e-10</text>
          </g>
        </svg>
        """
    ),
    "customer_behaviour": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 304 108" width="304" height="108" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Grocery shopping basket, parcel, 8-week repeat order loop, and frequency cohort motif">
          <rect x="1.5" y="1.5" width="301" height="105" rx="11" fill="{INK}" fill-opacity="0.78" stroke="{PORCELAIN}" stroke-opacity="0.18" stroke-width="1.2"/>
          <!-- Wire grocery basket & delivery parcel -->
          <g transform="translate(18, 25)">
            <path d="M4 22H44L38 48H10L4 22Z" fill="{NAVY}" stroke="{PORCELAIN}" stroke-width="1.45" stroke-linejoin="round"/>
            <path d="M13 22L19 9M35 22L29 9" stroke="{GOLD}" stroke-width="1.5" stroke-linecap="round"/>
            <rect x="14" y="14" width="8" height="8" rx="1.5" fill="{COBALT}" fill-opacity="0.7" stroke="{PAPER}" stroke-opacity="0.8" stroke-width="0.9"/>
            <circle cx="30" cy="17" r="4" fill="{FOREST}" fill-opacity="0.8" stroke="{PAPER}" stroke-opacity="0.8" stroke-width="0.9"/>
            <path d="M14 30V41M24 30V41M34 30V41" stroke="{PORCELAIN}" stroke-opacity="0.45" stroke-width="1.2" stroke-linecap="round"/>
            <text x="24" y="61" text-anchor="middle" fill="{PORCELAIN}" fill-opacity="0.75" font-family="{MONO_FONT}" font-size="6.4">NIGHT BASKET</text>
          </g>
          <!-- Repeat-order circular loop -->
          <g transform="translate(88, 18)">
            <path d="M16 36A23 23 0 1 1 56 44" stroke="{COBALT}" stroke-width="1.8" stroke-linecap="round"/>
            <path d="M51 38L57 45L63 39" stroke="{COBALT}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M54 20A23 23 0 0 0 14 28" stroke="{GOLD}" stroke-width="1.5" stroke-dasharray="3.5 2.5" stroke-linecap="round"/>
            <text x="36" y="34" text-anchor="middle" fill="{PAPER}" font-family="{MONO_FONT}" font-size="10" font-weight="700">85.7%</text>
            <text x="36" y="45" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="6.7">REPEAT (8W)</text>
            <text x="36" y="70" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="6.2">21.4% PENETRATION</text>
          </g>
          <!-- Customer frequency ladder & cohort grid -->
          <g transform="translate(178, 18)">
            <rect x="0" y="0" width="108" height="68" rx="7" fill="{NAVY}" fill-opacity="0.78" stroke="{PORCELAIN}" stroke-opacity="0.22" stroke-width="1"/>
            <!-- Frequency stepped bars -->
            <rect x="12" y="44" width="10" height="12" rx="1.5" fill="{PORCELAIN}" fill-opacity="0.55"/>
            <rect x="26" y="28" width="10" height="28" rx="1.5" fill="{COBALT}"/>
            <rect x="40" y="18" width="10" height="38" rx="1.5" fill="{GOLD}"/>
            <text x="31" y="64" text-anchor="middle" fill="{PORCELAIN}" fill-opacity="0.7" font-family="{MONO_FONT}" font-size="5.8">1×   2+×   PARETO</text>
            <!-- Cohort heatmap dots -->
            <circle cx="64" cy="18" r="3.4" fill="{COBALT}"/><circle cx="77" cy="18" r="3.4" fill="{COBALT}"/><circle cx="90" cy="18" r="3.4" fill="{COBALT}" fill-opacity="0.45"/>
            <circle cx="64" cy="31" r="3.4" fill="{GOLD}"/><circle cx="77" cy="31" r="3.4" fill="{GOLD}" fill-opacity="0.6"/><circle cx="90" cy="31" r="3.4" fill="{GOLD}" fill-opacity="0.3"/>
            <circle cx="64" cy="44" r="3.4" fill="{FOREST}"/><circle cx="77" cy="44" r="3.4" fill="{FOREST}" fill-opacity="0.5"/>
          </g>
        </svg>
        """
    ),
    "decision_studio": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 304 108" width="304" height="108" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Break-even threshold diagram, revenue and cost adjustment arrows, and scenario modeling sliders">
          <rect x="1.5" y="1.5" width="301" height="105" rx="11" fill="{INK}" fill-opacity="0.78" stroke="{PORCELAIN}" stroke-opacity="0.18" stroke-width="1.2"/>
          <!-- Break-even diagram -->
          <path d="M22 18V78H140" stroke="{PORCELAIN}" stroke-opacity="0.7" stroke-width="1.4" stroke-linecap="round"/>
          <!-- Fixed overhead plateau -->
          <path d="M22 48H136" stroke="{CORAL}" stroke-width="1.4" stroke-dasharray="4 3"/>
          <!-- Variable CM line crossing break-even -->
          <path d="M24 73L132 21" stroke="{FOREST}" stroke-width="1.9" stroke-linecap="round"/>
          <path d="M76 48L132 21V48H76Z" fill="{FOREST}" fill-opacity="0.24"/>
          <circle cx="76" cy="48" r="4.5" fill="{GOLD}" stroke="{PAPER}" stroke-width="1.25"/>
          <text x="112" y="17" fill="{FOREST}" font-family="{MONO_FONT}" font-size="6.8" font-weight="700">+PROFIT ZONE</text>
          <text x="78" y="92" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7.1">BEP: 38.8–50.1 ORD/N</text>
          <!-- Adjustment arrows & Interactive sliders -->
          <g transform="translate(158, 18)">
            <path d="M12 10V26M8 14L12 10L16 14" stroke="{FOREST}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
            <text x="23" y="21" fill="{PAPER}" font-family="{MONO_FONT}" font-size="6.8">FEE / AOV</text>
            <path d="M12 34V50M8 46L12 50L16 46" stroke="{GOLD}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
            <text x="23" y="45" fill="{GOLD}" font-family="{MONO_FONT}" font-size="6.8">STORES / COST</text>
            <!-- Slider rails -->
            <path d="M68 15H124M68 35H124M68 55H124" stroke="{PORCELAIN}" stroke-opacity="0.34" stroke-width="1.6" stroke-linecap="round"/>
            <circle cx="88" cy="15" r="4.2" fill="{NAVY}" stroke="{COBALT}" stroke-width="1.5"/>
            <circle cx="110" cy="35" r="4.2" fill="{NAVY}" stroke="{GOLD}" stroke-width="1.5"/>
            <circle cx="96" cy="55" r="4.2" fill="{NAVY}" stroke="{FOREST}" stroke-width="1.5"/>
            <text x="66" y="72" text-anchor="middle" fill="{PORCELAIN}" fill-opacity="0.72" font-family="{MONO_FONT}" font-size="6.7">SENSITIVITY LEVERS</text>
          </g>
        </svg>
        """
    ),
    "cfo_briefing": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 304 108" width="304" height="108" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Annotated financial report dossier, notebook tabs, magnifying glass over highlighted figures, and evidence flow">
          <rect x="1.5" y="1.5" width="301" height="105" rx="11" fill="{INK}" fill-opacity="0.78" stroke="{PORCELAIN}" stroke-opacity="0.18" stroke-width="1.2"/>
          <!-- Analytical notebook & CFO briefing sheet -->
          <rect x="26" y="19" width="68" height="72" rx="4" fill="{NAVY}" stroke="{PORCELAIN}" stroke-opacity="0.36" stroke-width="1"/>
          <rect x="18" y="13" width="68" height="72" rx="4" fill="{INK}" stroke="{PORCELAIN}" stroke-width="1.35"/>
          <!-- Spiral notebook ticks -->
          <path d="M15 24H21M15 36H21M15 48H21M15 60H21M15 72H21" stroke="{GOLD}" stroke-width="1.4" stroke-linecap="round"/>
          <path d="M28 26H68M28 35H76M28 44H58" stroke="{PORCELAIN}" stroke-opacity="0.68" stroke-width="1.25" stroke-linecap="round"/>
          <!-- Highlighted verified KPI band -->
          <rect x="28" y="51" width="44" height="10" rx="2" fill="{GOLD}" fill-opacity="0.24" stroke="{GOLD}" stroke-width="1"/>
          <text x="50" y="58.5" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="6.8" font-weight="700">-₹24.36/ORD</text>
          <path d="M28 70H64" stroke="{PORCELAIN}" stroke-opacity="0.45" stroke-width="1.2" stroke-linecap="round"/>
          <!-- Editorial brass magnifying glass (strictly no robots/chatbots) -->
          <g transform="translate(76, 35)">
            <circle cx="20" cy="20" r="14" fill="{NAVY}" fill-opacity="0.92" stroke="{GOLD}" stroke-width="1.8"/>
            <path d="M14 20L18.5 24.5L26.5 16" stroke="{FOREST}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M30.5 30.5L40 40" stroke="{GOLD}" stroke-width="2.5" stroke-linecap="round"/>
          </g>
          <!-- Evidence-flow verification pipeline -->
          <g transform="translate(142, 20)">
            <rect x="4" y="8" width="42" height="20" rx="4" fill="{NAVY}" stroke="{COBALT}" stroke-width="1.35"/>
            <text x="25" y="20.5" text-anchor="middle" fill="{PAPER}" font-family="{MONO_FONT}" font-size="7.1" font-weight="700">TOOLS</text>
            <path d="M46 18H68M64 14.5L68 18L64 21.5" stroke="{PORCELAIN}" stroke-opacity="0.75" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>
            <rect x="70" y="8" width="66" height="20" rx="4" fill="{NAVY}" stroke="{FOREST}" stroke-width="1.35"/>
            <text x="103" y="20.5" text-anchor="middle" fill="{PAPER}" font-family="{MONO_FONT}" font-size="7.1" font-weight="700">AUDIT ✓</text>
            <path d="M12 44H132" stroke="{GOLD}" stroke-opacity="0.45" stroke-width="1.2" stroke-dasharray="3 2"/>
            <text x="72" y="59" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="8.2" font-weight="700">36 / 36 EVAL</text>
            <text x="72" y="69" text-anchor="middle" fill="{FOREST}" font-family="{MONO_FONT}" font-size="6.8">0 UNVERIFIED CLAIMS</text>
          </g>
        </svg>
        """
    ),
    "data_methodology": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 304 108" width="304" height="108" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Database cylinder, UTC to IST timestamp normalization clock, and validated spreadsheet ledger">
          <rect x="1.5" y="1.5" width="301" height="105" rx="11" fill="{INK}" fill-opacity="0.78" stroke="{PORCELAIN}" stroke-opacity="0.18" stroke-width="1.2"/>
          <!-- Raw DB cylinder -->
          <g transform="translate(18, 19)">
            <ellipse cx="20" cy="11" rx="18" ry="6" fill="{NAVY}" stroke="{PORCELAIN}" stroke-width="1.35"/>
            <path d="M2 11V48C2 51.3 10 54 20 54C30 54 38 51.3 38 48V11" stroke="{PORCELAIN}" stroke-width="1.35"/>
            <path d="M2 23C2 26.3 10 29 20 29C30 29 38 26.3 38 23" stroke="{PORCELAIN}" stroke-opacity="0.52" stroke-width="1.1"/>
            <path d="M2 36C2 39.3 10 42 20 42C30 42 38 39.3 38 36" stroke="{PORCELAIN}" stroke-opacity="0.52" stroke-width="1.1"/>
            <text x="20" y="68" text-anchor="middle" fill="{PORCELAIN}" font-family="{MONO_FONT}" font-size="7.1">340.2K RAW</text>
          </g>
          <!-- Cleaning / Dedupe Arrow -->
          <path d="M64 46H88M84 42L88 46L84 50" stroke="{COBALT}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
          <text x="76" y="37" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="6.1">-3,702</text>
          <!-- UTC to IST Clock -->
          <g transform="translate(94, 21)">
            <circle cx="24" cy="24" r="20" fill="{NAVY}" stroke="{GOLD}" stroke-width="1.5"/>
            <path d="M24 24V12M24 24L33 29" stroke="{PAPER}" stroke-width="1.5" stroke-linecap="round"/>
            <path d="M12 7L17 12M36 7L31 12" stroke="{GOLD}" stroke-width="1.3" stroke-linecap="round"/>
            <text x="24" y="57" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7" font-weight="700">+05:30 IST</text>
            <text x="24" y="67" text-anchor="middle" fill="{PORCELAIN}" fill-opacity="0.68" font-family="{MONO_FONT}" font-size="6">102.2K UTC</text>
          </g>
          <!-- Second flow arrow -->
          <path d="M148 46H172M168 42L172 46L168 50" stroke="{COBALT}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
          <!-- Clean spreadsheet & validation seal -->
          <g transform="translate(180, 17)">
            <rect x="0" y="4" width="96" height="54" rx="5" fill="{NAVY}" stroke="{FOREST}" stroke-width="1.4"/>
            <path d="M0 17H96M32 4V58M64 4V58M0 31H96M0 45H96" stroke="{PORCELAIN}" stroke-opacity="0.22" stroke-width="1"/>
            <rect x="6" y="8" width="20" height="5" rx="1.5" fill="{GOLD}" fill-opacity="0.5"/>
            <rect x="38" y="8" width="20" height="5" rx="1.5" fill="{COBALT}" fill-opacity="0.55"/>
            <circle cx="88" cy="48" r="12" fill="{FOREST}" stroke="{PAPER}" stroke-width="1.35"/>
            <path d="M82.5 48L86.5 52L94 44.5" stroke="{PAPER}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>
            <text x="40" y="72" text-anchor="middle" fill="{FOREST}" font-family="{MONO_FONT}" font-size="7.4" font-weight="700">8/8 SQL PARITY</text>
          </g>
        </svg>
        """
    ),
}


CALLOUT_DOODLES: dict[str, str] = {
    "executive_callout": _compact(
        f"""
        <svg viewBox="0 0 92 74" width="92" height="74" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          <ellipse cx="46" cy="27" rx="35" ry="17" stroke="{GOLD}" stroke-width="1.45" stroke-dasharray="3.5 2.5" transform="rotate(-5 46 27)"/>
          <path d="M22 30L35 21L46 27L62 15" stroke="{COBALT}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M56 15H62V21" stroke="{COBALT}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M16 51H76" stroke="{PORCELAIN}" stroke-opacity="0.35" stroke-width="1.1"/>
          <text x="46" y="64" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7.6" font-weight="700">RESTRUCTURE</text>
        </svg>
        """
    ),
    "margin_bridge": _compact(
        f"""
        <svg viewBox="0 0 92 74" width="92" height="74" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          <path d="M10 40H82" stroke="{PORCELAIN}" stroke-opacity="0.45" stroke-width="1.2"/>
          <rect x="14" y="16" width="16" height="24" rx="2" fill="{FOREST}" fill-opacity="0.82" stroke="{PAPER}" stroke-opacity="0.7"/>
          <rect x="36" y="40" width="16" height="22" rx="2" fill="{CORAL}" fill-opacity="0.85" stroke="{PAPER}" stroke-opacity="0.7"/>
          <rect x="58" y="28" width="16" height="12" rx="2" fill="{GOLD}" fill-opacity="0.75" stroke="{PAPER}" stroke-opacity="0.7"/>
          <path d="M14 10C32 3 56 5 72 16" stroke="{GOLD}" stroke-width="1.3" stroke-dasharray="2.5 2"/>
          <text x="22" y="13" text-anchor="middle" fill="{FOREST}" font-family="{MONO_FONT}" font-size="6.4">+VAR</text>
          <text x="66" y="64" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="6.5">₹70.2 FIX</text>
        </svg>
        """
    ),
    "city_network": _compact(
        f"""
        <svg viewBox="0 0 92 74" width="92" height="74" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          <path d="M16 51C30 22 60 16 74 37" stroke="{COBALT}" stroke-width="1.6" stroke-dasharray="3.5 2" stroke-linecap="round"/>
          <circle cx="16" cy="51" r="6" fill="{FOREST}" stroke="{PAPER}" stroke-width="1.25"/>
          <circle cx="46" cy="25" r="4.5" fill="{GOLD}" stroke="{PAPER}" stroke-width="1.2"/>
          <circle cx="74" cy="37" r="6" fill="{CORAL}" stroke="{PAPER}" stroke-width="1.25"/>
          <text x="16" y="65" text-anchor="middle" fill="{FOREST}" font-family="{MONO_FONT}" font-size="6.5">45/N</text>
          <text x="74" y="65" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="6.5">23/N</text>
        </svg>
        """
    ),
    "rct_split": _compact(
        f"""
        <svg viewBox="0 0 92 74" width="92" height="74" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          <path d="M18 49H74M46 16V49" stroke="{PORCELAIN}" stroke-opacity="0.6" stroke-width="1.3" stroke-linecap="round"/>
          <path d="M22 25L70 19" stroke="{GOLD}" stroke-width="1.7" stroke-linecap="round"/>
          <path d="M22 25L17 38H27L22 25Z" fill="{FOREST}" fill-opacity="0.78" stroke="{PAPER}" stroke-opacity="0.75"/>
          <path d="M70 19L65 32H75L70 19Z" fill="{CORAL}" fill-opacity="0.78" stroke="{PAPER}" stroke-opacity="0.75"/>
          <text x="46" y="63" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7.3" font-weight="700">VOL ≠ ROI</text>
        </svg>
        """
    ),
    "repeat_loop": _compact(
        f"""
        <svg viewBox="0 0 92 74" width="92" height="74" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          <path d="M27 31A17 17 0 1 1 59 38" stroke="{GOLD}" stroke-width="1.7" stroke-linecap="round"/>
          <path d="M54 32L60 39L66 33" stroke="{GOLD}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>
          <text x="43" y="34" text-anchor="middle" fill="{PAPER}" font-family="{MONO_FONT}" font-size="8.6" font-weight="700">85.7%</text>
          <path d="M18 53H74" stroke="{CORAL}" stroke-width="1.1" stroke-dasharray="2.5 2"/>
          <text x="46" y="65" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="6.8">NO DAY HALO</text>
        </svg>
        """
    ),
    "breakeven_sketch": _compact(
        f"""
        <svg viewBox="0 0 92 74" width="92" height="74" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          <path d="M14 14V51H78" stroke="{PORCELAIN}" stroke-opacity="0.62" stroke-width="1.35"/>
          <path d="M14 34H74" stroke="{CORAL}" stroke-width="1.35" stroke-dasharray="3.5 2"/>
          <path d="M16 49L72 17" stroke="{FOREST}" stroke-width="1.8" stroke-linecap="round"/>
          <circle cx="43" cy="34" r="4" fill="{GOLD}" stroke="{PAPER}" stroke-width="1"/>
          <text x="46" y="64" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7">SIMULATION</text>
        </svg>
        """
    ),
    "grounding_seal": _compact(
        f"""
        <svg viewBox="0 0 92 74" width="92" height="74" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          <circle cx="38" cy="30" r="17" fill="{NAVY}" stroke="{GOLD}" stroke-width="1.7"/>
          <path d="M30 30L35.5 35.5L47 24" stroke="{FOREST}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M51 43L64 56" stroke="{GOLD}" stroke-width="2.5" stroke-linecap="round"/>
          <text x="46" y="66" text-anchor="middle" fill="{PORCELAIN}" fill-opacity="0.82" font-family="{MONO_FONT}" font-size="6.9" font-weight="700">100% CITED</text>
        </svg>
        """
    ),
    "refund_shift": _compact(
        f"""
        <svg viewBox="0 0 92 74" width="92" height="74" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          <circle cx="22" cy="34" r="11" fill="{NAVY}" stroke="{COBALT}" stroke-width="1.45"/>
          <circle cx="70" cy="34" r="11" fill="{NAVY}" stroke="{CORAL}" stroke-width="1.45"/>
          <path d="M32 23C42 13 50 13 60 23" stroke="{GOLD}" stroke-width="1.5" stroke-dasharray="2.5 2" stroke-linecap="round"/>
          <path d="M36 22L31 24L33 19" stroke="{GOLD}" stroke-width="1.5" stroke-linecap="round"/>
          <text x="46" y="13" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7.6" font-weight="700">+6.0h</text>
          <text x="22" y="57" text-anchor="middle" fill="{PORCELAIN}" font-family="{MONO_FONT}" font-size="6.4">PARENT</text>
          <text x="70" y="57" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="6.4">-R LINK</text>
        </svg>
        """
    ),
}


SECTION_MARKS: dict[str, str] = {
    "timeline": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M3 16L8 11L12 13.5L19 5.5" stroke="{GOLD}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/><path d="M15 5.5H19V9.5" stroke="{GOLD}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    ),
    "city": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M3 18V11H7V18M7 18V6H12V18M12 18V9H17V18" stroke="{PORCELAIN}" stroke-width="1.4" stroke-linejoin="round"/><rect x="8.8" y="8.5" width="1.6" height="1.6" fill="{GOLD}"/><rect x="13.8" y="11.5" width="1.6" height="1.6" fill="{COBALT}"/></svg>'
    ),
    "ledger": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><rect x="4" y="3" width="14" height="16" rx="2" stroke="{PORCELAIN}" stroke-width="1.4"/><path d="M7 7.5H15M7 11H13M7 14.5H11" stroke="{GOLD}" stroke-width="1.45" stroke-linecap="round"/></svg>'
    ),
    "store": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><rect x="4" y="8" width="14" height="10" rx="1.5" stroke="{PORCELAIN}" stroke-width="1.4"/><path d="M3 8L5.5 4H16.5L19 8Z" stroke="{GOLD}" stroke-width="1.4" stroke-linejoin="round"/><rect x="9" y="12" width="4" height="6" stroke="{COBALT}" stroke-width="1.3"/></svg>'
    ),
    "network": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="5" cy="15" r="2.3" stroke="{FOREST}" stroke-width="1.5"/><circle cx="11" cy="5.5" r="2.3" stroke="{GOLD}" stroke-width="1.5"/><circle cx="17" cy="15" r="2.3" stroke="{CORAL}" stroke-width="1.5"/><path d="M6.6 13L9.8 7.5M12.2 7.5L15.4 13" stroke="{COBALT}" stroke-width="1.3" stroke-dasharray="2 1.5"/></svg>'
    ),
    "clock": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="11" cy="11" r="7.5" stroke="{GOLD}" stroke-width="1.5"/><path d="M11 6.5V11L14.5 13" stroke="{PAPER}" stroke-width="1.5" stroke-linecap="round"/></svg>'
    ),
    "split": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M3 11H9L16 5.5M9 11L16 16.5" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round"/><circle cx="17" cy="5.5" r="2" fill="{COBALT}"/><circle cx="17" cy="16.5" r="2" fill="{CORAL}"/></svg>'
    ),
    "balance": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M4 18H18M11 4V18M5 8H17" stroke="{PORCELAIN}" stroke-width="1.4" stroke-linecap="round"/><circle cx="5" cy="11" r="2" stroke="{FOREST}" stroke-width="1.4"/><circle cx="17" cy="11" r="2" stroke="{GOLD}" stroke-width="1.4"/></svg>'
    ),
    "basket": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M4 9H18L16 17H6L4 9Z" stroke="{PORCELAIN}" stroke-width="1.4" stroke-linejoin="round"/><path d="M8 9L10.5 4.5M14 9L11.5 4.5" stroke="{GOLD}" stroke-width="1.4" stroke-linecap="round"/></svg>'
    ),
    "loop": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M4.5 11A6.5 6.5 0 1 1 16 14.5" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round"/><path d="M14 12L16.5 15L19 12.5" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round"/></svg>'
    ),
    "sliders": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M3 7H19M3 15H19" stroke="{PORCELAIN}" stroke-opacity="0.72" stroke-width="1.4" stroke-linecap="round"/><circle cx="8" cy="7" r="2.3" fill="{INK}" stroke="{GOLD}" stroke-width="1.5"/><circle cx="14" cy="15" r="2.3" fill="{INK}" stroke="{COBALT}" stroke-width="1.5"/></svg>'
    ),
    "breakeven": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M4 11H18" stroke="{CORAL}" stroke-width="1.3" stroke-dasharray="2.5 2"/><path d="M4 17L18 5" stroke="{FOREST}" stroke-width="1.6" stroke-linecap="round"/><circle cx="11" cy="11" r="2" fill="{GOLD}"/></svg>'
    ),
    "funnel": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M3 5H19L13 12V17L9 15.5V12L3 5Z" stroke="{COBALT}" stroke-width="1.45" stroke-linejoin="round"/></svg>'
    ),
    "audit": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="11" cy="11" r="7.5" stroke="{FOREST}" stroke-width="1.5"/><path d="M7.5 11L10 13.5L15 8.5" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    ),
}


EMPTY_DESK_ILLUSTRATION = _compact(
    f"""
    <svg class="no-vignette-svg" viewBox="0 0 560 138" width="560" height="138" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Editorial financial briefing desk illustrating DuckDB tools, numerical claim audit, and cited CFO memo workflow">
      <rect x="1.5" y="1.5" width="557" height="135" rx="12" fill="{INK}" fill-opacity="0.58" stroke="{PORCELAIN}" stroke-opacity="0.16" stroke-width="1.2"/>
      <!-- Open financial research notebook -->
      <g transform="translate(26, 20)">
        <rect x="0" y="0" width="136" height="96" rx="6" fill="{NAVY}" stroke="{PORCELAIN}" stroke-opacity="0.72" stroke-width="1.35"/>
        <path d="M68 0V96" stroke="{GOLD}" stroke-opacity="0.55" stroke-width="1.2" stroke-dasharray="3 2"/>
        <!-- Left page lines -->
        <path d="M12 18H56M12 28H52M12 38H58M12 48H48" stroke="{PORCELAIN}" stroke-opacity="0.55" stroke-width="1.2" stroke-linecap="round"/>
        <rect x="12" y="58" width="44" height="24" rx="3" fill="{INK}" stroke="{CORAL}" stroke-width="1"/>
        <text x="34" y="73" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="8" font-weight="700">-₹24.36</text>
        <!-- Right page sketch -->
        <path d="M80 22H124M80 32H118" stroke="{PORCELAIN}" stroke-opacity="0.55" stroke-width="1.2" stroke-linecap="round"/>
        <rect x="80" y="42" width="14" height="28" rx="2" fill="{FOREST}" fill-opacity="0.75"/>
        <rect x="100" y="54" width="14" height="16" rx="2" fill="{COBALT}" fill-opacity="0.75"/>
        <path d="M78 78H126" stroke="{GOLD}" stroke-width="1.2"/>
        <text x="103" y="88" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="6.4">LEDGER AUDIT</text>
      </g>
      <!-- Arrow 1 -->
      <path d="M174 68H206M201 63L206 68L201 73" stroke="{COBALT}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
      <!-- Center: Approved Tools & Magnifier -->
      <g transform="translate(216, 24)">
        <rect x="0" y="4" width="128" height="86" rx="8" fill="{NAVY}" fill-opacity="0.75" stroke="{COBALT}" stroke-width="1.3"/>
        <text x="64" y="23" text-anchor="middle" fill="{PAPER}" font-family="{MONO_FONT}" font-size="8" font-weight="700">10 VERIFIED TOOLS</text>
        <text x="64" y="36" text-anchor="middle" fill="{PORCELAIN}" fill-opacity="0.72" font-family="{MONO_FONT}" font-size="6.6">get_kpi • compare_cities</text>
        <text x="64" y="47" text-anchor="middle" fill="{PORCELAIN}" fill-opacity="0.72" font-family="{MONO_FONT}" font-size="6.6">analyze_exp • run_scenario</text>
        <circle cx="64" cy="68" r="11" fill="{INK}" stroke="{GOLD}" stroke-width="1.5"/>
        <path d="M59.5 68L63 71.5L69.5 64.5" stroke="{FOREST}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
      </g>
      <!-- Arrow 2 -->
      <path d="M354 68H386M381 63L386 68L381 73" stroke="{COBALT}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
      <!-- Right: Evidence-Cited CFO Memo + Grounding Seal -->
      <g transform="translate(396, 22)">
        <rect x="0" y="2" width="136" height="90" rx="8" fill="{NAVY}" fill-opacity="0.82" stroke="{GOLD}" stroke-width="1.35"/>
        <text x="68" y="22" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="8" font-weight="700">GROUNDED BRIEF</text>
        <path d="M16 32H120" stroke="{GOLD}" stroke-opacity="0.35" stroke-width="1" stroke-dasharray="2 2"/>
        <text x="68" y="47" text-anchor="middle" fill="{PAPER}" font-family="{MONO_FONT}" font-size="7.4">36 / 36 CASES PASS</text>
        <text x="68" y="60" text-anchor="middle" fill="{FOREST}" font-family="{MONO_FONT}" font-size="7.4" font-weight="700">0 UNVERIFIED NUMBERS</text>
        <text x="68" y="76" text-anchor="middle" fill="{PORCELAIN}" fill-opacity="0.7" font-family="{MONO_FONT}" font-size="6.4">Explicit Abstention Guard</text>
      </g>
    </svg>
    """
)
