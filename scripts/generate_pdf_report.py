"""Build a clean, humanised 4-page CFO Decision Report PDF from validated pipeline outputs."""

from __future__ import annotations

import html
import json
import re
import sys
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    HRFlowable,
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Executive Report Palette (Deep Navy, Teal, Forest Emerald, Slate, Crimson)
NAVY = colors.HexColor("#1E293B")
DARK_INK = colors.HexColor("#0F172A")
SLATE = colors.HexColor("#475569")
MUTED = colors.HexColor("#64748B")
BORDER = colors.HexColor("#CBD5E1")
HAIRLINE = colors.HexColor("#E2E8F0")
SURFACE = colors.HexColor("#F1F5F9")
PAPER = colors.HexColor("#F8FAFC")
WHITE = colors.HexColor("#FFFFFF")
ACCENT_BLUE = colors.HexColor("#1D4ED8")
EMERALD = colors.HexColor("#047857")
CRIMSON = colors.HexColor("#BE123C")


def _register_fonts() -> tuple[str, str, str, str]:
    ttf_dir = Path(matplotlib.__file__).resolve().parent / "mpl-data" / "fonts" / "ttf"
    reg = ttf_dir / "DejaVuSans.ttf"
    bold = ttf_dir / "DejaVuSans-Bold.ttf"
    ital = ttf_dir / "DejaVuSans-Oblique.ttf"
    bold_ital = ttf_dir / "DejaVuSans-BoldOblique.ttf"
    mono = ttf_dir / "DejaVuSansMono.ttf"
    serif = ttf_dir / "DejaVuSerif.ttf"
    serif_bold = ttf_dir / "DejaVuSerif-Bold.ttf"
    if reg.exists() and bold.exists() and mono.exists():
        pdfmetrics.registerFont(TTFont("DejaVu", str(reg)))
        pdfmetrics.registerFont(TTFont("DejaVu-Bold", str(bold)))
        pdfmetrics.registerFont(TTFont("DejaVu-Italic", str(ital if ital.exists() else reg)))
        pdfmetrics.registerFont(TTFont("DejaVu-BoldItalic", str(bold_ital if bold_ital.exists() else bold)))
        pdfmetrics.registerFont(TTFont("DejaVuMono", str(mono)))
        registerFontFamily(
            "DejaVu",
            normal="DejaVu",
            bold="DejaVu-Bold",
            italic="DejaVu-Italic",
            boldItalic="DejaVu-BoldItalic",
        )
        serif_name = "DejaVu"
        if serif.exists() and serif_bold.exists():
            pdfmetrics.registerFont(TTFont("DejaVuSerif", str(serif)))
            pdfmetrics.registerFont(TTFont("DejaVuSerif-Bold", str(serif_bold)))
            serif_name = "DejaVuSerif-Bold"
        return "DejaVu", "DejaVu-Bold", "DejaVuMono", serif_name
    return "Helvetica", "Helvetica-Bold", "Courier", "Helvetica-Bold"


FONT_REG, FONT_BOLD, FONT_MONO, FONT_SERIF = _register_fonts()


def _fmt_inr(value: float, decimals: int = 2, signed: bool = False) -> str:
    sign = "-" if value < 0 else ("+" if signed and value > 0 else "")
    return f"{sign}₹{abs(value):,.{decimals}f}"


def _rich(text: str, mono_size: float = 6.9) -> str:
    text = re.sub(r"&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);)", "&amp;", text)
    return re.sub(
        r"`([^`]+)`",
        lambda m: f"<font name='{FONT_MONO}' size='{mono_size}'>{html.escape(m.group(1))}</font>",
        text,
    )


def _footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(HAIRLINE)
    canvas.setLineWidth(0.6)
    canvas.line(15 * mm, 13 * mm, A4[0] - 15 * mm, 13 * mm)
    canvas.setFont(FONT_REG, 7.2)
    canvas.setFillColor(MUTED)
    canvas.drawString(15 * mm, 9 * mm, "Zippto Night Operations Review  |  Prepared by Parvinder Kaur")
    canvas.drawRightString(A4[0] - 15 * mm, 9 * mm, f"Page {doc.page} of 4")
    canvas.restoreState()


def _load_exports():
    exports = PROJECT_ROOT / "data" / "exports"
    proc = PROJECT_ROOT / "data" / "processed"
    answers = json.loads((exports / "challenge_answers.json").read_text(encoding="utf-8"))
    city_prof = pd.read_csv(exports / "city_night_profitability.csv")
    presets = pd.read_csv(exports / "scenario_presets.csv")
    audit = json.loads((proc / "cleaning_audit.json").read_text(encoding="utf-8"))
    sql_out = json.loads((exports / "sql_query_outputs.json").read_text(encoding="utf-8"))
    return answers, city_prof, presets, audit, sql_out


def _make_charts(
    tmp_dir: Path,
    night_r: dict,
    day_r: dict,
    city_prof: pd.DataFrame,
    ctrl_r: dict,
    free_r: dict,
    presets: pd.DataFrame,
) -> tuple[Path, Path]:
    """Render clean, executive colour charts from exported pipeline figures."""
    plt.rcParams["font.family"] = "DejaVu Sans"
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8

    # Chart 1: Unit Economics & City Profitability
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 2.75), dpi=280)
    fig.patch.set_facecolor("#FFFFFF")

    n_ord = int(night_r["delivered_orders"])
    d_ord = int(day_r["delivered_orders"])
    cats = ["Net Rev", "Rider", "Pkg", "Store\nFixed", "Net\nMargin"]
    n_vals = [
        night_r["net_revenue_a"] / n_ord,
        -night_r["rider_cost_inr"] / n_ord,
        -night_r["packaging_cost_inr"] / n_ord,
        -night_r["night_store_cost_inr"] / n_ord,
        night_r["cm_per_order_a"],
    ]
    d_vals = [
        day_r["net_revenue_a"] / d_ord,
        -day_r["rider_cost_inr"] / d_ord,
        -day_r["packaging_cost_inr"] / d_ord,
        0.0,
        day_r["cm_per_order_a"],
    ]
    x = np.arange(len(cats))
    w = 0.35
    ax1.set_facecolor("#F8FAFC")
    ax1.axhline(0, color="#64748B", linewidth=0.8)
    ax1.bar(x - w / 2, n_vals, w, label="Night (00–04 IST)", color="#1D3557")
    ax1.bar(x + w / 2, d_vals, w, label="Day (04–24 IST)", color="#0EA5E9")
    ax1.set_xticks(x)
    ax1.set_xticklabels(cats, fontsize=7.5, color="#334155")
    ax1.tick_params(axis="y", labelsize=7.5, colors="#475569")
    ax1.set_ylabel("₹ per Delivered Order", fontsize=8, color="#1E293B")
    ax1.set_title("Per-Order Economics: Night vs. Day", fontsize=9, fontweight="bold", color="#0F172A", pad=8)
    ax1.legend(frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1", fontsize=7.2, loc="upper right")
    ax1.grid(axis="y", color="#E2E8F0", linestyle="-", linewidth=0.6)
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_ylim(-95, 165)
    for i, (nv, dv) in enumerate(zip(n_vals, d_vals)):
        if abs(nv) > 1:
            ax1.text(i - w / 2, nv + (4 if nv >= 0 else -11), f"{nv:+.0f}", ha="center", fontsize=6.5, fontweight="bold", color="#1D3557")
        if abs(dv) > 1:
            ax1.text(i + w / 2, dv + (4 if dv >= 0 else -11), f"{dv:+.0f}", ha="center", fontsize=6.5, fontweight="bold", color="#0369A1")

    c_sorted = city_prof.sort_values("cm_per_order_a", ascending=True)
    ax2.set_facecolor("#F8FAFC")
    ax2.axvline(0, color="#475569", linewidth=0.8)
    y_pos = np.arange(len(c_sorted))
    bar_cols = ["#BE123C" if v < -30 else "#0F766E" for v in c_sorted["cm_per_order_a"]]
    ax2.barh(y_pos, c_sorted["cm_per_order_a"], height=0.52, color=bar_cols)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(c_sorted["city"], fontsize=8, fontweight="bold", color="#1E293B")
    ax2.tick_params(axis="x", labelsize=7.5, colors="#475569")
    ax2.set_xlabel("Night Contribution Margin / Order (₹)", fontsize=8, color="#1E293B")
    ax2.set_title("City Night Margin & Store Throughput", fontsize=9, fontweight="bold", color="#0F172A", pad=8)
    ax2.set_xlim(-78, 12)
    ax2.grid(axis="x", color="#E2E8F0", linestyle="-", linewidth=0.6)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for idx, row in enumerate(c_sorted.itertuples()):
        ax2.text(
            row.cm_per_order_a - 1.8 if row.cm_per_order_a > -40 else row.cm_per_order_a + 1.8,
            idx,
            f"₹{row.cm_per_order_a:.1f}  ({row.orders_per_store_night:.1f}/night)",
            va="center",
            ha="right" if row.cm_per_order_a > -40 else "left",
            fontsize=6.8,
            color="#FFFFFF" if row.cm_per_order_a < -35 else "#0F172A",
            fontweight="bold",
        )

    fig.tight_layout(pad=1.1)
    chart1_path = tmp_dir / "unit_city_chart.png"
    fig.savefig(chart1_path, dpi=280, bbox_inches="tight")
    plt.close(fig)

    # Chart 2: Experiment Impact & Scenario Sensitivity
    fig2, (ax3, ax4) = plt.subplots(1, 2, figsize=(9.2, 2.55), dpi=280)
    fig2.patch.set_facecolor("#FFFFFF")

    ax3.set_facecolor("#F8FAFC")
    bars_x = ["Control\n(₹25 Fee)", "Free Delivery\n(₹0 Fee)"]
    var_cms = [ctrl_r["total_variable_cm_a"] / 1000.0, free_r["total_variable_cm_a"] / 1000.0]
    ord_users = [ctrl_r["night_orders_per_user"], free_r["night_orders_per_user"]]
    b = ax3.bar(bars_x, var_cms, width=0.44, color=["#0F766E", "#BE123C"])
    ax3.set_ylim(0, 990)
    ax3.set_ylabel("Total Variable Margin (₹ Thousands)", fontsize=7.8, color="#1E293B")
    ax3.set_title("Free-Delivery Test: Volume Lift vs. Margin Loss", fontsize=8.8, fontweight="bold", color="#0F172A", pad=8)
    ax3.tick_params(axis="both", labelsize=7.5, colors="#334155")
    ax3.grid(axis="y", color="#E2E8F0", linestyle="-", linewidth=0.6)
    ax3.set_axisbelow(True)
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)
    for rect, vcm, opu in zip(b, var_cms, ord_users):
        ax3.text(
            rect.get_x() + rect.get_width() / 2.0,
            vcm + 22,
            f"₹{vcm:,.1f}K\n({opu:.4f} ord/user)",
            ha="center",
            va="bottom",
            fontsize=7.0,
            fontweight="bold",
            color="#0F172A",
        )

    ax4.set_facecolor("#F8FAFC")
    sc_names = [
        "Baseline (Observed)",
        "End Waiver (All Cities)",
        "Focus BEN + MUM (3 Hubs)",
        "Optimistic (2 Hubs, ₹29)",
        "Downside (Rider +15%)",
    ]
    sc_vals = (presets["projected_cm_8w"] / 1000.0).tolist()
    y_sc = np.arange(len(sc_vals))
    sc_cols = ["#047857" if v >= 0 else ("#94A3B8" if v > -800 else "#BE123C") for v in sc_vals]
    ax4.axvline(0, color="#475569", linewidth=0.9)
    ax4.barh(y_sc, sc_vals, height=0.55, color=sc_cols)
    ax4.set_yticks(y_sc)
    ax4.set_yticklabels(sc_names, fontsize=7.2, color="#1E293B")
    ax4.invert_yaxis()
    ax4.set_xlabel("Projected 8-Week Net Margin (₹ Thousands)", fontsize=7.8, color="#1E293B")
    ax4.set_title("8-Week Margin Under Alternative Operating Plans", fontsize=8.8, fontweight="bold", color="#0F172A", pad=8)
    ax4.set_xlim(-1750, 1480)
    ax4.tick_params(axis="x", labelsize=7.5, colors="#475569")
    ax4.grid(axis="x", color="#E2E8F0", linestyle="-", linewidth=0.6)
    ax4.set_axisbelow(True)
    ax4.spines["top"].set_visible(False)
    ax4.spines["right"].set_visible(False)
    for i, val in enumerate(sc_vals):
        ax4.text(
            val + (28 if val >= 0 else -28),
            i,
            f"₹{val:+,.0f}K",
            va="center",
            ha="left" if val >= 0 else "right",
            fontsize=6.8,
            fontweight="bold",
            color="#0F172A",
        )

    fig2.tight_layout(pad=1.1)
    chart2_path = tmp_dir / "exp_scenario_chart.png"
    fig2.savefig(chart2_path, dpi=280, bbox_inches="tight")
    plt.close(fig2)

    return chart1_path, chart2_path


def build_pdf(out_path: Path) -> Path:
    answers, city_prof, presets, audit, sql_out = _load_exports()
    q6 = sql_out["q6_contribution_margin_night_vs_day"]["records"]
    night_r = next(r for r in q6 if r["daypart"] == "Night")
    day_r = next(r for r in q6 if r["daypart"] == "Day")
    q12 = sql_out["q12_experiment_itt_summary"]["records"]
    ctrl_r = next(r for r in q12 if r["experiment_group"] == "control")
    free_r = next(r for r in q12 if r["experiment_group"] == "free_delivery")

    with tempfile.TemporaryDirectory() as tmp:
        chart1_path, chart2_path = _make_charts(
            Path(tmp), night_r, day_r, city_prof, ctrl_r, free_r, presets
        )

        styles = getSampleStyleSheet()
        s_kicker = ParagraphStyle(
            "Kicker",
            parent=styles["Normal"],
            fontName=FONT_BOLD,
            fontSize=7.4,
            leading=10,
            textColor=MUTED,
        )
        s_title = ParagraphStyle(
            "MemoTitle",
            parent=styles["Heading1"],
            fontName=FONT_SERIF,
            fontSize=15.5,
            leading=19.5,
            textColor=DARK_INK,
            spaceAfter=3,
        )
        s_sub = ParagraphStyle(
            "MemoSub",
            parent=styles["Normal"],
            fontName=FONT_REG,
            fontSize=8.4,
            leading=11.5,
            textColor=SLATE,
        )
        s_h2 = ParagraphStyle(
            "SectionH2",
            parent=styles["Heading2"],
            fontName=FONT_BOLD,
            fontSize=9.8,
            leading=13,
            textColor=DARK_INK,
            spaceBefore=7,
            spaceAfter=3,
        )
        s_body = ParagraphStyle(
            "Body",
            parent=styles["Normal"],
            fontName=FONT_REG,
            fontSize=8.2,
            leading=11.8,
            textColor=NAVY,
            spaceAfter=4.5,
        )
        s_cell = ParagraphStyle(
            "Cell",
            parent=styles["Normal"],
            fontName=FONT_REG,
            fontSize=7.2,
            leading=9.6,
            alignment=TA_LEFT,
            textColor=NAVY,
        )
        s_num = ParagraphStyle("CellNum", parent=s_cell, alignment=TA_RIGHT)
        s_cell_hdr = ParagraphStyle(
            "CellHdr",
            parent=styles["Normal"],
            fontName=FONT_BOLD,
            fontSize=7.2,
            leading=9.6,
            alignment=TA_LEFT,
            textColor=WHITE,
        )
        s_num_hdr = ParagraphStyle("CellNumHdr", parent=s_cell_hdr, alignment=TA_RIGHT)

        out_path.parent.mkdir(parents=True, exist_ok=True)
        doc = SimpleDocTemplate(
            str(out_path),
            pagesize=A4,
            leftMargin=15 * mm,
            rightMargin=15 * mm,
            topMargin=13 * mm,
            bottomMargin=16 * mm,
            title="Zippto Night Operations Review — CFO Decision Memorandum",
            author="Parvinder Kaur",
        )
        W = A4[0] - 30 * mm
        story = []

        # ================= PAGE 1: 1-PAGE STANDALONE CFO MEMO =================
        story.append(Paragraph("ZIPPTO NIGHT OPERATIONS REVIEW  |  CFO DECISION MEMORANDUM", s_kicker))
        story.append(Spacer(1, 2))
        story.append(Paragraph("Should Zippto Continue Midnight-to-4 AM Delivery?", s_title))
        story.append(
            Paragraph(
                "To: Chief Financial Officer &amp; Leadership Team   |   From: Parvinder Kaur   |   Data Window: Aug 3 – Nov 22, 2026 (IST)",
                s_sub,
            )
        )
        story.append(Spacer(1, 4))
        story.append(HRFlowable(width="100%", thickness=1.2, color=NAVY, spaceAfter=7))

        verdict = Table(
            [
                [
                    Paragraph(
                        "<b>Summary Conclusion: Restructure the Footprint and End Blanket Fee Waivers</b><br/>"
                        f"Zippto's midnight-to-4 AM window currently loses <b>{_fmt_inr(night_r['cm_per_order_a'])} per order</b> "
                        f"(<b>{_fmt_inr(night_r['contribution_margin_a'], 0)}</b> across the first eight weeks, or {_fmt_inr(night_r['cm_per_order_b'])} per order if refunds are treated as unrecovered spoilage), "
                        f"compared to <b>{_fmt_inr(day_r['cm_per_order_a'], 2, signed=True)}</b> earned per daytime order. However, shutting down the entire shift would walk away from sound unit economics: before fixed store rent, "
                        "night orders bring in <b>+₹45.87</b> in variable margin (+₹59.13 when customers pay the ₹25 delivery fee). Current losses stem from running ₹2,300/night dark stores in sparsely ordered cities alongside a blanket free-delivery waiver that sacrificed fee revenue without lifting new-customer habits.<br/>"
                        "<b>Recommended path:</b> Withdraw the blanket ₹25 delivery-fee waiver now, keep Bengaluru and Mumbai operating on paid delivery, and consolidate or pause Hyderabad and Gurugram hubs.",
                        s_body,
                    )
                ]
            ],
            colWidths=[W],
        )
        verdict.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), SURFACE),
                    ("LINEBEFORE", (0, 0), (0, -1), 3.0, ACCENT_BLUE),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("PADDING", (0, 0), (-1, -1), 7.5),
                ]
            )
        )
        story.append(verdict)
        story.append(Spacer(1, 6))

        kpi_tbl = Table(
            [
                [
                    Paragraph("<b>Night Contribution Margin</b><br/><font size='11' color='#BE123C'><b>-₹24.36 / ord</b></font><br/><font size='6.8' color='#475569'>8W Total: -₹714,893  |  Day: +₹94.88</font>", s_cell),
                    Paragraph("<b>Basket Margin (Pre-Rent)</b><br/><font size='11' color='#047857'><b>+₹45.87 / ord</b></font><br/><font size='6.8' color='#475569'>Paid Fee: +₹59.13  |  Waived: +₹34.43</font>", s_cell),
                    Paragraph("<b>Free-Delivery Experiment</b><br/><font size='11' color='#1D4ED8'><b>+14.85% Vol</b></font><br/><font size='6.8' color='#BE123C'>Margin Impact: -₹261,130 over 8W</font>", s_cell),
                    Paragraph("<b>Weakest City (Hyderabad)</b><br/><font size='11' color='#BE123C'><b>-₹54.67 / ord</b></font><br/><font size='6.8' color='#475569'>22.6 orders/night vs 48.8 break-even</font>", s_cell),
                ]
            ],
            colWidths=[W / 4.0] * 4,
        )
        kpi_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), WHITE),
                    ("BOX", (0, 0), (-1, -1), 0.6, BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.6, HAIRLINE),
                    ("PADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        story.append(kpi_tbl)

        story.append(Paragraph("What the Numbers Tell Us", s_h2))
        story.append(
            Paragraph(
                "Most of the red ink comes from fixed store rent rather than delivery operations. Keeping 16 night-enabled dark stores open over 56 nights added ₹2,060,800 in fixed operating cost, or ₹70.23 for every night basket. Where nightly demand density holds up, unit economics approach break-even quickly: Bengaluru delivers 45.0 orders per store-night (-₹4.69/order), while Hyderabad (22.6) and Gurugram (23.4) pay nearly ₹100 per order in fixed rent alone.",
                s_body,
            )
        )
        story.append(
            Paragraph(
                "At the same time, the randomized free-delivery test did not pay for itself. Waiving the ₹25 delivery fee increased night orders per user by +14.85% (p = 1.66e-10), yet barely moved the needle on customer trial (21.53% vs 21.18%, p = 0.376). Most of the waived fees went to shoppers who would have ordered anyway. Surrendering ₹393,850 across 15,754 orders pulled total variable margin down from ₹803,518 in the control group to ₹542,389.",
                s_body,
            )
        )
        story.append(
            Paragraph(
                "On the surface, an 85.72% eight-week night repeat rate looks encouraging, but deeper cuts weaken the habit argument. Night volume softened -10.3% between Week 9 (3,946 orders) and Week 16 (3,538), and customers who received free night delivery placed essentially the same number of daytime orders as control users (3.45 vs 3.42, p = 0.275).",
                s_body,
            )
        )

        story.append(Paragraph("90-Day Rollout Plan", s_h2))
        road_tbl = Table(
            [
                [
                    Paragraph("<b>First 30 Days</b><br/>Drop the blanket ₹25 free-delivery waiver across all cities; retain Bengaluru and Mumbai on paid delivery; run a small test granting free delivery only on baskets over ₹599.", s_cell),
                    Paragraph("<b>Days 31 to 60</b><br/>Consolidate Hyderabad and Gurugram from four stores per city into two hub locations (or pause); trial closing the low-volume 03:00–04:00 IST hour (10.1% of orders) and tighten late-night picking accuracy.", s_cell),
                    Paragraph("<b>Days 61 to 90</b><br/>Review 16-week cohort retention once subsidies come off; expand night store count only in micro-markets holding at least 40 orders per store-night at positive unit margin.", s_cell),
                ]
            ],
            colWidths=[W / 3.0] * 3,
        )
        road_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), PAPER),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("PADDING", (0, 0), (-1, -1), 5.5),
                ]
            )
        )
        story.append(road_tbl)
        story.append(Spacer(1, 5))
        story.append(
            Paragraph(
                "<font color='#64748B'><i>Scope caveats: Night store overhead is stated flat per night without hourly labor splits, corporate overhead and acquisition marketing lie outside this operational extract, and longer-term retention requires tracking beyond eight weeks.</i></font>",
                s_cell,
            )
        )
        story.append(PageBreak())

        # ================= PAGE 2: DATA HYGIENE & ALL 12 ANSWERS =================
        story.append(Paragraph("1. Data Cleanup Notes", s_h2))
        story.append(
            Paragraph(
                _rich(
                    f"Across {audit['raw_rows']:,} raw records spanning August 3 to November 22, 2026, three recording traps would skew business metrics if left untreated. "
                    "Legacy point-of-sale logs recorded 102,224 rows in UTC (`Z`) while app orders used local IST; shifting those POS timestamps by +05:30 aligned the `04:00–06:00 IST` store-closure window across both systems. "
                    "We also identified 13 city spelling variants, 3,702 duplicate rows (zero conflicting monetary values), and a six-hour timestamp offset on every `-R` refund adjustment that pushed 2,946 evening refunds into midnight hours until matched 1:1 by parent `order_id`."
                ),
                s_body,
            )
        )
        audit_tbl = Table(
            [
                [
                    Paragraph("Cleanup Step", s_cell_hdr),
                    Paragraph("Row Count", s_num_hdr),
                    Paragraph("What We Found &amp; How It Was Handled", s_cell_hdr),
                ],
                [Paragraph("Raw Order Rows", s_cell), Paragraph(f"{audit['raw_rows']:,}", s_num), Paragraph(_rich("102,224 UTC (`legacy_pos`) + 238,025 local IST (`app`); city labels unified across 13 variants."), s_cell)],
                [Paragraph("Duplicates Removed (Q10)", s_cell), Paragraph(f"-{audit['duplicate_rows_removed']:,}", s_num), Paragraph(f"{audit['exact_duplicate_rows']:,} exact repeats + {audit['normalized_equivalent_duplicate_rows']:,} formatting/timezone-equivalent duplicates; zero conflicting figures.", s_cell)],
                [Paragraph("Internal QA Test Rows", s_cell), Paragraph(f"-{audit['unique_test_orders_removed']:,}", s_num), Paragraph(_rich("Synthetic QA entries flagged `is_test = True` excluded from commercial numbers."), s_cell)],
                [Paragraph("Cancelled Orders", s_cell), Paragraph(f"-{audit['cancelled_orders_excluded']:,}", s_num), Paragraph("Excluded from delivered KPIs; retained separately for service diagnostics (4.10% night vs 2.49% day).", s_cell)],
                [Paragraph("Refund Adjustments Linked", s_cell), Paragraph(f"{audit['refund_rows_linked']:,}", s_num), Paragraph(_rich("Joined 1:1 back to parent `order_id` so each refund inherits its underlying delivery daypart."), s_cell)],
                [Paragraph("<b>Delivered Orders (Q1)</b>", s_cell), Paragraph(f"<b>{audit['cleaned_delivered_orders_16w']:,}</b>", s_num), Paragraph(f"<b>{audit['cleaned_delivered_orders_pre_launch']:,}</b> pre-launch + <b>{audit['cleaned_delivered_orders_post_launch']:,}</b> post-launch (29,343 Night / 144,383 Day).", s_cell)],
            ],
            colWidths=[W * 0.25, W * 0.12, W * 0.63],
        )
        audit_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PAPER]),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.4, HAIRLINE),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("PADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        story.append(audit_tbl)
        story.append(Spacer(1, 5))

        story.append(Paragraph("2. Summary of the 12 Core Business Questions", s_h2))
        q_rows = [
            [
                Paragraph("#", s_cell_hdr),
                Paragraph("Business Question", s_cell_hdr),
                Paragraph("Verified Result", s_cell_hdr),
                Paragraph("SQL Reference", s_cell_hdr),
            ]
        ]
        for a in answers:
            sql_ref = a["sql_ref"].split("::")[0]
            q_rows.append(
                [
                    Paragraph(f"<b>{a['question_id']}</b>", s_cell),
                    Paragraph(_rich(a["question"]), s_cell),
                    Paragraph(_rich(a["answer"]), s_cell),
                    Paragraph(f"<font name='{FONT_MONO}' size='6.4'>{html.escape(sql_ref)}</font>", s_cell),
                ]
            )
        q_tbl = Table(q_rows, colWidths=[W * 0.068, W * 0.282, W * 0.435, W * 0.215])
        q_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PAPER]),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.4, HAIRLINE),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("PADDING", (0, 0), (-1, -1), 3.6),
                ]
            )
        )
        story.append(q_tbl)
        story.append(PageBreak())

        # ================= PAGE 3: UNIT ECONOMICS & CITY PERFORMANCE =================
        story.append(Paragraph("3. Night vs. Day Economics &amp; City Performance (Q6, Q7, Q2)", s_h2))
        story.append(
            Paragraph(
                "Under the supplied cost sheet, primary Net Revenue equals 22% of (Net GMV minus Discounts) plus collected delivery fees, less hourly rider pay (₹58 during 00:00–03:59 IST vs ₹34.81 daytime average), ₹7 packaging per basket, and ₹2,300 per night across all 16 night-enabled dark stores (896 store-nights = ₹2,060,800; every store-night saw active orders). A tighter sensitivity deducting 100% of refunds as unrecovered goods shrinkage puts night margin at -₹34.44 per order.",
                s_body,
            )
        )
        story.append(Image(str(chart1_path), width=W, height=W * (2.75 / 9.2)))
        story.append(Spacer(1, 5))

        ue_tbl = Table(
            [
                [
                    Paragraph("P&amp;L Line Item (Post-Launch 8 Weeks)", s_cell_hdr),
                    Paragraph("Night Total (₹)", s_num_hdr),
                    Paragraph("Night / Order", s_num_hdr),
                    Paragraph("Day Total (₹)", s_num_hdr),
                    Paragraph("Day / Order", s_num_hdr),
                ],
                [Paragraph("Delivered Orders", s_cell), Paragraph(f"{int(night_r['delivered_orders']):,}", s_num), Paragraph("—", s_num), Paragraph(f"{int(day_r['delivered_orders']):,}", s_num), Paragraph("—", s_num)],
                [Paragraph("Gross GMV", s_cell), Paragraph(_fmt_inr(night_r["gmv"]), s_num), Paragraph(_fmt_inr(night_r["gmv"] / int(night_r["delivered_orders"])), s_num), Paragraph(_fmt_inr(day_r["gmv"]), s_num), Paragraph(_fmt_inr(day_r["gmv"] / int(day_r["delivered_orders"])), s_num)],
                [Paragraph("Refunded GMV (Parent-Linked)", s_cell), Paragraph(_fmt_inr(-night_r["refunded_gmv"]), s_num), Paragraph(f"{_fmt_inr(-night_r['refunded_gmv']/int(night_r['delivered_orders']))} (2.72%)", s_num), Paragraph(_fmt_inr(-day_r["refunded_gmv"]), s_num), Paragraph(f"{_fmt_inr(-day_r['refunded_gmv']/int(day_r['delivered_orders']))} (1.81%)", s_num)],
                [Paragraph("Discounts &amp; Promos", s_cell), Paragraph(_fmt_inr(-night_r["discount"]), s_num), Paragraph(_fmt_inr(-night_r["discount"] / int(night_r["delivered_orders"])), s_num), Paragraph(_fmt_inr(-day_r["discount"]), s_num), Paragraph(_fmt_inr(-day_r["discount"] / int(day_r["delivered_orders"])), s_num)],
                [Paragraph("Delivery Fees Collected", s_cell), Paragraph(_fmt_inr(night_r["delivery_fee"]), s_num), Paragraph(_fmt_inr(night_r["delivery_fee"] / int(night_r["delivered_orders"])), s_num), Paragraph(_fmt_inr(day_r["delivery_fee"]), s_num), Paragraph(_fmt_inr(day_r["delivery_fee"] / int(day_r["delivered_orders"])), s_num)],
                [Paragraph("<b>Net Revenue (Primary Basis)</b>", s_cell), Paragraph(f"<b>{_fmt_inr(night_r['net_revenue_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(night_r['net_revenue_a']/int(night_r['delivered_orders']))}</b>", s_num), Paragraph(f"<b>{_fmt_inr(day_r['net_revenue_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(day_r['net_revenue_a']/int(day_r['delivered_orders']))}</b>", s_num)],
                [Paragraph("Rider Payout + Packaging (₹7)", s_cell), Paragraph(_fmt_inr(-(night_r["rider_cost_inr"] + night_r["packaging_cost_inr"])), s_num), Paragraph("-₹65.00", s_num), Paragraph(_fmt_inr(-(day_r["rider_cost_inr"] + day_r["packaging_cost_inr"])), s_num), Paragraph(_fmt_inr(-(day_r["rider_cost_inr"] + day_r["packaging_cost_inr"]) / int(day_r["delivered_orders"])), s_num)],
                [Paragraph("Fixed Night Store Cost (896 Nights)", s_cell), Paragraph(_fmt_inr(-night_r["night_store_cost_inr"]), s_num), Paragraph(_fmt_inr(-night_r["night_store_cost_inr"] / int(night_r["delivered_orders"])), s_num), Paragraph("₹0.00", s_num), Paragraph("₹0.00", s_num)],
                [Paragraph("<b>Contribution Margin (Primary)</b>", s_cell), Paragraph(f"<b>{_fmt_inr(night_r['contribution_margin_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(night_r['cm_per_order_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(day_r['contribution_margin_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(day_r['cm_per_order_a'])}</b>", s_num)],
                [Paragraph("<i>Sensitivity: Full Refund Loss (Method B)</i>", s_cell), Paragraph(f"<i>{_fmt_inr(night_r['contribution_margin_b'])}</i>", s_num), Paragraph(f"<i>{_fmt_inr(night_r['cm_per_order_b'])}</i>", s_num), Paragraph(f"<i>{_fmt_inr(day_r['contribution_margin_b'])}</i>", s_num), Paragraph(f"<i>{_fmt_inr(day_r['cm_per_order_b'])}</i>", s_num)],
            ],
            colWidths=[W * 0.34, W * 0.17, W * 0.16, W * 0.17, W * 0.16],
        )
        ue_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("BACKGROUND", (0, 9), (-1, 9), SURFACE),
                    ("ROWBACKGROUNDS", (0, 1), (-1, 8), [WHITE, PAPER]),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.4, HAIRLINE),
                    ("PADDING", (0, 0), (-1, -1), 3.6),
                ]
            )
        )
        story.append(ue_tbl)
        story.append(Spacer(1, 5))

        c_rows = [
            [
                Paragraph("City", s_cell_hdr),
                Paragraph("Night Orders", s_num_hdr),
                Paragraph("Ord / Night", s_num_hdr),
                Paragraph("AOV", s_num_hdr),
                Paragraph("Store / Ord", s_num_hdr),
                Paragraph("Var CM / Ord", s_num_hdr),
                Paragraph("Net CM / Ord", s_num_hdr),
                Paragraph("8W Night CM", s_num_hdr),
                Paragraph("BEP / Night", s_num_hdr),
            ]
        ]
        for r in city_prof.itertuples():
            c_rows.append(
                [
                    Paragraph(f"<b>{r.city}</b>", s_cell),
                    Paragraph(f"{int(r.delivered_orders):,}", s_num),
                    Paragraph(f"{r.orders_per_store_night:.1f}", s_num),
                    Paragraph(_fmt_inr(r.aov), s_num),
                    Paragraph(_fmt_inr(r.night_store_cost_per_order), s_num),
                    Paragraph(_fmt_inr(r.variable_cm_per_order_a, 2, signed=True), s_num),
                    Paragraph(f"<b>{_fmt_inr(r.cm_per_order_a)}</b>", s_num),
                    Paragraph(_fmt_inr(r.contribution_margin_method_a, 0), s_num),
                    Paragraph(f"{r.breakeven_orders_per_store_night_a:.1f}", s_num),
                ]
            )
        c_tbl = Table(c_rows, colWidths=[W * 0.13, W * 0.105, W * 0.095, W * 0.10, W * 0.105, W * 0.115, W * 0.11, W * 0.14, W * 0.10])
        c_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PAPER]),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.4, HAIRLINE),
                    ("PADDING", (0, 0), (-1, -1), 3.6),
                ]
            )
        )
        story.append(c_tbl)
        story.append(Spacer(1, 4))
        story.append(
            Paragraph(
                "Night demand concentrates early: 71.9% of orders arrive between 00:00 and 01:59 IST (00:00 takes 41.9%, 01:00 takes 30.0%, 02:00 drops to 18.1%, and 03:00 accounts for just 10.1%). On-time SLA holds at 80.31% against a 15-minute night promise (vs 66.58% on a 10-minute daytime promise), though cancellation (4.10%) and refund rates (2.72%) run higher than day benchmarks.",
                s_body,
            )
        )
        story.append(PageBreak())

        # ================= PAGE 4: EXPERIMENT, COHORTS, SCENARIOS & CAVEATS =================
        story.append(Paragraph("4. Free-Delivery Experiment, Customer Cohorts &amp; Scenarios (Q12 &amp; Q8)", s_h2))
        story.append(Image(str(chart2_path), width=W, height=W * (2.55 / 9.2)))
        story.append(Spacer(1, 5))

        exp_tbl = Table(
            [
                [
                    Paragraph("Experiment Outcome (42,000 Assigned Users)", s_cell_hdr),
                    Paragraph(f"Control (₹25 Fee, N={int(ctrl_r['assigned_users']):,})", s_cell_hdr),
                    Paragraph(f"Free Delivery (₹0 Fee, N={int(free_r['assigned_users']):,})", s_cell_hdr),
                    Paragraph("Difference &amp; Business Reading", s_cell_hdr),
                ],
                [
                    Paragraph("<b>Night Orders / User (Primary ITT)</b>", s_cell),
                    Paragraph(f"{ctrl_r['night_orders_per_user']:.4f} ({int(ctrl_r['total_night_orders']):,} orders)", s_cell),
                    Paragraph(f"{free_r['night_orders_per_user']:.4f} ({int(free_r['total_night_orders']):,} orders)", s_cell),
                    Paragraph("<b>+0.0966 (+14.85%)</b>, 95% CI [0.067, 0.126], p = 1.66e-10", s_cell),
                ],
                [
                    Paragraph("Night Buyer Trial Rate (≥ 1 Order)", s_cell),
                    Paragraph(f"{ctrl_r['conversion_rate_pct']:.2f}% ({int(ctrl_r['night_buyers']):,} buyers)", s_cell),
                    Paragraph(f"{free_r['conversion_rate_pct']:.2f}% ({int(free_r['night_buyers']):,} buyers)", s_cell),
                    Paragraph("+0.35 pp (p = 0.376) — lift came from repeat buyers, not new users", s_cell),
                ],
                [
                    Paragraph("Pre-Launch Check &amp; Day Spillover", s_cell),
                    Paragraph(f"Pre: {ctrl_r['pre_launch_orders_per_user']:.4f} | Day: {ctrl_r['post_day_orders_per_user']:.4f}", s_cell),
                    Paragraph(f"Pre: {free_r['pre_launch_orders_per_user']:.4f} | Day: {free_r['post_day_orders_per_user']:.4f}", s_cell),
                    Paragraph("Pre-balance p = 0.826 (clean split); Day spillover p = 0.275 (no halo)", s_cell),
                ],
                [
                    Paragraph("<b>Total Variable Contribution Margin</b>", s_cell),
                    Paragraph(f"<b>{_fmt_inr(ctrl_r['total_variable_cm_a'])}</b> ({_fmt_inr(ctrl_r['variable_cm_a_per_user'])}/user)", s_cell),
                    Paragraph(f"<b>{_fmt_inr(free_r['total_variable_cm_a'])}</b> ({_fmt_inr(free_r['variable_cm_a_per_user'])}/user)", s_cell),
                    Paragraph("<b>-₹261,129.63 (-₹12.73/user, p = 2.09e-15) — margin-dilutive</b>", s_cell),
                ],
            ],
            colWidths=[W * 0.27, W * 0.22, W * 0.22, W * 0.29],
        )
        exp_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PAPER]),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.4, HAIRLINE),
                    ("PADDING", (0, 0), (-1, -1), 3.6),
                ]
            )
        )
        story.append(exp_tbl)
        story.append(Spacer(1, 5))

        s_rows = [
            [
                Paragraph("Scenario Sensitivity (Hypothetical Assumptions)", s_cell_hdr),
                Paragraph("Cities", s_cell_hdr),
                Paragraph("Orders (8W)", s_num_hdr),
                Paragraph("8W CM (₹)", s_num_hdr),
                Paragraph("CM / Ord", s_num_hdr),
                Paragraph("BEP Ord/N", s_num_hdr),
            ]
        ]
        for r in presets.itertuples():
            c_lbl = "All 4 Cities" if "Gurugram" in str(r.cities) else "BEN + MUM"
            s_rows.append(
                [
                    Paragraph(_rich(str(r.scenario_name)), s_cell),
                    Paragraph(c_lbl, s_cell),
                    Paragraph(f"{r.projected_orders_8w:,.0f}", s_num),
                    Paragraph(f"<b>{_fmt_inr(r.projected_cm_8w, 0)}</b>", s_num),
                    Paragraph(_fmt_inr(r.projected_cm_per_order), s_num),
                    Paragraph(f"{r.breakeven_orders_per_store_night:.1f}", s_num),
                ]
            )
        s_tbl = Table(s_rows, colWidths=[W * 0.40, W * 0.125, W * 0.12, W * 0.135, W * 0.11, W * 0.11])
        s_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PAPER]),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.4, HAIRLINE),
                    ("PADDING", (0, 0), (-1, -1), 3.6),
                ]
            )
        )
        story.append(s_tbl)
        story.append(Spacer(1, 6))

        story.append(Paragraph("5. Customer Behaviour &amp; Analytical Scope Limits", s_h2))
        story.append(
            Paragraph(
                "Roughly one in five active users (8,968 of 42,000, or 21.35%) tried night delivery, and 7,687 ordered twice or more (<b>85.72%</b> repeat rate), with the top quintile contributing 40.3% of night GMV. Outside the midnight window, however, night shoppers behave almost identically to day-only shoppers (averaging 3.439 daytime orders vs 3.437), confirming that late-night service captures a dedicated sub-segment rather than broadening daytime spend.",
                s_body,
            )
        )
        story.append(
            Paragraph(
                "Three limitations apply when generalizing these projections. First, the fixed dark-store rate (₹2,300/store-night) lacks hourly labor splits, so savings from shortening operating hours after 02:00 IST must be tested locally. Second, corporate overhead, customer acquisition spend, and item-level margin mix sit outside this operational dataset. Finally, customer response to delivery fees above ₹25 has not been price-tested in a randomized cell.",
                s_body,
            )
        )

        doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return out_path


if __name__ == "__main__":
    dest = PROJECT_ROOT / "reports" / "NightOwl_Intelligence_CFO_Report.pdf"
    build_pdf(dest)
    print(f"Generated {dest} ({dest.stat().st_size:,} bytes)")
