"""Original colourful NightOwl editorial SVG illustrations and visual storytelling panels."""

from __future__ import annotations

import base64
from html import escape

# Colourful NightOwl Midnight Illustration Palette
BG_DEEP = "#0C1426"      # Deep Midnight Frame
BG_PANEL = "#131F38"     # Elevated Navy Surface
BG_TILE = "#1A2A4A"      # Elevated Inner Tile
BORDER = "#334155"       # Crisp Slate Border
INK_LIGHT = "#F8FAFC"    # Bright Off-White Ink
TEXT_MUTED = "#94A3B8"   # Cool Slate Subtext
VIOLET = "#8B5CF6"       # NightOwl Primary Violet
CYAN = "#22D3EE"         # Luminous Cyan
GOLD = "#FBBF24"         # Warm Champagne Gold
EMERALD = "#34D399"      # Emerald Green
CORAL = "#FB7185"        # Soft Rose-Coral

MONO_FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

# Shared SVG animation stylesheet reused across hero scenes, story panels, and callout doodles
_SVG_ANIM_CSS = (
    "<style>"
    "@keyframes twinkle { 0%, 100% { opacity: .95; } 50% { opacity: .28; } }"
    "@keyframes flowRoute { from { stroke-dashoffset: 26; } to { stroke-dashoffset: 0; } }"
    "@keyframes floatSoft { 0%, 100% { transform: translate(0px, 0px); } 50% { transform: translate(0px, -2.5px); } }"
    "@keyframes courierGlide { 0%, 100% { transform: translate(0px, 0px); } 50% { transform: translate(7px, -1.2px); } }"
    "@keyframes beaconPulse { 0%, 100% { opacity: 1; } 50% { opacity: .35; } }"
    "@keyframes slideA { 0%, 100% { transform: translateX(-5px); } 50% { transform: translateX(5px); } }"
    "@keyframes slideB { 0%, 100% { transform: translateX(5px); } 50% { transform: translateX(-5px); } }"
    ".st1 { animation: twinkle 3.1s ease-in-out infinite; }"
    ".st2 { animation: twinkle 4.2s ease-in-out 1.1s infinite; }"
    ".route { stroke-dasharray: 7 6; animation: flowRoute 1.6s linear infinite; }"
    ".route-slow { stroke-dasharray: 6 5; animation: flowRoute 2.4s linear infinite; }"
    ".float { animation: floatSoft 3.2s ease-in-out infinite; }"
    ".float-delay { animation: floatSoft 3.6s ease-in-out 1.2s infinite; }"
    ".glide { animation: courierGlide 3.8s ease-in-out infinite; }"
    ".beacon { animation: beaconPulse 2.3s ease-in-out infinite; }"
    ".beacon-delay { animation: beaconPulse 2.6s ease-in-out 0.9s infinite; }"
    ".slide-a { animation: slideA 3.4s ease-in-out infinite; }"
    ".slide-b { animation: slideB 3.8s ease-in-out infinite; }"
    "@media (prefers-reduced-motion: reduce) { "
    ".st1, .st2, .route, .route-slow, .float, .float-delay, .glide, .beacon, .beacon-delay, .slide-a, .slide-b "
    "{ animation: none; } }"
    "</style>"
)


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
    """Encode an inline SVG string as a base64 data-URI <img> so it renders crisply."""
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
      {_SVG_ANIM_CSS}
      <rect x="1" y="1" width="44" height="30" rx="7" fill="{BG_DEEP}" stroke="{VIOLET}" stroke-opacity="0.65" stroke-width="1.1"/>
      <path d="M5 25H41" stroke="{CYAN}" stroke-opacity="0.45" stroke-width="1" stroke-linecap="round"/>
      <rect x="7" y="14" width="6" height="11" fill="{BG_PANEL}" stroke="{CYAN}" stroke-opacity="0.7" stroke-width="1"/>
      <rect x="15" y="10" width="7" height="15" fill="{BG_PANEL}" stroke="{INK_LIGHT}" stroke-opacity="0.85" stroke-width="1"/>
      <rect x="24" y="16" width="6" height="9" fill="{BG_PANEL}" stroke="{VIOLET}" stroke-opacity="0.8" stroke-width="1"/>
      <rect x="17" y="13" width="1.6" height="1.6" fill="{GOLD}" class="st1"/>
      <rect x="19.5" y="17" width="1.6" height="1.6" fill="{GOLD}" class="st2"/>
      <path d="M35.5 7.5A4.8 4.8 0 1 0 40 13.8A3.8 3.8 0 1 1 35.5 7.5Z" fill="{GOLD}" stroke="{INK_LIGHT}" stroke-width="0.6"/>
      <circle cx="34" cy="21" r="2.2" fill="{CYAN}" class="beacon"/>
    </svg>
    """
)


HERO_ILLUSTRATIONS: dict[str, str] = {
    "executive_overview": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 304 108" width="304" height="108" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Animated midnight city skyline, 00 to 04 IST clock, scooter rider, and unit margin annotations">
          {_SVG_ANIM_CSS}
          <rect x="1.5" y="1.5" width="301" height="105" rx="11" fill="{BG_DEEP}" stroke="{VIOLET}" stroke-opacity="0.42" stroke-width="1.2"/>
          <path d="M12 24H292M12 52H184M12 86H292" stroke="{BG_TILE}" stroke-width="1"/>
          <circle cx="48" cy="14" r="1.3" fill="{GOLD}" class="st1"/>
          <circle cx="88" cy="18" r="1.2" fill="{CYAN}" class="st2"/>
          <circle cx="132" cy="13" r="1.3" fill="{GOLD}" class="st1"/>
          <path d="M21 13A6 6 0 1 0 28 20.8A4.8 4.8 0 1 1 21 13Z" fill="{GOLD}"/>
          <path d="M14 86V54H26V86M26 86V40H40V86M40 86V58H51V86M51 86V31H66V86M66 86V47H80V86M80 86V61H93V86" fill="{BG_PANEL}" stroke="{CYAN}" stroke-opacity="0.72" stroke-width="1.2" stroke-linejoin="round"/>
          <rect x="30" y="46" width="2.3" height="2.3" fill="{GOLD}" class="st1"/><rect x="34.5" y="53" width="2.3" height="2.3" fill="{GOLD}" class="st2"/>
          <rect x="55" y="38" width="2.3" height="2.3" fill="{GOLD}" class="st2"/><rect x="60" y="46" width="2.3" height="2.3" fill="{GOLD}" class="st1"/>
          <rect x="55" y="58" width="2.3" height="2.3" fill="{GOLD}"/><rect x="70" y="54" width="2.3" height="2.3" fill="{GOLD}" class="st2"/>
          <path d="M12 86H190" stroke="{CYAN}" stroke-opacity="0.45" stroke-width="1.15" stroke-linecap="round"/>
          <path d="M98 86H184" stroke="{GOLD}" stroke-opacity="0.8" stroke-width="1.15" class="route"/>
          <!-- Gliding scooter rider & violet insulated pack -->
          <g transform="translate(96, 48)">
            <g class="glide">
              <path d="M-8 20H1M-12 25H-2" stroke="{CYAN}" stroke-width="1.3" stroke-linecap="round"/>
              <rect x="3" y="9" width="12" height="12" rx="2.5" fill="{VIOLET}" stroke="{INK_LIGHT}" stroke-width="1"/>
              <path d="M6 15H12" stroke="{GOLD}" stroke-width="1.3" stroke-linecap="round"/>
              <circle cx="21" cy="7" r="4" fill="{BG_TILE}" stroke="{INK_LIGHT}" stroke-width="1.2"/>
              <path d="M18 12L25 20L32 18" stroke="{INK_LIGHT}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M10 29H28L33 17H36" stroke="{CYAN}" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round"/>
              <circle cx="11" cy="32" r="5" fill="{BG_DEEP}" stroke="{GOLD}" stroke-width="1.4"/>
              <circle cx="34" cy="32" r="5" fill="{BG_DEEP}" stroke="{GOLD}" stroke-width="1.4"/>
              <circle cx="39" cy="21" r="1.7" fill="{GOLD}" class="beacon"/>
            </g>
          </g>
          <!-- Grocery bag -->
          <g transform="translate(152, 52)">
            <g class="float">
              <path d="M4 11L14 6L24 11V30L14 34L4 30V11Z" fill="{BG_TILE}" stroke="{INK_LIGHT}" stroke-width="1.25" stroke-linejoin="round"/>
              <path d="M4 11L14 16L24 11M14 16V34" stroke="{CYAN}" stroke-width="1.1"/>
              <path d="M9.5 8.5C9.5 4.8 18.5 4.8 18.5 8.5" stroke="{GOLD}" stroke-width="1.35" stroke-linecap="round"/>
            </g>
          </g>
          <!-- 00-04 IST Clock -->
          <g transform="translate(186, 17)">
            <circle cx="25" cy="25" r="22" fill="{BG_PANEL}" stroke="{CYAN}" stroke-opacity="0.7" stroke-width="1.35"/>
            <path d="M25 3A22 22 0 0 1 44.1 36L25 25Z" fill="{GOLD}" fill-opacity="0.22" class="beacon"/>
            <path d="M25 3A22 22 0 0 1 44.1 36" stroke="{GOLD}" stroke-width="2.2" stroke-linecap="round"/>
            <path d="M25 25V10M25 25L38 32.5" stroke="{INK_LIGHT}" stroke-width="1.6" stroke-linecap="round"/>
            <circle cx="25" cy="25" r="2.1" fill="{GOLD}" class="beacon"/>
            <text x="25" y="59" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7.3" font-weight="700">00–04 IST</text>
          </g>
          <!-- Margin annotations -->
          <g transform="translate(242, 18)">
            <path d="M8 17L15 10L22 17M15 10V28" stroke="{EMERALD}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" class="float"/>
            <text x="33" y="21" fill="{EMERALD}" font-family="{MONO_FONT}" font-size="7.6" font-weight="700">+14.8%</text>
            <text x="33" y="30" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="6.1">EXP VOL</text>
            <path d="M6 46H52" stroke="{BORDER}" stroke-width="1" stroke-dasharray="2 2"/>
            <ellipse cx="29" cy="61" rx="22" ry="11" stroke="{CORAL}" stroke-width="1.35" class="route-slow" transform="rotate(-5 29 61)"/>
            <text x="29" y="63.5" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="8.2" font-weight="700">-₹24.36</text>
            <text x="29" y="81" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="6.2">NIGHT CM/ORD</text>
          </g>
        </svg>
        """
    ),
    "unit_economics": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 304 108" width="304" height="108" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Animated receipt ledger, rupee coins, delivery fulfillment cost, and dark store overhead">
          {_SVG_ANIM_CSS}
          <rect x="1.5" y="1.5" width="301" height="105" rx="11" fill="{BG_DEEP}" stroke="{VIOLET}" stroke-opacity="0.42" stroke-width="1.2"/>
          <path d="M14 14H74V89L68 84.5L62 89L56 84.5L50 89L44 84.5L38 89L32 84.5L26 89L20 84.5L14 89V14Z" fill="{BG_PANEL}" stroke="{CYAN}" stroke-width="1.25" stroke-linejoin="round"/>
          <path d="M22 25H54M22 34H65M22 43H49M22 52H62" stroke="{TEXT_MUTED}" stroke-width="1.25" stroke-linecap="round"/>
          <path d="M22 65H66" stroke="{GOLD}" stroke-width="1.15" class="route-slow"/>
          <text x="44" y="78" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="8.4" font-weight="700" class="beacon">-₹24.36</text>
          <g transform="translate(88, 22)">
            <g class="float">
              <ellipse cx="14" cy="40" rx="12" ry="4.5" fill="{BG_DEEP}" stroke="{GOLD}" stroke-width="1.25"/>
              <path d="M2 33V40C2 42.5 7.4 44.5 14 44.5C20.6 44.5 26 42.5 26 40V33" stroke="{GOLD}" stroke-width="1.25"/>
              <ellipse cx="14" cy="33" rx="12" ry="4.5" fill="{BG_TILE}" stroke="{GOLD}" stroke-width="1.25"/>
              <ellipse cx="14" cy="26" rx="12" ry="4.5" fill="{BG_TILE}" stroke="{GOLD}" stroke-width="1.35"/>
              <text x="14" y="28.5" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7.4" font-weight="700">₹</text>
            </g>
            <text x="14" y="56" text-anchor="middle" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="6.4">22% NET</text>
          </g>
          <g transform="translate(128, 20)">
            <g class="glide">
              <path d="M4 22L16 16L28 22V37L16 43L4 37V22Z" fill="{BG_PANEL}" stroke="{VIOLET}" stroke-width="1.35" stroke-linejoin="round"/>
              <path d="M4 22L16 28L28 22M16 28V43" stroke="{VIOLET}" stroke-width="1.15"/>
              <path d="M-3 28H2M-5 33H1" stroke="{CYAN}" stroke-width="1.2" stroke-linecap="round"/>
            </g>
            <text x="16" y="56" text-anchor="middle" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="6.7">₹58 + ₹7</text>
            <text x="16" y="65" text-anchor="middle" fill="{CYAN}" font-family="{MONO_FONT}" font-size="6.2">RIDER+PKG</text>
          </g>
          <g transform="translate(174, 21)">
            <rect x="4" y="14" width="38" height="28" rx="3" fill="{BG_PANEL}" stroke="{GOLD}" stroke-width="1.25"/>
            <path d="M2 14L8 7H38L44 14Z" fill="{BG_TILE}" stroke="{GOLD}" stroke-width="1.15" stroke-linejoin="round"/>
            <rect x="17" y="26" width="12" height="16" fill="{BG_DEEP}" stroke="{INK_LIGHT}" stroke-opacity="0.7" stroke-width="1.1"/>
            <circle cx="35" cy="23" r="3" fill="{GOLD}" class="beacon"/>
            <text x="23" y="54" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="6.8" font-weight="700">₹2,300/N</text>
            <text x="23" y="63" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="6.2">-₹70.2/ORD</text>
          </g>
          <g transform="translate(232, 16)">
            <path d="M4 44H60" stroke="{TEXT_MUTED}" stroke-width="1.1"/>
            <rect x="10" y="18" width="13" height="26" rx="2" fill="{EMERALD}" fill-opacity="0.85" stroke="{INK_LIGHT}" stroke-opacity="0.6" class="float"/>
            <rect x="28" y="44" width="13" height="18" rx="2" fill="{CORAL}" fill-opacity="0.85" stroke="{INK_LIGHT}" stroke-opacity="0.6" class="float-delay"/>
            <ellipse cx="32" cy="25" rx="24" ry="12" stroke="{GOLD}" stroke-width="1.35" class="route-slow" transform="rotate(-7 32 25)"/>
            <text x="34" y="13" text-anchor="middle" fill="{EMERALD}" font-family="{MONO_FONT}" font-size="7.3" font-weight="700">+₹45.87 VAR</text>
            <text x="34" y="75" text-anchor="middle" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="6.5">BEP 50.1/N</text>
          </g>
        </svg>
        """
    ),
    "city_intelligence": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 304 108" width="304" height="108" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Animated four city skylines, delivery network routes, and density spread">
          {_SVG_ANIM_CSS}
          <rect x="1.5" y="1.5" width="301" height="105" rx="11" fill="{BG_DEEP}" stroke="{CYAN}" stroke-opacity="0.4" stroke-width="1.2"/>
          <path d="M12 78H238" stroke="{BORDER}" stroke-width="1.1"/>
          <path d="M16 78V48H27V78M27 78V36H41V78M41 78V54H52V78" fill="{BG_PANEL}" stroke="{EMERALD}" stroke-width="1.3"/>
          <circle cx="34" cy="26" r="4" fill="{EMERALD}" stroke="{INK_LIGHT}" stroke-width="1" class="beacon"/>
          <path d="M72 78V42H83V78M83 78V29H97V78M97 78V49H108V78" fill="{BG_PANEL}" stroke="{CYAN}" stroke-width="1.3"/>
          <circle cx="90" cy="21" r="4" fill="{CYAN}" stroke="{INK_LIGHT}" stroke-width="1" class="beacon-delay"/>
          <path d="M132 78V51H143V78M143 78V42H157V78M157 78V56H167V78" fill="{BG_PANEL}" stroke="{GOLD}" stroke-width="1.3"/>
          <circle cx="150" cy="34" r="3.6" fill="{GOLD}" stroke="{INK_LIGHT}" stroke-width="1" class="beacon"/>
          <path d="M190 78V54H202V78M202 78V46H216V78M216 78V57H228V78" fill="{BG_PANEL}" stroke="{CORAL}" stroke-width="1.3"/>
          <circle cx="209" cy="38" r="3.6" fill="{CORAL}" stroke="{INK_LIGHT}" stroke-width="1" class="beacon-delay"/>
          <path d="M38 24C54 11 72 11 86 20" stroke="{CYAN}" stroke-width="1.5" stroke-linecap="round" class="route"/>
          <path d="M94 20C114 10 132 18 146 32" stroke="{GOLD}" stroke-width="1.4" stroke-linecap="round" class="route"/>
          <path d="M154 34C172 24 188 26 205 37" stroke="{CORAL}" stroke-width="1.4" stroke-linecap="round" class="route"/>
          <text x="34" y="92" text-anchor="middle" fill="{EMERALD}" font-family="{MONO_FONT}" font-size="7.1" font-weight="700">BEN 45/N</text>
          <text x="90" y="92" text-anchor="middle" fill="{CYAN}" font-family="{MONO_FONT}" font-size="7.1" font-weight="700">MUM 40/N</text>
          <text x="150" y="92" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7.1" font-weight="700">GUR 23/N</text>
          <text x="209" y="92" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="7.1" font-weight="700">HYD 23/N</text>
          <g transform="translate(244, 18)">
            <rect x="4" y="6" width="44" height="58" rx="6" fill="{BG_TILE}" stroke="{VIOLET}" stroke-opacity="0.55" stroke-width="1.1"/>
            <path d="M14 26L26 15L38 26M26 15V41" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" class="float"/>
            <text x="26" y="53" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="8.4" font-weight="700">2.0×</text>
            <text x="26" y="61" text-anchor="middle" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="6.1">DENSITY</text>
          </g>
        </svg>
        """
    ),
    "experiment_analysis": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 304 108" width="304" height="108" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Animated randomized 42K assignment split paths and statistical outcome curve">
          {_SVG_ANIM_CSS}
          <rect x="1.5" y="1.5" width="301" height="105" rx="11" fill="{BG_DEEP}" stroke="{VIOLET}" stroke-opacity="0.42" stroke-width="1.2"/>
          <circle cx="34" cy="54" r="15" fill="{BG_TILE}" stroke="{INK_LIGHT}" stroke-width="1.35"/>
          <text x="34" y="52" text-anchor="middle" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="8.2" font-weight="700">42K</text>
          <text x="34" y="61" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="6">50 / 50</text>
          <path d="M49 48C64 38 72 28 84 28H176" stroke="{VIOLET}" stroke-width="1.7" stroke-linecap="round" class="route"/>
          <path d="M49 60C64 70 72 80 84 80H176" stroke="{CYAN}" stroke-width="1.7" stroke-linecap="round" class="route"/>
          <rect x="86" y="16" width="76" height="24" rx="6" fill="{BG_PANEL}" stroke="{VIOLET}" stroke-width="1.35"/>
          <text x="124" y="27" text-anchor="middle" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="7.4" font-weight="700">WAIVER (₹0)</text>
          <text x="124" y="36" text-anchor="middle" fill="{VIOLET}" font-family="{MONO_FONT}" font-size="6.1">TREATMENT ARM</text>
          <rect x="86" y="68" width="76" height="24" rx="6" fill="{BG_PANEL}" stroke="{CYAN}" stroke-width="1.35"/>
          <text x="124" y="79" text-anchor="middle" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="7.4" font-weight="700">PAID (₹25)</text>
          <text x="124" y="88" text-anchor="middle" fill="{CYAN}" font-family="{MONO_FONT}" font-size="6.1">CONTROL ARM</text>
          <circle cx="176" cy="28" r="3.4" fill="{VIOLET}" class="beacon"/><circle cx="176" cy="80" r="3.4" fill="{CYAN}" class="beacon-delay"/>
          <g transform="translate(192, 18)">
            <path d="M4 54C16 54 22 18 37 18C52 18 58 54 70 54" stroke="{CYAN}" stroke-width="1.5" stroke-linecap="round"/>
            <path d="M22 54C34 54 42 22 56 22C70 22 76 54 88 54" stroke="{VIOLET}" stroke-width="1.55" stroke-linecap="round" class="route-slow"/>
            <path d="M2 54H94" stroke="{BORDER}" stroke-width="1"/>
            <text x="48" y="12" text-anchor="middle" fill="{EMERALD}" font-family="{MONO_FONT}" font-size="8" font-weight="700" class="float">+14.85% VOL</text>
            <text x="48" y="67" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="7.6" font-weight="700">-₹261K ROI</text>
            <text x="48" y="77" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="6.2">p = 1.66e-10</text>
          </g>
        </svg>
        """
    ),
    "customer_behaviour": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 304 108" width="304" height="108" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Animated shopping basket, 8-week repeat purchase cycle, and customer frequency bars">
          {_SVG_ANIM_CSS}
          <rect x="1.5" y="1.5" width="301" height="105" rx="11" fill="{BG_DEEP}" stroke="{VIOLET}" stroke-opacity="0.42" stroke-width="1.2"/>
          <g transform="translate(18, 25)">
            <g class="float">
              <path d="M4 22H44L38 48H10L4 22Z" fill="{BG_PANEL}" stroke="{INK_LIGHT}" stroke-width="1.4" stroke-linejoin="round"/>
              <path d="M13 22L19 9M35 22L29 9" stroke="{GOLD}" stroke-width="1.45" stroke-linecap="round"/>
              <rect x="14" y="14" width="8" height="8" rx="1.5" fill="{VIOLET}" fill-opacity="0.8" stroke="{INK_LIGHT}" stroke-width="0.9"/>
              <circle cx="30" cy="17" r="4" fill="{EMERALD}" fill-opacity="0.85" stroke="{INK_LIGHT}" stroke-width="0.9"/>
              <path d="M14 30V41M24 30V41M34 30V41" stroke="{TEXT_MUTED}" stroke-width="1.2" stroke-linecap="round"/>
            </g>
            <text x="24" y="61" text-anchor="middle" fill="{CYAN}" font-family="{MONO_FONT}" font-size="6.4">NIGHT BASKET</text>
          </g>
          <g transform="translate(88, 18)">
            <path d="M16 36A23 23 0 1 1 56 44" stroke="{CYAN}" stroke-width="1.8" stroke-linecap="round" class="route"/>
            <path d="M51 38L57 45L63 39" stroke="{CYAN}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" class="beacon"/>
            <path d="M54 20A23 23 0 0 0 14 28" stroke="{GOLD}" stroke-width="1.45" stroke-linecap="round" class="route-slow"/>
            <text x="36" y="34" text-anchor="middle" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="10" font-weight="700">85.7%</text>
            <text x="36" y="45" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="6.7">REPEAT (8W)</text>
            <text x="36" y="70" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="6.2">21.4% PENETRATION</text>
          </g>
          <g transform="translate(178, 18)">
            <rect x="0" y="0" width="108" height="68" rx="7" fill="{BG_PANEL}" stroke="{BORDER}" stroke-width="1.1"/>
            <rect x="12" y="44" width="10" height="12" rx="1.5" fill="{CYAN}" fill-opacity="0.7" class="float"/>
            <rect x="26" y="28" width="10" height="28" rx="1.5" fill="{VIOLET}" class="float-delay"/>
            <rect x="40" y="18" width="10" height="38" rx="1.5" fill="{GOLD}" class="float"/>
            <text x="31" y="64" text-anchor="middle" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="5.8">1×   2+×   PARETO</text>
            <circle cx="64" cy="18" r="3.4" fill="{VIOLET}" class="beacon"/><circle cx="77" cy="18" r="3.4" fill="{VIOLET}" class="beacon-delay"/><circle cx="90" cy="18" r="3.4" fill="{VIOLET}" fill-opacity="0.45"/>
            <circle cx="64" cy="31" r="3.4" fill="{CYAN}" class="beacon-delay"/><circle cx="77" cy="31" r="3.4" fill="{CYAN}" fill-opacity="0.65"/><circle cx="90" cy="31" r="3.4" fill="{CYAN}" fill-opacity="0.3"/>
            <circle cx="64" cy="44" r="3.4" fill="{EMERALD}" class="beacon"/><circle cx="77" cy="44" r="3.4" fill="{EMERALD}" fill-opacity="0.5"/>
          </g>
        </svg>
        """
    ),
    "decision_studio": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 304 108" width="304" height="108" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Animated break-even curve and moving sensitivity lever controls">
          {_SVG_ANIM_CSS}
          <rect x="1.5" y="1.5" width="301" height="105" rx="11" fill="{BG_DEEP}" stroke="{GOLD}" stroke-opacity="0.4" stroke-width="1.2"/>
          <path d="M22 18V78H140" stroke="{INK_LIGHT}" stroke-opacity="0.7" stroke-width="1.35" stroke-linecap="round"/>
          <path d="M22 48H136" stroke="{CORAL}" stroke-width="1.4" class="route-slow"/>
          <path d="M24 73L132 21" stroke="{EMERALD}" stroke-width="1.9" stroke-linecap="round"/>
          <path d="M76 48L132 21V48H76Z" fill="{EMERALD}" fill-opacity="0.22" class="beacon"/>
          <circle cx="76" cy="48" r="4.5" fill="{GOLD}" stroke="{INK_LIGHT}" stroke-width="1.2" class="beacon"/>
          <text x="112" y="17" fill="{EMERALD}" font-family="{MONO_FONT}" font-size="6.8" font-weight="700">+PROFIT ZONE</text>
          <text x="78" y="92" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7.1">BEP: 38.8–50.1 ORD/N</text>
          <g transform="translate(158, 18)">
            <path d="M12 10V26M8 14L12 10L16 14" stroke="{EMERALD}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" class="float"/>
            <text x="23" y="21" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="6.8">FEE / AOV</text>
            <path d="M12 34V50M8 46L12 50L16 46" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" class="float-delay"/>
            <text x="23" y="45" fill="{GOLD}" font-family="{MONO_FONT}" font-size="6.8">STORES / COST</text>
            <path d="M68 15H124M68 35H124M68 55H124" stroke="{BORDER}" stroke-width="1.8" stroke-linecap="round"/>
            <circle cx="88" cy="15" r="4.2" fill="{BG_TILE}" stroke="{VIOLET}" stroke-width="1.6" class="slide-a"/>
            <circle cx="110" cy="35" r="4.2" fill="{BG_TILE}" stroke="{GOLD}" stroke-width="1.6" class="slide-b"/>
            <circle cx="96" cy="55" r="4.2" fill="{BG_TILE}" stroke="{CYAN}" stroke-width="1.6" class="slide-a"/>
            <text x="66" y="72" text-anchor="middle" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="6.7">SENSITIVITY LEVERS</text>
          </g>
        </svg>
        """
    ),
    "cfo_briefing": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 304 108" width="304" height="108" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Animated financial ledger dossier, magnifying lens, and audited verification flow">
          {_SVG_ANIM_CSS}
          <rect x="1.5" y="1.5" width="301" height="105" rx="11" fill="{BG_DEEP}" stroke="{CYAN}" stroke-opacity="0.4" stroke-width="1.2"/>
          <rect x="26" y="19" width="68" height="72" rx="4" fill="{BG_TILE}" stroke="{BORDER}" stroke-width="1"/>
          <rect x="18" y="13" width="68" height="72" rx="4" fill="{BG_PANEL}" stroke="{INK_LIGHT}" stroke-width="1.3"/>
          <path d="M15 24H21M15 36H21M15 48H21M15 60H21M15 72H21" stroke="{GOLD}" stroke-width="1.35" stroke-linecap="round"/>
          <path d="M28 26H68M28 35H76M28 44H58" stroke="{TEXT_MUTED}" stroke-width="1.25" stroke-linecap="round"/>
          <rect x="28" y="51" width="46" height="10" rx="2" fill="{CORAL}" fill-opacity="0.18" stroke="{CORAL}" stroke-width="1"/>
          <text x="51" y="58.5" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="6.8" font-weight="700">-₹24.36/ORD</text>
          <path d="M28 70H64" stroke="{BORDER}" stroke-width="1.2" stroke-linecap="round"/>
          <g transform="translate(76, 35)">
            <g class="float">
              <circle cx="20" cy="20" r="14" fill="{BG_TILE}" fill-opacity="0.94" stroke="{GOLD}" stroke-width="1.8"/>
              <path d="M14 20L18.5 24.5L26.5 16" stroke="{EMERALD}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="beacon"/>
              <path d="M30.5 30.5L40 40" stroke="{GOLD}" stroke-width="2.5" stroke-linecap="round"/>
            </g>
          </g>
          <g transform="translate(142, 20)">
            <rect x="4" y="8" width="48" height="20" rx="4" fill="{BG_PANEL}" stroke="{VIOLET}" stroke-width="1.3"/>
            <text x="28" y="20.5" text-anchor="middle" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="7" font-weight="700">QUERY</text>
            <path d="M52 18H72" stroke="{CYAN}" stroke-width="1.5" stroke-linecap="round" class="route"/>
            <path d="M68 14.5L72 18L68 21.5" stroke="{CYAN}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
            <rect x="74" y="8" width="64" height="20" rx="4" fill="{BG_PANEL}" stroke="{EMERALD}" stroke-width="1.3"/>
            <text x="106" y="20.5" text-anchor="middle" fill="{EMERALD}" font-family="{MONO_FONT}" font-size="7" font-weight="700" class="beacon">VERIFIED ✓</text>
            <path d="M12 44H132" stroke="{GOLD}" stroke-opacity="0.55" stroke-width="1.15" class="route-slow"/>
            <text x="72" y="59" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="8" font-weight="700">AUDIT TRAIL</text>
            <text x="72" y="69" text-anchor="middle" fill="{EMERALD}" font-family="{MONO_FONT}" font-size="6.8">100% FIGURE MATCH</text>
          </g>
        </svg>
        """
    ),
    "data_methodology": _compact(
        f"""
        <svg class="no-hero-svg" viewBox="0 0 304 108" width="304" height="108" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Animated database table, UTC to IST clock alignment, and validated analytical dataset">
          {_SVG_ANIM_CSS}
          <rect x="1.5" y="1.5" width="301" height="105" rx="11" fill="{BG_DEEP}" stroke="{EMERALD}" stroke-opacity="0.38" stroke-width="1.2"/>
          <g transform="translate(18, 19)">
            <ellipse cx="20" cy="11" rx="18" ry="6" fill="{BG_TILE}" stroke="{CYAN}" stroke-width="1.3"/>
            <path d="M2 11V48C2 51.3 10 54 20 54C30 54 38 51.3 38 48V11" stroke="{CYAN}" stroke-width="1.3"/>
            <path d="M2 23C2 26.3 10 29 20 29C30 29 38 26.3 38 23" stroke="{TEXT_MUTED}" stroke-width="1.1" class="beacon"/>
            <path d="M2 36C2 39.3 10 42 20 42C30 42 38 39.3 38 36" stroke="{TEXT_MUTED}" stroke-width="1.1" class="beacon-delay"/>
            <text x="20" y="68" text-anchor="middle" fill="{CYAN}" font-family="{MONO_FONT}" font-size="7.1">340.2K RAW</text>
          </g>
          <path d="M64 46H88" stroke="{VIOLET}" stroke-width="1.6" stroke-linecap="round" class="route"/>
          <path d="M84 42L88 46L84 50" stroke="{VIOLET}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
          <text x="76" y="37" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="6.1">-3,702</text>
          <g transform="translate(94, 21)">
            <circle cx="24" cy="24" r="20" fill="{BG_PANEL}" stroke="{GOLD}" stroke-width="1.5"/>
            <circle cx="24" cy="24" r="15" stroke="{GOLD}" stroke-opacity="0.28" stroke-width="1.2" class="beacon"/>
            <path d="M24 24V12M24 24L33 29" stroke="{INK_LIGHT}" stroke-width="1.5" stroke-linecap="round"/>
            <path d="M12 7L17 12M36 7L31 12" stroke="{GOLD}" stroke-width="1.3" stroke-linecap="round"/>
            <text x="24" y="57" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7" font-weight="700">+05:30 IST</text>
            <text x="24" y="67" text-anchor="middle" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="6">102.2K UTC</text>
          </g>
          <path d="M148 46H172" stroke="{VIOLET}" stroke-width="1.6" stroke-linecap="round" class="route"/>
          <path d="M168 42L172 46L168 50" stroke="{VIOLET}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
          <g transform="translate(180, 17)">
            <rect x="0" y="4" width="96" height="54" rx="5" fill="{BG_PANEL}" stroke="{EMERALD}" stroke-width="1.35"/>
            <path d="M0 17H96M32 4V58M64 4V58M0 31H96M0 45H96" stroke="{BORDER}" stroke-width="1"/>
            <rect x="6" y="8" width="20" height="5" rx="1.5" fill="{GOLD}" fill-opacity="0.55" class="beacon"/>
            <rect x="38" y="8" width="20" height="5" rx="1.5" fill="{VIOLET}" fill-opacity="0.55" class="beacon-delay"/>
            <g class="float">
              <circle cx="88" cy="48" r="12" fill="{EMERALD}" stroke="{INK_LIGHT}" stroke-width="1.35"/>
              <path d="M82.5 48L86.5 52L94 44.5" stroke="{BG_DEEP}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </g>
            <text x="40" y="72" text-anchor="middle" fill="{EMERALD}" font-family="{MONO_FONT}" font-size="7.4" font-weight="700">316,981 CLEAN</text>
          </g>
        </svg>
        """
    ),
}


CALLOUT_DOODLES: dict[str, str] = {
    "executive_callout": _compact(
        f"""
        <svg viewBox="0 0 92 74" width="92" height="74" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          {_SVG_ANIM_CSS}
          <ellipse cx="46" cy="27" rx="35" ry="17" stroke="{GOLD}" stroke-width="1.4" class="route-slow" transform="rotate(-5 46 27)"/>
          <g class="float">
            <path d="M22 30L35 21L46 27L62 15" stroke="{CYAN}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M56 15H62V21" stroke="{CYAN}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>
          </g>
          <path d="M16 51H76" stroke="{BORDER}" stroke-width="1.1"/>
          <text x="46" y="64" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7.4" font-weight="700">RESTRUCTURE</text>
        </svg>
        """
    ),
    "margin_bridge": _compact(
        f"""
        <svg viewBox="0 0 92 74" width="92" height="74" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          {_SVG_ANIM_CSS}
          <path d="M10 40H82" stroke="{TEXT_MUTED}" stroke-width="1.2"/>
          <rect x="14" y="16" width="16" height="24" rx="2" fill="{EMERALD}" fill-opacity="0.85" stroke="{INK_LIGHT}" stroke-opacity="0.6" class="float"/>
          <rect x="36" y="40" width="16" height="22" rx="2" fill="{CORAL}" fill-opacity="0.85" stroke="{INK_LIGHT}" stroke-opacity="0.6" class="float-delay"/>
          <rect x="58" y="28" width="16" height="12" rx="2" fill="{GOLD}" fill-opacity="0.8" stroke="{INK_LIGHT}" stroke-opacity="0.6"/>
          <path d="M14 10C32 3 56 5 72 16" stroke="{GOLD}" stroke-width="1.25" class="route-slow"/>
          <text x="22" y="13" text-anchor="middle" fill="{EMERALD}" font-family="{MONO_FONT}" font-size="6.4">+VAR</text>
          <text x="66" y="64" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="6.5">₹70.2 FIX</text>
        </svg>
        """
    ),
    "city_network": _compact(
        f"""
        <svg viewBox="0 0 92 74" width="92" height="74" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          {_SVG_ANIM_CSS}
          <path d="M16 51C30 22 60 16 74 37" stroke="{CYAN}" stroke-width="1.6" stroke-linecap="round" class="route"/>
          <circle cx="16" cy="51" r="6" fill="{EMERALD}" stroke="{INK_LIGHT}" stroke-width="1.2" class="beacon"/>
          <circle cx="46" cy="25" r="4.5" fill="{GOLD}" stroke="{INK_LIGHT}" stroke-width="1.2" class="beacon-delay"/>
          <circle cx="74" cy="37" r="6" fill="{CORAL}" stroke="{INK_LIGHT}" stroke-width="1.2" class="beacon"/>
          <text x="16" y="65" text-anchor="middle" fill="{EMERALD}" font-family="{MONO_FONT}" font-size="6.5">45/N</text>
          <text x="74" y="65" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="6.5">23/N</text>
        </svg>
        """
    ),
    "rct_split": _compact(
        f"""
        <svg viewBox="0 0 92 74" width="92" height="74" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          {_SVG_ANIM_CSS}
          <path d="M18 49H74M46 16V49" stroke="{TEXT_MUTED}" stroke-width="1.3" stroke-linecap="round"/>
          <g class="float">
            <path d="M22 25L70 19" stroke="{GOLD}" stroke-width="1.7" stroke-linecap="round"/>
            <path d="M22 25L17 38H27L22 25Z" fill="{EMERALD}" fill-opacity="0.85"/>
            <path d="M70 19L65 32H75L70 19Z" fill="{CORAL}" fill-opacity="0.85"/>
          </g>
          <text x="46" y="63" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7.3" font-weight="700">VOL ≠ ROI</text>
        </svg>
        """
    ),
    "repeat_loop": _compact(
        f"""
        <svg viewBox="0 0 92 74" width="92" height="74" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          {_SVG_ANIM_CSS}
          <path d="M27 31A17 17 0 1 1 59 38" stroke="{VIOLET}" stroke-width="1.8" stroke-linecap="round" class="route"/>
          <path d="M54 32L60 39L66 33" stroke="{VIOLET}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" class="beacon"/>
          <text x="43" y="34" text-anchor="middle" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="8.6" font-weight="700">85.7%</text>
          <path d="M18 53H74" stroke="{CORAL}" stroke-width="1.1" class="route-slow"/>
          <text x="46" y="65" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="6.8">NO DAY HALO</text>
        </svg>
        """
    ),
    "breakeven_sketch": _compact(
        f"""
        <svg viewBox="0 0 92 74" width="92" height="74" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          {_SVG_ANIM_CSS}
          <path d="M14 14V51H78" stroke="{TEXT_MUTED}" stroke-width="1.35"/>
          <path d="M14 34H74" stroke="{CORAL}" stroke-width="1.35" class="route-slow"/>
          <path d="M16 49L72 17" stroke="{EMERALD}" stroke-width="1.9" stroke-linecap="round"/>
          <circle cx="43" cy="34" r="4.2" fill="{GOLD}" stroke="{INK_LIGHT}" stroke-width="1" class="beacon"/>
          <text x="46" y="64" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7">SIMULATION</text>
        </svg>
        """
    ),
    "grounding_seal": _compact(
        f"""
        <svg viewBox="0 0 92 74" width="92" height="74" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          {_SVG_ANIM_CSS}
          <g class="float">
            <circle cx="38" cy="30" r="17" fill="{BG_TILE}" stroke="{GOLD}" stroke-width="1.7"/>
            <path d="M30 30L35.5 35.5L47 24" stroke="{EMERALD}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" class="beacon"/>
            <path d="M51 43L64 56" stroke="{GOLD}" stroke-width="2.5" stroke-linecap="round"/>
          </g>
          <text x="46" y="66" text-anchor="middle" fill="{CYAN}" font-family="{MONO_FONT}" font-size="6.9" font-weight="700">100% AUDITED</text>
        </svg>
        """
    ),
    "refund_shift": _compact(
        f"""
        <svg viewBox="0 0 92 74" width="92" height="74" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">
          {_SVG_ANIM_CSS}
          <circle cx="22" cy="34" r="11" fill="{BG_TILE}" stroke="{CYAN}" stroke-width="1.45" class="beacon"/>
          <circle cx="70" cy="34" r="11" fill="{BG_TILE}" stroke="{CORAL}" stroke-width="1.45" class="beacon-delay"/>
          <path d="M32 23C42 13 50 13 60 23" stroke="{GOLD}" stroke-width="1.5" stroke-linecap="round" class="route"/>
          <path d="M36 22L31 24L33 19" stroke="{GOLD}" stroke-width="1.5" stroke-linecap="round"/>
          <text x="46" y="13" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7.6" font-weight="700">+6.0h</text>
          <text x="22" y="57" text-anchor="middle" fill="{CYAN}" font-family="{MONO_FONT}" font-size="6.4">PARENT</text>
          <text x="70" y="57" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="6.4">-R LINK</text>
        </svg>
        """
    ),
}


SECTION_MARKS: dict[str, str] = {
    "timeline": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M3 16L8 11L12 13.5L19 5.5" stroke="{GOLD}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M15 5.5H19V9.5" stroke="{GOLD}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    ),
    "city": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M3 18V11H7V18M7 18V6H12V18M12 18V9H17V18" stroke="{CYAN}" stroke-width="1.5" stroke-linejoin="round"/><rect x="8.8" y="8.5" width="1.6" height="1.6" fill="{GOLD}"/><rect x="13.8" y="11.5" width="1.6" height="1.6" fill="{VIOLET}"/></svg>'
    ),
    "ledger": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><rect x="4" y="3" width="14" height="16" rx="2" stroke="{INK_LIGHT}" stroke-width="1.4"/><path d="M7 7.5H15M7 11H13M7 14.5H11" stroke="{GOLD}" stroke-width="1.5" stroke-linecap="round"/></svg>'
    ),
    "store": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><rect x="4" y="8" width="14" height="10" rx="1.5" stroke="{INK_LIGHT}" stroke-width="1.4"/><path d="M3 8L5.5 4H16.5L19 8Z" stroke="{GOLD}" stroke-width="1.4" stroke-linejoin="round"/><rect x="9" y="12" width="4" height="6" stroke="{CYAN}" stroke-width="1.35"/></svg>'
    ),
    "network": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="5" cy="15" r="2.3" stroke="{EMERALD}" stroke-width="1.5"/><circle cx="11" cy="5.5" r="2.3" stroke="{GOLD}" stroke-width="1.5"/><circle cx="17" cy="15" r="2.3" stroke="{CORAL}" stroke-width="1.5"/><path d="M6.6 13L9.8 7.5M12.2 7.5L15.4 13" stroke="{CYAN}" stroke-width="1.3" stroke-dasharray="2 1.5"/></svg>'
    ),
    "clock": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="11" cy="11" r="7.5" stroke="{GOLD}" stroke-width="1.5"/><path d="M11 6.5V11L14.5 13" stroke="{INK_LIGHT}" stroke-width="1.5" stroke-linecap="round"/></svg>'
    ),
    "split": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M3 11H9L16 5.5M9 11L16 16.5" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round"/><circle cx="17" cy="5.5" r="2" fill="{VIOLET}"/><circle cx="17" cy="16.5" r="2" fill="{CYAN}"/></svg>'
    ),
    "balance": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M4 18H18M11 4V18M5 8H17" stroke="{INK_LIGHT}" stroke-width="1.4" stroke-linecap="round"/><circle cx="5" cy="11" r="2" stroke="{EMERALD}" stroke-width="1.4"/><circle cx="17" cy="11" r="2" stroke="{GOLD}" stroke-width="1.4"/></svg>'
    ),
    "basket": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M4 9H18L16 17H6L4 9Z" stroke="{INK_LIGHT}" stroke-width="1.4" stroke-linejoin="round"/><path d="M8 9L10.5 4.5M14 9L11.5 4.5" stroke="{GOLD}" stroke-width="1.4" stroke-linecap="round"/></svg>'
    ),
    "loop": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M4.5 11A6.5 6.5 0 1 1 16 14.5" stroke="{VIOLET}" stroke-width="1.7" stroke-linecap="round"/><path d="M14 12L16.5 15L19 12.5" stroke="{VIOLET}" stroke-width="1.7" stroke-linecap="round"/></svg>'
    ),
    "sliders": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M3 7H19M3 15H19" stroke="{TEXT_MUTED}" stroke-width="1.4" stroke-linecap="round"/><circle cx="8" cy="7" r="2.3" fill="{BG_DEEP}" stroke="{GOLD}" stroke-width="1.5"/><circle cx="14" cy="15" r="2.3" fill="{BG_DEEP}" stroke="{CYAN}" stroke-width="1.5"/></svg>'
    ),
    "breakeven": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M4 11H18" stroke="{CORAL}" stroke-width="1.35" stroke-dasharray="2.5 2"/><path d="M4 17L18 5" stroke="{EMERALD}" stroke-width="1.6" stroke-linecap="round"/><circle cx="11" cy="11" r="2" fill="{GOLD}"/></svg>'
    ),
    "funnel": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M3 5H19L13 12V17L9 15.5V12L3 5Z" stroke="{CYAN}" stroke-width="1.45" stroke-linejoin="round"/></svg>'
    ),
    "audit": _compact(
        f'<svg viewBox="0 0 22 22" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="11" cy="11" r="7.5" stroke="{EMERALD}" stroke-width="1.5"/><path d="M7.5 11L10 13.5L15 8.5" stroke="{GOLD}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    ),
}


STORY_PANELS: dict[str, str] = {
    "executive_story": _compact(
        f"""
        <svg class="no-story-svg" viewBox="0 0 760 116" width="760" height="116" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Animated three-step story of midnight delivery economics">
          {_SVG_ANIM_CSS}
          <rect x="1" y="1" width="758" height="114" rx="10" fill="{BG_DEEP}" stroke="{BORDER}"/>
          <g transform="translate(18, 12)">
            <rect x="0" y="0" width="212" height="90" rx="8" fill="{BG_PANEL}" stroke="{EMERALD}" stroke-opacity="0.55"/>
            <g class="float">
              <path d="M18 32H44L40 52H22L18 32Z" fill="{BG_TILE}" stroke="{INK_LIGHT}" stroke-width="1.3" stroke-linejoin="round"/>
              <path d="M24 32L29 22M38 32L33 22" stroke="{GOLD}" stroke-width="1.35" stroke-linecap="round"/>
            </g>
            <text x="58" y="29" fill="{CYAN}" font-family="{MONO_FONT}" font-size="8.2" font-weight="600">STEP 1 • BASKET MARGIN</text>
            <text x="58" y="48" fill="{EMERALD}" font-family="{MONO_FONT}" font-size="13" font-weight="700">+₹45.87 / ord</text>
            <text x="58" y="65" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="7.8">Variable economics work</text>
            <text x="58" y="77" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="7.4">(+₹59.13 when ₹25 fee paid)</text>
          </g>
          <path d="M238 57H264" stroke="{CYAN}" stroke-width="1.6" stroke-linecap="round" class="route"/>
          <path d="M259 52L264 57L259 62" stroke="{CYAN}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
          <g transform="translate(274, 12)">
            <rect x="0" y="0" width="212" height="90" rx="8" fill="{BG_PANEL}" stroke="{GOLD}" stroke-opacity="0.55"/>
            <g class="beacon">
              <rect x="16" y="32" width="28" height="22" rx="2" fill="{BG_TILE}" stroke="{GOLD}" stroke-width="1.2"/>
              <path d="M14 32L19 25H41L46 32Z" fill="{BG_DEEP}" stroke="{GOLD}" stroke-width="1.1"/>
            </g>
            <text x="56" y="29" fill="{GOLD}" font-family="{MONO_FONT}" font-size="8.2" font-weight="600">STEP 2 • FIXED RENT DRAG</text>
            <text x="56" y="48" fill="{CORAL}" font-family="{MONO_FONT}" font-size="13" font-weight="700">-₹70.23 / ord</text>
            <text x="56" y="65" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="7.8">₹2,300/night across 16 hubs</text>
            <text x="56" y="77" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="7.4">Tier-2 stores average 23/night</text>
          </g>
          <path d="M494 57H520" stroke="{CYAN}" stroke-width="1.6" stroke-linecap="round" class="route"/>
          <path d="M515 52L520 57L515 62" stroke="{CYAN}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
          <g transform="translate(530, 12)">
            <rect x="0" y="0" width="212" height="90" rx="8" fill="{BG_PANEL}" stroke="{VIOLET}" stroke-opacity="0.65"/>
            <path d="M18 39L30 29L40 37M18 51L30 41L40 49" stroke="{CORAL}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" class="float-delay"/>
            <text x="52" y="29" fill="{VIOLET}" font-family="{MONO_FONT}" font-size="8.2" font-weight="600">STEP 3 • NET OUTCOME</text>
            <text x="52" y="48" fill="{CORAL}" font-family="{MONO_FONT}" font-size="13" font-weight="700">-₹24.36 / ord</text>
            <text x="52" y="65" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="7.8">Free delivery cut margin -₹261K</text>
            <text x="52" y="77" fill="{EMERALD}" font-family="{MONO_FONT}" font-size="7.4" font-weight="700">Fix: End waiver + consolidate</text>
          </g>
        </svg>
        """
    ),
    "unit_story": _compact(
        f"""
        <svg class="no-story-svg" viewBox="0 0 760 112" width="760" height="112" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Animated scale illustration showing fixed ₹2,300 dark store cost diluted by order volume">
          {_SVG_ANIM_CSS}
          <rect x="1" y="1" width="758" height="110" rx="10" fill="{BG_DEEP}" stroke="{BORDER}"/>
          <g transform="translate(22, 16)">
            <text x="0" y="16" fill="{GOLD}" font-family="{MONO_FONT}" font-size="9" font-weight="700">WHY STORE UTILIZATION DECIDES PROFITABILITY</text>
            <rect x="0" y="28" width="215" height="46" rx="7" fill="{BG_PANEL}" stroke="{CORAL}" stroke-opacity="0.55"/>
            <text x="14" y="47" fill="{CORAL}" font-family="{MONO_FONT}" font-size="10.5" font-weight="700">22.6 ord/night (Hyderabad)</text>
            <text x="14" y="63" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="8.2">Fixed overhead = ₹101.80 / order</text>
            <path d="M225 51H255" stroke="{CYAN}" stroke-width="1.5" stroke-linecap="round" class="route"/>
            <path d="M250 47L255 51L250 55" stroke="{CYAN}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
            <rect x="265" y="28" width="215" height="46" rx="7" fill="{BG_PANEL}" stroke="{CYAN}" stroke-opacity="0.55"/>
            <text x="279" y="47" fill="{CYAN}" font-family="{MONO_FONT}" font-size="10.5" font-weight="700">45.0 ord/night (Bengaluru)</text>
            <text x="279" y="63" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="8.2">Fixed overhead cuts nearly 2× to ₹51.16</text>
            <path d="M490 51H520" stroke="{CYAN}" stroke-width="1.5" stroke-linecap="round" class="route"/>
            <path d="M515 47L520 51L515 55" stroke="{CYAN}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
            <rect x="530" y="28" width="186" height="46" rx="7" fill="{BG_TILE}" stroke="{EMERALD}" stroke-width="1.25" class="beacon"/>
            <text x="544" y="47" fill="{EMERALD}" font-family="{MONO_FONT}" font-size="10.5" font-weight="700">Paid ₹25 BEP: 38.8</text>
            <text x="544" y="63" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="8.2">BEN &amp; MUM clear break-even</text>
          </g>
        </svg>
        """
    ),
    "data_story": _compact(
        f"""
        <svg class="no-story-svg" viewBox="0 0 760 112" width="760" height="112" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Animated end-to-end data audit pipeline from 340,249 raw CSV rows to 316,981 validated delivered orders">
          {_SVG_ANIM_CSS}
          <rect x="1" y="1" width="758" height="110" rx="10" fill="{BG_DEEP}" stroke="{BORDER}"/>
          <g transform="translate(20, 20)">
            <rect x="0" y="12" width="124" height="54" rx="7" fill="{BG_PANEL}" stroke="{CYAN}"/>
            <text x="62" y="34" text-anchor="middle" fill="{CYAN}" font-family="{MONO_FONT}" font-size="11" font-weight="700">340,249</text>
            <text x="62" y="50" text-anchor="middle" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="7.5">Raw Order Rows</text>
            <path d="M132 39H154" stroke="{VIOLET}" stroke-width="1.5" stroke-linecap="round" class="route"/><path d="M150 35L154 39L150 43" stroke="{VIOLET}" stroke-width="1.5" stroke-linecap="round"/>
            <rect x="162" y="12" width="126" height="54" rx="7" fill="{BG_PANEL}" stroke="{GOLD}"/>
            <text x="225" y="34" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="10.5" font-weight="700">102,224 UTC</text>
            <text x="225" y="50" text-anchor="middle" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="7.5">Legacy POS +05:30 IST</text>
            <path d="M296 39H318" stroke="{VIOLET}" stroke-width="1.5" stroke-linecap="round" class="route"/><path d="M314 35L318 39L314 43" stroke="{VIOLET}" stroke-width="1.5" stroke-linecap="round"/>
            <rect x="326" y="12" width="126" height="54" rx="7" fill="{BG_PANEL}" stroke="{CORAL}"/>
            <text x="389" y="34" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="10.5" font-weight="700">-3,702 Dupes</text>
            <text x="389" y="50" text-anchor="middle" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="7.5">0 True Financial Conflicts</text>
            <path d="M460 39H482" stroke="{VIOLET}" stroke-width="1.5" stroke-linecap="round" class="route"/><path d="M478 35L482 39L478 43" stroke="{VIOLET}" stroke-width="1.5" stroke-linecap="round"/>
            <rect x="490" y="12" width="120" height="54" rx="7" fill="{BG_PANEL}" stroke="{VIOLET}"/>
            <text x="550" y="34" text-anchor="middle" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="10.5" font-weight="700">10,005 (-R)</text>
            <text x="550" y="50" text-anchor="middle" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="7.5">Parent-Linked +6h Fix</text>
            <path d="M618 39H638" stroke="{EMERALD}" stroke-width="1.5" stroke-linecap="round" class="route"/><path d="M634 35L638 39L634 43" stroke="{EMERALD}" stroke-width="1.5" stroke-linecap="round"/>
            <rect x="644" y="12" width="76" height="54" rx="7" fill="{EMERALD}" fill-opacity="0.18" stroke="{EMERALD}" stroke-width="1.3" class="beacon"/>
            <text x="682" y="34" text-anchor="middle" fill="{EMERALD}" font-family="{MONO_FONT}" font-size="10.2" font-weight="700">316,981</text>
            <text x="682" y="50" text-anchor="middle" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="7">Clean Final</text>
          </g>
        </svg>
        """
    ),
    "city_story": _compact(
        f"""
        <svg class="no-story-svg" viewBox="0 0 760 112" width="760" height="112" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Animated comparison between high-density Tier 1 hubs and low-density Tier 2 stores">
          {_SVG_ANIM_CSS}
          <rect x="1" y="1" width="758" height="110" rx="10" fill="{BG_DEEP}" stroke="{BORDER}"/>
          <g transform="translate(22, 14)">
            <rect x="0" y="0" width="334" height="82" rx="8" fill="{BG_PANEL}" stroke="{EMERALD}" stroke-opacity="0.55"/>
            <path d="M18 58V39H28V58M31 58V33H43V58M46 58V43H56V58" fill="{BG_TILE}" stroke="{CYAN}" stroke-width="1.2"/>
            <text x="16" y="21" fill="{EMERALD}" font-family="{MONO_FONT}" font-size="8.6" font-weight="700">TIER 1 HUBS: BENGALURU &amp; MUMBAI</text>
            <text x="72" y="42" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="10.5" font-weight="700">45.0 &amp; 40.1 orders / store-night</text>
            <text x="72" y="58" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="8">Clear 38.8 paid-fee break-even immediately after ending waiver</text>
            <text x="72" y="72" fill="{CYAN}" font-family="{MONO_FONT}" font-size="7.4">Combined 64.9% of all night orders (19,043 of 29,343)</text>
          </g>
          <path d="M366 55H394" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round" class="route"/><path d="M388 50L394 55L388 60" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round"/>
          <g transform="translate(404, 14)">
            <rect x="0" y="0" width="334" height="82" rx="8" fill="{BG_PANEL}" stroke="{CORAL}" stroke-opacity="0.55"/>
            <path d="M18 58V45H28V58M34 58V45H44V58" fill="{BG_TILE}" stroke="{CORAL}" stroke-width="1.2" class="beacon"/>
            <text x="16" y="21" fill="{CORAL}" font-family="{MONO_FONT}" font-size="8.6" font-weight="700">TIER 2 HUBS: GURUGRAM &amp; HYDERABAD</text>
            <text x="60" y="42" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="10.5" font-weight="700">23.4 &amp; 22.6 orders / store-night</text>
            <text x="60" y="58" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="8">Carry ₹98–₹102 fixed store cost per order across 4 hubs/city</text>
            <text x="60" y="72" fill="{GOLD}" font-family="{MONO_FONT}" font-size="7.4" font-weight="700">Action: Consolidate 4 → 2 hubs or pause low-density zones</text>
          </g>
        </svg>
        """
    ),
    "experiment_story": _compact(
        f"""
        <svg class="no-story-svg" viewBox="0 0 760 112" width="760" height="112" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Animated experiment mechanism diagram">
          {_SVG_ANIM_CSS}
          <rect x="1" y="1" width="758" height="110" rx="10" fill="{BG_DEEP}" stroke="{BORDER}"/>
          <g transform="translate(20, 14)">
            <rect x="0" y="4" width="214" height="76" rx="7" fill="{BG_PANEL}" stroke="{CYAN}" stroke-opacity="0.5"/>
            <text x="14" y="24" fill="{CYAN}" font-family="{MONO_FONT}" font-size="8" font-weight="600">BUYER CONVERSION</text>
            <text x="14" y="44" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="12" font-weight="700">21.5% vs 21.2%</text>
            <text x="14" y="62" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="7.8">Statistically flat (p = 0.376)</text>
            <path d="M222 42H250" stroke="{GOLD}" stroke-width="1.5" stroke-linecap="round" class="route"/><path d="M245 38L250 42L245 46" stroke="{GOLD}" stroke-width="1.5" stroke-linecap="round"/>
            <rect x="258" y="4" width="218" height="76" rx="7" fill="{BG_PANEL}" stroke="{GOLD}" stroke-opacity="0.5"/>
            <text x="272" y="24" fill="{GOLD}" font-family="{MONO_FONT}" font-size="8" font-weight="600">WAIVED FEES GIVEN AWAY</text>
            <text x="272" y="44" fill="{CORAL}" font-family="{MONO_FONT}" font-size="12" font-weight="700">-₹393,850</text>
            <text x="272" y="62" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="7.8">₹25 waived on all 15,754 orders</text>
            <path d="M484 42H512" stroke="{CORAL}" stroke-width="1.5" stroke-linecap="round" class="route"/><path d="M507 38L512 42L507 46" stroke="{CORAL}" stroke-width="1.5" stroke-linecap="round"/>
            <rect x="520" y="4" width="200" height="76" rx="7" fill="{BG_TILE}" stroke="{CORAL}" class="beacon"/>
            <text x="534" y="24" fill="{VIOLET}" font-family="{MONO_FONT}" font-size="8" font-weight="600">NET EXPERIMENT MARGIN</text>
            <text x="534" y="44" fill="{CORAL}" font-family="{MONO_FONT}" font-size="12" font-weight="700">-₹261,130 ROI</text>
            <text x="534" y="62" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="7.8">p = 2.09e-15 (margin loss)</text>
          </g>
        </svg>
        """
    ),
    "customer_story": _compact(
        f"""
        <svg class="no-story-svg" viewBox="0 0 760 112" width="760" height="112" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Animated customer behavior summary">
          {_SVG_ANIM_CSS}
          <rect x="1" y="1" width="758" height="110" rx="10" fill="{BG_DEEP}" stroke="{BORDER}"/>
          <g transform="translate(20, 14)">
            <rect x="0" y="4" width="222" height="76" rx="7" fill="{BG_PANEL}" stroke="{VIOLET}" stroke-opacity="0.55" class="beacon"/>
            <text x="14" y="24" fill="{VIOLET}" font-family="{MONO_FONT}" font-size="8" font-weight="600">CONCENTRATED NICHE</text>
            <text x="14" y="44" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="11.5" font-weight="700">21.4% Try Night</text>
            <text x="14" y="62" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="7.8">85.7% repeat within that cohort</text>
            <rect x="242" y="4" width="226" height="76" rx="7" fill="{BG_PANEL}" stroke="{CORAL}" stroke-opacity="0.5" class="beacon-delay"/>
            <text x="256" y="24" fill="{GOLD}" font-family="{MONO_FONT}" font-size="8" font-weight="600">WEEKLY TREND (W9 → W16)</text>
            <text x="256" y="44" fill="{CORAL}" font-family="{MONO_FONT}" font-size="11.5" font-weight="700">-10.3% Fade</text>
            <text x="256" y="62" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="7.8">3,946 orders (W9) → 3,538 (W16)</text>
            <rect x="488" y="4" width="232" height="76" rx="7" fill="{BG_TILE}" stroke="{CYAN}" stroke-opacity="0.55"/>
            <text x="502" y="24" fill="{CYAN}" font-family="{MONO_FONT}" font-size="8" font-weight="600">DAYTIME ORDER COMPARISON</text>
            <text x="502" y="44" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="11.5" font-weight="700">3.44 vs 3.44</text>
            <text x="502" y="62" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="7.8">Zero cross-daypart lift (p = 0.275)</text>
          </g>
        </svg>
        """
    ),
}


EMPTY_DESK_ILLUSTRATION = _compact(
    f"""
    <svg class="no-vignette-svg" viewBox="0 0 560 134" width="560" height="134" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Animated analytical briefing workflow from cleaned ledger to audited executive figures">
      {_SVG_ANIM_CSS}
      <rect x="1.5" y="1.5" width="557" height="131" rx="12" fill="{BG_DEEP}" stroke="{VIOLET}" stroke-opacity="0.38" stroke-width="1.2"/>
      <g transform="translate(26, 18)">
        <rect x="0" y="0" width="136" height="96" rx="7" fill="{BG_PANEL}" stroke="{CYAN}" stroke-width="1.25"/>
        <path d="M68 0V96" stroke="{GOLD}" stroke-opacity="0.45" stroke-width="1.2" class="route-slow"/>
        <path d="M12 18H56M12 28H52M12 38H58M12 48H48" stroke="{TEXT_MUTED}" stroke-width="1.2" stroke-linecap="round"/>
        <rect x="12" y="58" width="44" height="24" rx="3" fill="{BG_DEEP}" stroke="{CORAL}" stroke-width="1"/>
        <text x="34" y="73" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="8" font-weight="700">-₹24.36</text>
        <path d="M80 22H124M80 32H118" stroke="{TEXT_MUTED}" stroke-width="1.2" stroke-linecap="round"/>
        <rect x="80" y="42" width="14" height="28" rx="2" fill="{EMERALD}" fill-opacity="0.8" class="float"/>
        <rect x="100" y="54" width="14" height="16" rx="2" fill="{CYAN}" fill-opacity="0.8" class="float-delay"/>
        <path d="M78 78H126" stroke="{GOLD}" stroke-width="1.2"/>
        <text x="103" y="88" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="6.4">UNIT LEDGER</text>
      </g>
      <path d="M174 66H206" stroke="{CYAN}" stroke-width="1.6" stroke-linecap="round" class="route"/><path d="M201 61L206 66L201 71" stroke="{CYAN}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
      <g transform="translate(216, 22)">
        <rect x="0" y="4" width="128" height="86" rx="8" fill="{BG_PANEL}" stroke="{VIOLET}" stroke-width="1.35"/>
        <text x="64" y="23" text-anchor="middle" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="8" font-weight="700">ANALYTICAL ENGINE</text>
        <text x="64" y="36" text-anchor="middle" fill="{CYAN}" font-family="{MONO_FONT}" font-size="6.6">Unit Margins • City Splits</text>
        <text x="64" y="47" text-anchor="middle" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="6.6">Experiment • Scenarios</text>
        <g class="beacon">
          <circle cx="64" cy="68" r="11" fill="{BG_DEEP}" stroke="{GOLD}" stroke-width="1.5"/>
          <path d="M59.5 68L63 71.5L69.5 64.5" stroke="{EMERALD}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
      </g>
      <path d="M354 66H386" stroke="{EMERALD}" stroke-width="1.6" stroke-linecap="round" class="route"/><path d="M381 61L386 66L381 71" stroke="{EMERALD}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
      <g transform="translate(396, 20)">
        <rect x="0" y="2" width="136" height="90" rx="8" fill="{BG_PANEL}" stroke="{GOLD}" stroke-width="1.35"/>
        <text x="68" y="22" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="8" font-weight="700">AUDITED BRIEFING</text>
        <path d="M16 32H120" stroke="{GOLD}" stroke-opacity="0.35" stroke-width="1" stroke-dasharray="2 2"/>
        <text x="68" y="47" text-anchor="middle" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="7.4">SQL-ALIGNED OUTPUTS</text>
        <text x="68" y="60" text-anchor="middle" fill="{EMERALD}" font-family="{MONO_FONT}" font-size="7.4" font-weight="700">ZERO INVENTED NUMBERS</text>
        <text x="68" y="76" text-anchor="middle" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="6.4">Explicit Scope Boundaries</text>
      </g>
    </svg>
    """
)


KPI_ICONS: dict[str, str] = {
    "orders": _compact(
        f'<svg viewBox="0 0 18 18" width="16" height="16" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M3 5.5L9 2.5L15 5.5V12.5L9 15.5L3 12.5V5.5Z" stroke="{CYAN}" stroke-width="1.4" stroke-linejoin="round"/><path d="M3 5.5L9 8.5L15 5.5M9 8.5V15.5" stroke="{CYAN}" stroke-width="1.2"/></svg>'
    ),
    "moon_share": _compact(
        f'<svg viewBox="0 0 18 18" width="16" height="16" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M11.5 3.2A5.8 5.8 0 1 0 14.8 11.8A4.6 4.6 0 1 1 11.5 3.2Z" stroke="{VIOLET}" stroke-width="1.4" fill="{VIOLET}" fill-opacity="0.22"/></svg>'
    ),
    "basket": _compact(
        f'<svg viewBox="0 0 18 18" width="16" height="16" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M3 7.5H15L13.5 14H4.5L3 7.5Z" stroke="{GOLD}" stroke-width="1.4" stroke-linejoin="round"/><path d="M6.5 7.5L8.5 3.5M11.5 7.5L9.5 3.5" stroke="{GOLD}" stroke-width="1.3" stroke-linecap="round"/></svg>'
    ),
    "margin": _compact(
        f'<svg viewBox="0 0 18 18" width="16" height="16" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="9" cy="9" r="6.5" stroke="{CORAL}" stroke-width="1.4"/><path d="M6.5 6.8H11.5M6.5 9H10.5M7 9L11 13" stroke="{GOLD}" stroke-width="1.3" stroke-linecap="round"/></svg>'
    ),
    "sla": _compact(
        f'<svg viewBox="0 0 18 18" width="16" height="16" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="9" cy="9" r="6.5" stroke="{EMERALD}" stroke-width="1.4"/><path d="M9 5.5V9L11.8 10.6" stroke="{INK_LIGHT}" stroke-width="1.4" stroke-linecap="round"/></svg>'
    ),
    "repeat": _compact(
        f'<svg viewBox="0 0 18 18" width="16" height="16" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M3.5 9A5.5 5.5 0 1 1 13.3 12" stroke="{VIOLET}" stroke-width="1.5" stroke-linecap="round"/><path d="M11.5 10L13.8 12.5L15.8 10.2" stroke="{CYAN}" stroke-width="1.5" stroke-linecap="round"/></svg>'
    ),
    "refund": _compact(
        f'<svg viewBox="0 0 18 18" width="16" height="16" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M13 6H6.5C4.6 6 3 7.5 3 9.4C3 11.3 4.6 12.8 6.5 12.8H12.5" stroke="{GOLD}" stroke-width="1.4" stroke-linecap="round"/><path d="M10.5 3.5L13.2 6L10.5 8.5" stroke="{CORAL}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    ),
    "experiment": _compact(
        f'<svg viewBox="0 0 18 18" width="16" height="16" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M2.5 9H7.5L13 4.5M7.5 9L13 13.5" stroke="{INK_LIGHT}" stroke-width="1.4" stroke-linecap="round"/><circle cx="14" cy="4.5" r="1.8" fill="{EMERALD}"/><circle cx="14" cy="13.5" r="1.8" fill="{CORAL}"/></svg>'
    ),
}


def build_animated_midnight_scene_svg(
    *,
    night_share_pct: float,
    var_cm_ord: float,
    fixed_per_ord: float,
    net_cm_ord: float,
    best_city: str,
    worst_city: str,
) -> str:
    """Build dynamic CSS-animated midnight panorama SVG synced to live filtered analytics."""
    net_col = EMERALD if net_cm_ord >= 0 else CORAL
    var_sign = "+" if var_cm_ord >= 0 else "-"
    net_sign = "+" if net_cm_ord >= 0 else "-"
    return _compact(
        f"""
        <svg class="no-stage-scene" viewBox="0 0 880 124" width="880" height="124" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Animated midnight delivery economy panorama from 00:00 to 04:00 IST">
          {_SVG_ANIM_CSS}
          <rect x="1" y="1" width="878" height="122" rx="12" fill="{BG_DEEP}" stroke="{VIOLET}" stroke-opacity="0.35" stroke-width="1.2"/>
          <!-- Ambient stars & crescent moon -->
          <circle cx="52" cy="18" r="1.4" fill="{GOLD}" class="st1"/>
          <circle cx="116" cy="24" r="1.1" fill="{CYAN}" class="st2"/>
          <circle cx="192" cy="15" r="1.3" fill="{GOLD}" class="st1"/>
          <circle cx="288" cy="21" r="1.1" fill="{VIOLET}" class="st2"/>
          <circle cx="445" cy="16" r="1.4" fill="{GOLD}" class="st1"/>
          <circle cx="592" cy="22" r="1.1" fill="{CYAN}" class="st2"/>
          <circle cx="718" cy="15" r="1.3" fill="{GOLD}" class="st1"/>
          <path d="M24 17A7.2 7.2 0 1 0 32.5 26A5.6 5.6 0 1 1 24 17Z" fill="{GOLD}"/>
          <!-- Horizon road & glowing delivery arc -->
          <path d="M16 98H864" stroke="{BORDER}" stroke-width="1.2"/>
          <path d="M196 98C270 52 385 48 475 88" stroke="{CYAN}" stroke-width="1.8" class="route"/>
          <path d="M475 88C550 56 640 58 708 86" stroke="{VIOLET}" stroke-width="1.6" class="route"/>
          <!-- Left dark store city skyline -->
          <path d="M20 98V58H38V98M38 98V42H58V98M58 98V64H74V98M74 98V34H96V98M96 98V52H116V98M116 98V66H136V98" fill="{BG_PANEL}" stroke="{CYAN}" stroke-opacity="0.72" stroke-width="1.2" stroke-linejoin="round"/>
          <rect x="44" y="49" width="3" height="3" fill="{GOLD}"/><rect x="50" y="57" width="3" height="3" fill="{GOLD}"/>
          <rect x="81" y="42" width="3" height="3" fill="{GOLD}"/><rect x="87" y="52" width="3" height="3" fill="{GOLD}"/>
          <rect x="81" y="66" width="3" height="3" fill="{GOLD}"/><rect x="102" y="61" width="3" height="3" fill="{CYAN}"/>
          <circle cx="85" cy="30" r="4" fill="{EMERALD}" class="beacon"/>
          <text x="78" y="114" text-anchor="middle" fill="{EMERALD}" font-family="{MONO_FONT}" font-size="8" font-weight="700">TOP HUB: {escape(best_city.upper())}</text>
          <!-- Animated 00:00-04:00 IST Midnight Window Clock -->
          <g transform="translate(154, 24)">
            <circle cx="28" cy="28" r="24" fill="{BG_PANEL}" stroke="{CYAN}" stroke-opacity="0.7" stroke-width="1.4"/>
            <path d="M28 4A24 24 0 0 1 48.8 40L28 28Z" fill="{GOLD}" fill-opacity="0.24" class="beacon"/>
            <path d="M28 4A24 24 0 0 1 48.8 40" stroke="{GOLD}" stroke-width="2.5" stroke-linecap="round"/>
            <path d="M28 28V11M28 28L42 36" stroke="{INK_LIGHT}" stroke-width="1.7" stroke-linecap="round"/>
            <circle cx="28" cy="28" r="2.5" fill="{GOLD}" class="beacon"/>
            <text x="28" y="90" text-anchor="middle" fill="{GOLD}" font-family="{MONO_FONT}" font-size="8" font-weight="700">00–04 IST ({night_share_pct:.1f}% SHARE)</text>
          </g>
          <!-- Animated Scooter Courier gliding along midnight route -->
          <g transform="translate(278, 56)">
            <g class="glide">
              <path d="M-14 22H-1M-18 27H-4" stroke="{CYAN}" stroke-width="1.4" stroke-linecap="round"/>
              <rect x="4" y="10" width="14" height="13" rx="2.5" fill="{VIOLET}" stroke="{INK_LIGHT}" stroke-width="1.1"/>
              <path d="M7.5 16.5H14.5" stroke="{GOLD}" stroke-width="1.3" stroke-linecap="round"/>
              <circle cx="24" cy="7.5" r="4.5" fill="{BG_TILE}" stroke="{INK_LIGHT}" stroke-width="1.2"/>
              <path d="M21 13L29 21L37 19" stroke="{INK_LIGHT}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M12 31H32L38 18H41.5" stroke="{CYAN}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
              <circle cx="13" cy="34" r="5.5" fill="{BG_DEEP}" stroke="{GOLD}" stroke-width="1.5"/>
              <circle cx="38" cy="34" r="5.5" fill="{BG_DEEP}" stroke="{GOLD}" stroke-width="1.5"/>
              <circle cx="43.5" cy="22" r="2" fill="{GOLD}" class="beacon"/>
            </g>
          </g>
          <!-- Mid-route Dark Store Economics Hub -->
          <g transform="translate(454, 42)">
            <rect x="0" y="18" width="44" height="34" rx="4" fill="{BG_PANEL}" stroke="{GOLD}" stroke-width="1.35"/>
            <path d="M-2 18L6 9H38L46 18Z" fill="{BG_TILE}" stroke="{GOLD}" stroke-width="1.2" stroke-linejoin="round"/>
            <rect x="16" y="32" width="12" height="20" fill="{BG_DEEP}" stroke="{CYAN}" stroke-width="1.1"/>
            <text x="22" y="70" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="8" font-weight="700">STORE FIXED: -₹{abs(fixed_per_ord):.1f}/ORD</text>
          </g>
          <!-- Right Destination Skyline (Tier-2 Contrast) -->
          <path d="M684 98V66H700V98M700 98V56H718V98M718 98V70H734V98" fill="{BG_PANEL}" stroke="{CORAL}" stroke-opacity="0.72" stroke-width="1.2" stroke-linejoin="round"/>
          <circle cx="709" cy="48" r="3.8" fill="{CORAL}" class="beacon"/>
          <text x="709" y="114" text-anchor="middle" fill="{CORAL}" font-family="{MONO_FONT}" font-size="8" font-weight="700">DRAG: {escape(worst_city.upper())}</text>
          <!-- Right Dynamic P&L Equation Pill -->
          <g transform="translate(752, 16)">
            <rect x="0" y="0" width="114" height="90" rx="9" fill="{BG_PANEL}" stroke="{net_col}" stroke-opacity="0.75" stroke-width="1.3"/>
            <text x="57" y="19" text-anchor="middle" fill="{TEXT_MUTED}" font-family="{MONO_FONT}" font-size="7.3" font-weight="600">NET NIGHT OUTCOME</text>
            <text x="57" y="42" text-anchor="middle" fill="{net_col}" font-family="{MONO_FONT}" font-size="14" font-weight="700">{net_sign}₹{abs(net_cm_ord):.2f}</text>
            <text x="57" y="55" text-anchor="middle" fill="{INK_LIGHT}" font-family="{MONO_FONT}" font-size="7.2">per delivered order</text>
            <path d="M14 64H100" stroke="{BORDER}" stroke-width="1"/>
            <text x="57" y="79" text-anchor="middle" fill="{EMERALD}" font-family="{MONO_FONT}" font-size="7.8" font-weight="700">Var: {var_sign}₹{abs(var_cm_ord):.2f}/ord</text>
          </g>
        </svg>
        """
    )
