"""Generate a humanised, executive-grade 4-page CFO Report & Decision Memorandum PDF."""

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

# Quiet Grey, Charcoal & White Editorial Palette
INK = colors.HexColor("#111827")
CHARCOAL = colors.HexColor("#1F2937")
SLATE = colors.HexColor("#4B5563")
MUTED = colors.HexColor("#6B7280")
BORDER = colors.HexColor("#D1D5DB")
HAIRLINE = colors.HexColor("#E5E7EB")
SURFACE = colors.HexColor("#F3F4F6")
PAPER = colors.HexColor("#F9FAFB")
WHITE = colors.HexColor("#FFFFFF")
NEG_INK = colors.HexColor("#991B1B")
POS_INK = colors.HexColor("#1F2937")


def _register_fonts() -> tuple[str, str, str, str]:
    """Register bundled DejaVu fonts for crisp INR glyph rendering."""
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


def _make_charts(tmp_dir: Path, night_r: dict, day_r: dict, city_prof: pd.DataFrame, ctrl_r: dict, free_r: dict, presets: pd.DataFrame) -> tuple[Path, Path]:
    """Generate two high-DPI Grey & Charcoal editorial charts directly from validated exports."""
    plt.rcParams["font.family"] = "DejaVu Sans"
    plt.rcParams["axes.edgecolor"] = "#D1D5DB"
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
    ax1.set_facecolor("#F9FAFB")
    ax1.axhline(0, color="#6B7280", linewidth=0.8)
    ax1.bar(x - w / 2, n_vals, w, label="Night (00–04 IST)", color="#1F2937")
    ax1.bar(x + w / 2, d_vals, w, label="Day (04–24 IST)", color="#9CA3AF")
    ax1.set_xticks(x)
    ax1.set_xticklabels(cats, fontsize=7.5, color="#374151")
    ax1.tick_params(axis="y", labelsize=7.5, colors="#4B5563")
    ax1.set_ylabel("₹ per Delivered Order", fontsize=8, color="#1F2937")
    ax1.set_title("Per-Order Economics Breakdown", fontsize=9, fontweight="bold", color="#111827", pad=8)
    ax1.legend(frameon=True, facecolor="#FFFFFF", edgecolor="#E5E7EB", fontsize=7.2, loc="upper right")
    ax1.grid(axis="y", color="#E5E7EB", linestyle="-", linewidth=0.6)
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_ylim(-95, 165)
    for i, (nv, dv) in enumerate(zip(n_vals, d_vals)):
        if abs(nv) > 1:
            ax1.text(i - w / 2, nv + (4 if nv >= 0 else -11), f"{nv:+.0f}", ha="center", fontsize=6.5, color="#111827")
        if abs(dv) > 1:
            ax1.text(i + w / 2, dv + (4 if dv >= 0 else -11), f"{dv:+.0f}", ha="center", fontsize=6.5, color="#4B5563")

    # Panel 2: City Night CM/Order
    c_sorted = city_prof.sort_values("cm_per_order_a", ascending=True)
    ax2.set_facecolor("#F9FAFB")
    ax2.axvline(0, color="#4B5563", linewidth=0.8)
    y_pos = np.arange(len(c_sorted))
    bar_cols = ["#991B1B" if v < -30 else "#4B5563" for v in c_sorted["cm_per_order_a"]]
    ax2.barh(y_pos, c_sorted["cm_per_order_a"], height=0.52, color=bar_cols)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(c_sorted["city"], fontsize=8, fontweight="bold", color="#1F2937")
    ax2.tick_params(axis="x", labelsize=7.5, colors="#4B5563")
    ax2.set_xlabel("Night Contribution Margin / Order (₹)", fontsize=8, color="#1F2937")
    ax2.set_title("City Night Margin & Store Throughput", fontsize=9, fontweight="bold", color="#111827", pad=8)
    ax2.set_xlim(-78, 12)
    ax2.grid(axis="x", color="#E5E7EB", linestyle="-", linewidth=0.6)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for idx, row in enumerate(c_sorted.itertuples()):
        ax2.text(
            row.cm_per_order_a - 1.8,
            idx,
            f"₹{row.cm_per_order_a:.1f}  ({row.orders_per_store_night:.1f}/night)",
            va="center",
            ha="right" if row.cm_per_order_a > -40 else "left",
            fontsize=6.8,
            color="#FFFFFF" if row.cm_per_order_a < -35 else "#111827",
            fontweight="bold",
        )

    fig.tight_layout(pad=1.1)
    chart1_path = tmp_dir / "unit_city_chart.png"
    fig.savefig(chart1_path, dpi=280, bbox_inches="tight")
    plt.close(fig)

    # Chart 2: Experiment Impact & Scenario Outcomes
    fig2, (ax3, ax4) = plt.subplots(1, 2, figsize=(9.2, 2.55), dpi=280)
    fig2.patch.set_facecolor("#FFFFFF")

    ax3.set_facecolor("#F9FAFB")
    bars_x = ["Control\n(₹25 Fee)", "Free Delivery\n(₹0 Fee)"]
    var_cms = [ctrl_r["total_variable_cm_a"] / 1000.0, free_r["total_variable_cm_a"] / 1000.0]
    ord_users = [ctrl_r["night_orders_per_user"], free_r["night_orders_per_user"]]
    b = ax3.bar(bars_x, var_cms, width=0.44, color=["#1F2937", "#991B1B"])
    ax3.set_ylim(0, 980)
    ax3.set_ylabel("Total Variable Margin (₹ Thousands)", fontsize=7.8, color="#1F2937")
    ax3.set_title("Free-Delivery Experiment: Volume vs Margin", fontsize=9, fontweight="bold", color="#111827", pad=8)
    ax3.tick_params(axis="both", labelsize=7.5, colors="#374151")
    ax3.grid(axis="y", color="#E5E7EB", linestyle="-", linewidth=0.6)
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
            color="#111827",
        )

    ax4.set_facecolor("#F9FAFB")
    sc_names = [
        "Baseline (Observed)",
        "End Waiver (All Cities)",
        "Focus BEN + MUM (3 Hubs)",
        "Optimistic (2 Hubs, ₹29)",
        "Downside (Rider +15%)",
    ]
    sc_vals = (presets["projected_cm_8w"] / 1000.0).tolist()
    y_sc = np.arange(len(sc_vals))
    sc_cols = ["#1F2937" if v >= 0 else "#9CA3AF" for v in sc_vals]
    ax4.axvline(0, color="#374151", linewidth=0.9)
    ax4.barh(y_sc, sc_vals, height=0.55, color=sc_cols)
    ax4.set_yticks(y_sc)
    ax4.set_yticklabels(sc_names, fontsize=7.2, color="#1F2937")
    ax4.invert_yaxis()
    ax4.set_xlabel("Projected 8-Week Net Margin (₹ Thousands)", fontsize=7.8, color="#1F2937")
    ax4.set_title("Strategic Sensitivity Scenarios", fontsize=9, fontweight="bold", color="#111827", pad=8)
    ax4.set_xlim(-1750, 1480)
    ax4.tick_params(axis="x", labelsize=7.5, colors="#4B5563")
    ax4.grid(axis="x", color="#E5E7EB", linestyle="-", linewidth=0.6)
    ax4.set_axisbelow(True)
    ax4.spines["top"].set_visible(False)
    ax4.spines["right"].set_visible(False)
    for i, val in enumerate(sc_vals):
        ax4.text(
            val + (25 if val >= 0 else -25),
            i,
            f"₹{val:+,.0f}K",
            va="center",
            ha="left" if val >= 0 else "right",
            fontsize=6.8,
            fontweight="bold",
            color="#111827",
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
            textColor=INK,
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
            textColor=INK,
            spaceBefore=7,
            spaceAfter=3,
        )
        s_body = ParagraphStyle(
            "Body",
            parent=styles["Normal"],
            fontName=FONT_REG,
            fontSize=8.1,
            leading=11.6,
            textColor=CHARCOAL,
            spaceAfter=4,
        )
        s_cell = ParagraphStyle(
            "Cell",
            parent=styles["Normal"],
            fontName=FONT_REG,
            fontSize=7.2,
            leading=9.6,
            alignment=TA_LEFT,
            textColor=CHARCOAL,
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
            title="Zippto Night Operations — Executive Report & CFO Decision Memorandum",
            author="Parvinder Kaur",
        )
        W = A4[0] - 30 * mm
        story = []

        # ================= PAGE 1: 1-PAGE STANDALONE CFO MEMO =================
        story.append(Paragraph("NIGHTOWL INTELLIGENCE  |  EXECUTIVE DECISION MEMORANDUM", s_kicker))
        story.append(Spacer(1, 2))
        story.append(Paragraph("Evaluating Zippto's Midnight-to-4 AM Delivery Operations", s_title))
        story.append(
            Paragraph(
                "Prepared for the Chief Financial Officer and Executive Leadership  •  Author: Parvinder Kaur  •  Dataset: Aug 3 – Nov 22, 2026 (IST)",
                s_sub,
            )
        )
        story.append(Spacer(1, 4))
        story.append(HRFlowable(width="100%", thickness=1.2, color=CHARCOAL, spaceAfter=7))

        verdict = Table(
            [
                [
                    Paragraph(
                        "<b>Executive Conclusion: Pursue Targeted Restructuring Rather Than Blanket Closure or Subsidy</b><br/>"
                        f"Zippto's midnight-to-4 AM window currently loses <b>{_fmt_inr(night_r['cm_per_order_a'])} per order</b> "
                        f"(<b>{_fmt_inr(night_r['contribution_margin_a'], 0)}</b> over the initial 8 weeks; {_fmt_inr(night_r['cm_per_order_b'])}/order under full refund spoilage sensitivity), "
                        f"whereas daytime orders generate <b>{_fmt_inr(day_r['cm_per_order_a'], 2, signed=True)}/order</b>. Crucially, night baskets themselves are financially healthy "
                        "(earning <b>+₹45.87/order</b> before store fixed costs, and <b>+₹59.13</b> when the ₹25 delivery fee is collected). The deficit is caused by two fixable factors: "
                        "high fixed dark-store overhead (₹2,300/store-night) diluted over sparse demand in Hyderabad and Gurugram, and a blanket free-delivery waiver that sacrificed margin without building new daytime habits.<br/>"
                        "<b>Proposed Decision:</b> Immediately withdraw the blanket ₹25 free-delivery subsidy, continue night operations on paid delivery in Bengaluru and Mumbai, and consolidate or pause Hyderabad and Gurugram stores.",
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
                    ("LINEBEFORE", (0, 0), (0, -1), 3.0, CHARCOAL),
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
                    Paragraph("<b>Night Contribution Margin</b><br/><font size='11' color='#991B1B'><b>-₹24.36 / ord</b></font><br/><font size='6.8' color='#4B5563'>8W Total: -₹714,893  |  Day: +₹94.88</font>", s_cell),
                    Paragraph("<b>Basket Margin (Pre-Fixed)</b><br/><font size='11' color='#111827'><b>+₹45.87 / ord</b></font><br/><font size='6.8' color='#4B5563'>Paid Fee: +₹59.13  |  Waived: +₹34.43</font>", s_cell),
                    Paragraph("<b>Free-Delivery Experiment</b><br/><font size='11' color='#111827'><b>+14.85% Vol</b></font><br/><font size='6.8' color='#991B1B'>Net Variable Margin Impact: -₹261,130</font>", s_cell),
                    Paragraph("<b>Weakest City (Hyderabad)</b><br/><font size='11' color='#991B1B'><b>-₹54.67 / ord</b></font><br/><font size='6.8' color='#4B5563'>22.6 orders/night vs 48.8 break-even</font>", s_cell),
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

        story.append(Paragraph("Why the CFO's Concern Holds — and Why Blanket Subsidies Backfired", s_h2))
        story.append(
            Paragraph(
                "<b>1. Fixed store overhead explains most of the margin gap.</b> Operating 16 night-enabled dark stores for 56 nights added ₹2,060,800 in fixed costs (₹70.23 per night order). "
                "Bengaluru averages 45.0 orders per store-night and loses just ₹4.69 per order, whereas Hyderabad (22.6) and Gurugram (23.4) carry nearly ₹100 per order in fixed rent alone.",
                s_body,
            )
        )
        story.append(
            Paragraph(
                "<b>2. Waiving the ₹25 delivery fee destroyed contribution margin.</b> Across 42,000 randomized users, free delivery lifted night order frequency by +14.85% (p = 1.66e-10), "
                "but barely shifted customer trial (21.53% vs 21.18%, p = 0.376). Because existing night buyers received free delivery across 15,754 orders, Zippto gave away ₹393,850 in fees and saw total variable margin drop from ₹803,518 (control) to ₹542,389.",
                s_body,
            )
        )
        story.append(
            Paragraph(
                "<b>3. Short-term repeat rates have not translated into broader habit growth.</b> Although 85.72% of night shoppers placed 2+ orders during the 8-week launch, weekly night order volume eased -10.3% from Week 9 (3,946) to Week 16 (3,538), and free-delivery users showed zero daytime ordering spillover (3.45 vs 3.42 orders, p = 0.275).",
                s_body,
            )
        )

        story.append(Paragraph("90-Day Action Plan", s_h2))
        road_tbl = Table(
            [
                [
                    Paragraph("<b>Days 1–30: Stop Margin Leakage</b><br/>Discontinue blanket ₹25 free delivery; keep Bengaluru &amp; Mumbai open on paid ₹25 fees; test a targeted ₹599+ minimum basket fee waiver via controlled A/B test.", s_cell),
                    Paragraph("<b>Days 31–60: Restructure Footprint</b><br/>Consolidate Hyderabad &amp; Gurugram from 4 stores each into 2 hub stores (or pause); trial closing 03:00–04:00 IST (10.1% of volume) and tighten night order accuracy (2.72% vs 1.81% day refunds).", s_cell),
                    Paragraph("<b>Days 61–90: Validate &amp; Gate Scale</b><br/>Re-assess 16-week cohort retention once subsidies end; re-open dark stores only in zones sustaining at least 40 orders per store-night at positive contribution margin.", s_cell),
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
                "<font color='#6B7280'><i>Note on uncertainties: Fixed store costs are stated flat per store-night without shift-hour labor splits, corporate overhead and customer acquisition costs lie outside the operational extract, and longer-term retention requires observation beyond 8 weeks.</i></font>",
                s_cell,
            )
        )
        story.append(PageBreak())

        # ================= PAGE 2: DATA HYGIENE & ALL 12 CHALLENGE ANSWERS =================
        story.append(Paragraph("1. Data Hygiene & Forensic Checks", s_h2))
        story.append(
            Paragraph(
                _rich(
                    f"Before running financial calculations across the 16-week extract ({audit['raw_rows']:,} raw records from Aug 3 to Nov 22, 2026), we audited timestamp alignment, duplicate keys, test accounts, and refund accounting. "
                    "Notably, legacy POS terminals recorded 102,224 rows in UTC (`Z`) alongside 238,025 local IST app orders — normalizing UTC timestamps (+05:30) aligned the store closure dip at 04:00–06:00 IST cleanly across both systems. "
                    "We also found that every `-R` refund row was stamped exactly 6 hours after the original delivery, which would have misattributed 2,946 evening refunds into midnight hours had we not linked refunds 1:1 back to parent orders."
                ),
                s_body,
            )
        )
        audit_tbl = Table(
            [
                [
                    Paragraph("Audit Stage", s_cell_hdr),
                    Paragraph("Records", s_num_hdr),
                    Paragraph("Treatment &amp; Rationale", s_cell_hdr),
                ],
                [Paragraph("Raw Order Records", s_cell), Paragraph(f"{audit['raw_rows']:,}", s_num), Paragraph(_rich("102,224 UTC (`legacy_pos`) + 238,025 native IST (`app`); city spellings standardized across 13 variants."), s_cell)],
                [Paragraph("Duplicates Removed (Q10)", s_cell), Paragraph(f"-{audit['duplicate_rows_removed']:,}", s_num), Paragraph(f"{audit['exact_duplicate_rows']:,} exact repeats + {audit['normalized_equivalent_duplicate_rows']:,} formatting/timezone-equivalent duplicates; zero conflicting amounts.", s_cell)],
                [Paragraph("Internal QA Test Rows", s_cell), Paragraph(f"-{audit['unique_test_orders_removed']:,}", s_num), Paragraph(_rich("Synthetic QA entries flagged `is_test = True` excluded from commercial metrics."), s_cell)],
                [Paragraph("Cancelled Orders", s_cell), Paragraph(f"-{audit['cancelled_orders_excluded']:,}", s_num), Paragraph("Excluded from delivered KPIs per business definitions; retained separately for cancellation tracking (4.10% night vs 2.49% day).", s_cell)],
                [Paragraph("Refund Adjustments Linked", s_cell), Paragraph(f"{audit['refund_rows_linked']:,}", s_num), Paragraph(_rich("Matched 1:1 by parent `order_id` so each refund inherits its parent order's true timestamp and daypart."), s_cell)],
                [Paragraph("<b>Clean Delivered Population (Q1)</b>", s_cell), Paragraph(f"<b>{audit['cleaned_delivered_orders_16w']:,}</b>", s_num), Paragraph(f"<b>{audit['cleaned_delivered_orders_pre_launch']:,}</b> pre-launch + <b>{audit['cleaned_delivered_orders_post_launch']:,}</b> post-launch (29,343 Night / 144,383 Day).", s_cell)],
            ],
            colWidths=[W * 0.25, W * 0.12, W * 0.63],
        )
        audit_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), CHARCOAL),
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
                Paragraph("SQL File", s_cell_hdr),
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
                    ("BACKGROUND", (0, 0), (-1, 0), CHARCOAL),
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

        # ================= PAGE 3: UNIT ECONOMICS, CHARTS & CITY PERFORMANCE =================
        story.append(Paragraph("3. Night vs. Day Unit Economics &amp; City Performance (Q6, Q7, Q2)", s_h2))
        story.append(
            Paragraph(
                "Using the supplied cost schedule, primary Net Revenue equals 22% of (Net GMV − Discount) plus collected Delivery Fee, less hourly rider pay (₹58 during 00:00–03:59 IST vs ₹34.81 day average), ₹7 packaging per order, and ₹2,300/night across all 16 night-enabled stores (896 store-nights = ₹2,060,800; all 896 nights had active orders). A stricter sensitivity treating 100% of refunds as unrecovered shrinkage lowers night contribution margin to -₹34.44/order.",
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
                [Paragraph("Rider Cost + Packaging (₹7)", s_cell), Paragraph(_fmt_inr(-(night_r["rider_cost_inr"] + night_r["packaging_cost_inr"])), s_num), Paragraph("-₹65.00", s_num), Paragraph(_fmt_inr(-(day_r["rider_cost_inr"] + day_r["packaging_cost_inr"])), s_num), Paragraph(_fmt_inr(-(day_r["rider_cost_inr"] + day_r["packaging_cost_inr"]) / int(day_r["delivered_orders"])), s_num)],
                [Paragraph("Fixed Night Store Cost (896 Nights)", s_cell), Paragraph(_fmt_inr(-night_r["night_store_cost_inr"]), s_num), Paragraph(_fmt_inr(-night_r["night_store_cost_inr"] / int(night_r["delivered_orders"])), s_num), Paragraph("₹0.00", s_num), Paragraph("₹0.00", s_num)],
                [Paragraph("<b>Contribution Margin (Primary)</b>", s_cell), Paragraph(f"<b>{_fmt_inr(night_r['contribution_margin_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(night_r['cm_per_order_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(day_r['contribution_margin_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(day_r['cm_per_order_a'])}</b>", s_num)],
                [Paragraph("<i>Sensitivity: Full Refund Loss (Method B)</i>", s_cell), Paragraph(f"<i>{_fmt_inr(night_r['contribution_margin_b'])}</i>", s_num), Paragraph(f"<i>{_fmt_inr(night_r['cm_per_order_b'])}</i>", s_num), Paragraph(f"<i>{_fmt_inr(day_r['contribution_margin_b'])}</i>", s_num), Paragraph(f"<i>{_fmt_inr(day_r['cm_per_order_b'])}</i>", s_num)],
            ],
            colWidths=[W * 0.34, W * 0.17, W * 0.16, W * 0.17, W * 0.16],
        )
        ue_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), CHARCOAL),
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
                    ("BACKGROUND", (0, 0), (-1, 0), CHARCOAL),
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
                "<b>Timing &amp; Service Notes:</b> 71.9% of night volume occurs between 00:00 and 01:59 IST (00:00: 41.9%; 01:00: 30.0%; 02:00: 18.1%; 03:00: 10.1%). Night on-time delivery (80.31% on a 15-minute promise) exceeds daytime (66.58% on a 10-minute promise), but night cancellation (4.10%) and refund rates (2.72%) remain roughly 1.5–1.65× higher.",
                s_body,
            )
        )
        story.append(PageBreak())

        # ================= PAGE 4: EXPERIMENT, CUSTOMER COHORTS, SCENARIOS & CAVEATS =================
        story.append(Paragraph("4. Free-Delivery Experiment, Customer Behaviour &amp; Strategic Scenarios (Q12 &amp; Q8)", s_h2))
        story.append(Image(str(chart2_path), width=W, height=W * (2.55 / 9.2)))
        story.append(Spacer(1, 5))

        exp_tbl = Table(
            [
                [
                    Paragraph("Randomized Experiment Metric (All 42,000 Users)", s_cell_hdr),
                    Paragraph(f"Control (₹25 Fee, N={int(ctrl_r['assigned_users']):,})", s_cell_hdr),
                    Paragraph(f"Free Delivery (₹0 Fee, N={int(free_r['assigned_users']):,})", s_cell_hdr),
                    Paragraph("Difference &amp; Interpretation", s_cell_hdr),
                ],
                [
                    Paragraph("<b>Night Orders / Assigned User (Primary ITT)</b>", s_cell),
                    Paragraph(f"{ctrl_r['night_orders_per_user']:.4f} ({int(ctrl_r['total_night_orders']):,} orders)", s_cell),
                    Paragraph(f"{free_r['night_orders_per_user']:.4f} ({int(free_r['total_night_orders']):,} orders)", s_cell),
                    Paragraph("<b>+0.0966 (+14.85%)</b>, 95% CI [0.067, 0.126], p = 1.66e-10", s_cell),
                ],
                [
                    Paragraph("Night Buyer Trial Rate (≥ 1 Order)", s_cell),
                    Paragraph(f"{ctrl_r['conversion_rate_pct']:.2f}% ({int(ctrl_r['night_buyers']):,} buyers)", s_cell),
                    Paragraph(f"{free_r['conversion_rate_pct']:.2f}% ({int(free_r['night_buyers']):,} buyers)", s_cell),
                    Paragraph("+0.35 pp (p = 0.376) — driven by repeat buying, not new adoption", s_cell),
                ],
                [
                    Paragraph("Pre-Launch Balance &amp; Day Spillover", s_cell),
                    Paragraph(f"Pre: {ctrl_r['pre_launch_orders_per_user']:.4f} | Day: {ctrl_r['post_day_orders_per_user']:.4f}", s_cell),
                    Paragraph(f"Pre: {free_r['pre_launch_orders_per_user']:.4f} | Day: {free_r['post_day_orders_per_user']:.4f}", s_cell),
                    Paragraph("Pre-balance p = 0.826 (clean split); Day spillover p = 0.275 (no halo)", s_cell),
                ],
                [
                    Paragraph("<b>Total Variable Contribution Margin</b>", s_cell),
                    Paragraph(f"<b>{_fmt_inr(ctrl_r['total_variable_cm_a'])}</b> ({_fmt_inr(ctrl_r['variable_cm_a_per_user'])}/user)", s_cell),
                    Paragraph(f"<b>{_fmt_inr(free_r['total_variable_cm_a'])}</b> ({_fmt_inr(free_r['variable_cm_a_per_user'])}/user)", s_cell),
                    Paragraph("<b>-₹261,129.63 (-₹12.73/user, p = 2.09e-15) — financially dilutive</b>", s_cell),
                ],
            ],
            colWidths=[W * 0.27, W * 0.22, W * 0.22, W * 0.29],
        )
        exp_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), CHARCOAL),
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
                Paragraph("Hypothetical What-If Scenario (Not a Causal Forecast)", s_cell_hdr),
                Paragraph("Scope", s_cell_hdr),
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
                    ("BACKGROUND", (0, 0), (-1, 0), CHARCOAL),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PAPER]),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.4, HAIRLINE),
                    ("PADDING", (0, 0), (-1, -1), 3.6),
                ]
            )
        )
        story.append(s_tbl)
        story.append(Spacer(1, 5))

        story.append(Paragraph("5. Customer Behaviour, Interactive Decision Support &amp; Scope Caveats", s_h2))
        story.append(
            Paragraph(
                "<b>Customer Behaviour (Q8):</b> Out of 42,000 total customers, 8,968 (21.35%) ordered at least once at night and 7,687 ordered twice or more (<b>85.72%</b> repeat rate), with the top 20% of night buyers contributing 40.3% of night GMV. However, night shoppers place virtually the same number of daytime orders as day-only shoppers (3.439 vs 3.437), confirming that night demand serves a distinct sub-segment rather than expanding daytime wallet share.<br/><br/>"
                "<b>Decision Platform &amp; Analytical Controls:</b> The companion dashboard lets leadership filter by city, date window, and accounting sensitivity, adjust fee/volume/store assumptions interactively, and inspect audited answers grounded directly in the SQL and Python computation layer.<br/><br/>"
                "<b>Key Limitations:</b> (1) Fixed dark-store costs lack hourly staffing breakdowns to isolate exact savings from partial shift closures; (2) Customer acquisition costs, corporate overhead, and item-level gross margins are outside the supplied extract; (3) Demand elasticity above the ₹25 delivery fee should be validated with live price testing before broad rollout.",
                s_body,
            )
        )

        doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return out_path


if __name__ == "__main__":
    dest = PROJECT_ROOT / "reports" / "NightOwl_Intelligence_CFO_Report.pdf"
    build_pdf(dest)
    print(f"Generated {dest} ({dest.stat().st_size:,} bytes)")
