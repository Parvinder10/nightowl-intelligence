"""Generate a clean, natural 4-page executive report PDF from validated pipeline outputs."""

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

# Clean editorial print palette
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
    canvas.drawString(15 * mm, 9 * mm, "NightOwl Intelligence Report — Should Zippto Continue Midnight-to-4 AM Delivery?")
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
    city_gmv_df = pd.DataFrame(sql_out["q2_net_gmv_by_city"]["records"])
    return answers, city_prof, presets, audit, sql_out, city_gmv_df


def _make_charts(
    tmp_dir: Path,
    night_r: dict,
    day_r: dict,
    city_prof: pd.DataFrame,
    ctrl_r: dict,
    free_r: dict,
    presets: pd.DataFrame,
) -> tuple[Path, Path]:
    """Render clean charts directly from exported pipeline figures."""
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
            color="#0F766E" if vcm > 700 else "#0F172A",
        )

    ax4.set_facecolor("#F8FAFC")
    sc_names = [
        "Current Baseline",
        "End Waiver (All Cities)",
        "Bengaluru & Mumbai (3 Hubs)",
        "2 Hubs/City + ₹29 Fee",
        "Downside (+15% Rider)",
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
    ax4.set_title("8-Week Margin Across Operating Plans", fontsize=8.8, fontweight="bold", color="#0F172A", pad=8)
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
    answers, city_prof, presets, audit, sql_out, city_gmv_df = _load_exports()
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
        s_report_tag = ParagraphStyle(
            "ReportTag",
            parent=styles["Normal"],
            fontName=FONT_BOLD,
            fontSize=8.0,
            leading=11,
            textColor=SLATE,
        )
        s_topic = ParagraphStyle(
            "TopicTitle",
            parent=styles["Heading1"],
            fontName=FONT_SERIF,
            fontSize=16.2,
            leading=20.2,
            textColor=DARK_INK,
            spaceAfter=4,
        )
        s_h2 = ParagraphStyle(
            "SectionH2",
            parent=styles["Heading2"],
            fontName=FONT_BOLD,
            fontSize=10.0,
            leading=13.5,
            textColor=DARK_INK,
            spaceBefore=9,
            spaceAfter=3.5,
        )
        s_body = ParagraphStyle(
            "Body",
            parent=styles["Normal"],
            fontName=FONT_REG,
            fontSize=8.4,
            leading=12.4,
            textColor=NAVY,
            spaceAfter=5.0,
        )
        s_cell = ParagraphStyle(
            "Cell",
            parent=styles["Normal"],
            fontName=FONT_REG,
            fontSize=7.3,
            leading=10.0,
            alignment=TA_LEFT,
            textColor=NAVY,
        )
        s_num = ParagraphStyle("CellNum", parent=s_cell, alignment=TA_RIGHT)
        s_cell_hdr = ParagraphStyle(
            "CellHdr",
            parent=styles["Normal"],
            fontName=FONT_BOLD,
            fontSize=7.3,
            leading=10.0,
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
            topMargin=14 * mm,
            bottomMargin=16 * mm,
            title="NightOwl Intelligence Report — Should Zippto Continue Midnight-to-4 AM Delivery?",
        )
        W = A4[0] - 30 * mm
        story = []

        # ================= PAGE 1: 1-PAGE CFO MEMO INSIDE REPORT =================
        # Clean Report + Topic Name header only
        story.append(Paragraph("NIGHTOWL INTELLIGENCE  ·  REPORT", s_report_tag))
        story.append(Spacer(1, 2))
        story.append(Paragraph("Should Zippto Continue Midnight-to-4 AM Delivery?", s_topic))
        story.append(HRFlowable(width="100%", thickness=1.2, color=NAVY, spaceAfter=6))
        story.append(Paragraph("CFO Memo", ParagraphStyle("CfoMemoH", parent=s_h2, fontSize=11.0, spaceBefore=0, spaceAfter=4)))

        verdict = Table(
            [
                [
                    Paragraph(
                        "<b>Bottom Line: Keep Midnight Delivery Selectively, Not Everywhere or For Free</b><br/>"
                        f"Over the first eight weeks after launch, Zippto's midnight-to-4 AM orders lost <b>{_fmt_inr(night_r['cm_per_order_a'])} per order</b> "
                        f"(<b>{_fmt_inr(night_r['contribution_margin_a'], 0)}</b> in total, or {_fmt_inr(night_r['cm_per_order_b'])}/order if every refunded item is written off as unrecoverable loss), "
                        f"while daytime orders earned <b>{_fmt_inr(day_r['cm_per_order_a'], 2, signed=True)}/order</b>. Even so, closing the midnight shift everywhere would be the wrong call. "
                        "Before dark-store rent is counted, night baskets actually clear <b>+₹45.87 per order</b> in variable margin (+₹59.13 when customers pay the standard ₹25 delivery fee). "
                        "The losses come from paying ₹2,300 every night to keep stores open in low-volume cities while waiving delivery fees across half of users without creating lasting daytime demand.<br/>"
                        "<b>Sensible path forward:</b> End the blanket ₹25 delivery-fee waiver right away, run paid midnight service in Bengaluru and Mumbai where store volume covers rent, and consolidate or pause Hyderabad and Gurugram hubs.",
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
                    ("PADDING", (0, 0), (-1, -1), 8.0),
                ]
            )
        )
        story.append(verdict)
        story.append(Spacer(1, 7))

        kpi_tbl = Table(
            [
                [
                    Paragraph("<b>Night Margin per Order</b><br/><font size='11' color='#BE123C'><b>-₹24.36</b></font><br/><font size='6.9' color='#475569'>8W Net: -₹714,893  |  Day: +₹94.88</font>", s_cell),
                    Paragraph("<b>Pre-Rent Basket Margin</b><br/><font size='11' color='#047857'><b>+₹45.87</b></font><br/><font size='6.9' color='#475569'>Paid ₹25 Fee: +₹59.13  |  Free: +₹34.43</font>", s_cell),
                    Paragraph("<b>Free-Delivery Test Lift</b><br/><font size='11' color='#1D4ED8'><b>+14.85%</b></font><br/><font size='6.9' color='#BE123C'>Net Variable Margin: -₹261,130</font>", s_cell),
                    Paragraph("<b>Softest City (Hyderabad)</b><br/><font size='11' color='#BE123C'><b>-₹54.67</b></font><br/><font size='6.9' color='#475569'>22.6 orders/night vs 48.8 break-even</font>", s_cell),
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
                    ("PADDING", (0, 0), (-1, -1), 6.5),
                ]
            )
        )
        story.append(kpi_tbl)

        story.append(Paragraph("Why Midnight Orders Lose Money Today", s_h2))
        story.append(
            Paragraph(
                "The gap between night and day comes down to fixed store overhead rather than broken delivery economics. Keeping 16 dark stores staffed for 56 nights added ₹2,060,800 in fixed operating cost, which translates to ₹70.23 charged against every midnight basket. In cities with strong late-night demand, stores come close to paying that off: Bengaluru handles 45.0 orders per store-night and loses just ₹4.69 per order. In Hyderabad (22.6 orders/night) and Gurugram (23.4), each order ends up absorbing roughly ₹100 of store rent before accounting for rider payouts.",
                s_body,
            )
        )
        story.append(
            Paragraph(
                "At the same time, giving away free delivery did not solve the volume gap profitably. Across 42,000 randomized users, waiving the ₹25 fee lifted night order frequency by +14.85% (p = 1.66e-10), but almost all of those extra baskets came from shoppers who were already buying at night. First-time trial only shifted from 21.18% to 21.53% (p = 0.377). Because ₹393,850 in delivery fees was handed back across 15,754 orders, total variable contribution in the free-delivery group dropped from ₹803,518 down to ₹542,389.",
                s_body,
            )
        )
        story.append(
            Paragraph(
                "The 85.72% night repeat rate also looks stronger at first glance than the broader trend supports. Repeat ordering held inside a fairly small slice of the user base (21.35%), weekly night orders slipped -10.3% from Week 9 (3,946) to Week 16 (3,538), and shoppers who enjoyed free midnight delivery placed virtually the same number of daytime orders as control users (3.45 vs 3.42, p = 0.275).",
                s_body,
            )
        )

        story.append(Paragraph("Practical Steps Over the Next Quarter", s_h2))
        road_tbl = Table(
            [
                [
                    Paragraph("<b>Immediate Pricing Change</b><br/>Turn off the blanket ₹25 delivery-fee waiver across all cities, keep Bengaluru and Mumbai open on standard paid fees, and test a threshold offer waiving fees only above ₹599 baskets.", s_cell),
                    Paragraph("<b>Store &amp; Hour Consolidation</b><br/>Merge Hyderabad and Gurugram from four night hubs down to two central hubs per city (or pause low-density zones), and test trimming the quiet 03:00–04:00 IST hour alongside tighter late-night picking checks.", s_cell),
                    Paragraph("<b>Expansion Gate at 16 Weeks</b><br/>Track cohort retention after subsidies come off before reopening night hours anywhere else, and expand store count only where demand holds near 40 orders per store-night on paid delivery.", s_cell),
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
                    ("PADDING", (0, 0), (-1, -1), 6.0),
                ]
            )
        )
        story.append(road_tbl)
        story.append(Spacer(1, 5))
        story.append(
            Paragraph(
                "<font color='#64748B'><i>Notes on data coverage: Store night costs arrive as a flat ₹2,300 nightly rate without hourly staff breakdowns, corporate marketing costs sit outside this operational feed, and eight weeks post-launch cannot verify multi-quarter habit retention.</i></font>",
                s_cell,
            )
        )
        story.append(PageBreak())

        # ================= PAGE 2: DATA HYGIENE & 12 QUESTIONS =================
        story.append(Paragraph("1. Preparing and Checking the 16-Week Order Logs", s_h2))
        story.append(
            Paragraph(
                f"Before measuring margins or experiment lift across the {audit['raw_rows']:,} raw records (August 3 to November 22, 2026), we reconciled three logging quirks in the operational export. "
                "Legacy POS registers saved 102,224 timestamps in UTC while mobile app checkouts recorded local IST; shifting POS records forward by +05:30 aligned the 04:00–06:00 IST maintenance window cleanly across both systems. "
                "We also standardized 13 city spelling variations, removed 3,702 duplicate rows (none with conflicting rupee amounts), excluded internal test and cancelled rows, and matched every delayed refund adjustment back to its parent order so evening refunds logged six hours late stayed attributed to the day shift.",
                s_body,
            )
        )
        audit_tbl = Table(
            [
                [
                    Paragraph("Cleanup Stage", s_cell_hdr),
                    Paragraph("Row Count", s_num_hdr),
                    Paragraph("Audit Finding &amp; Resolution", s_cell_hdr),
                ],
                [Paragraph("Raw Export Rows", s_cell), Paragraph(f"{audit['raw_rows']:,}", s_num), Paragraph(_rich("102,224 UTC POS logs (`legacy_pos`) + 238,025 local IST app rows; 13 city spellings unified."), s_cell)],
                [Paragraph("Duplicate Rows Removed (Q10)", s_cell), Paragraph(f"-{audit['duplicate_rows_removed']:,}", s_num), Paragraph(f"{audit['exact_duplicate_rows']:,} exact repeats + {audit['normalized_equivalent_duplicate_rows']:,} formatting/timezone duplicates; zero conflicting figures.", s_cell)],
                [Paragraph("QA Test Orders Excluded", s_cell), Paragraph(f"-{audit['unique_test_orders_removed']:,}", s_num), Paragraph("Internal test entries dropped before commercial calculations.", s_cell)],
                [Paragraph("Cancelled Orders Separated", s_cell), Paragraph(f"-{audit['cancelled_orders_excluded']:,}", s_num), Paragraph("Set aside from delivered KPIs; tracked for service rate checks (4.10% night vs 2.49% day).", s_cell)],
                [Paragraph("Refund Records Re-Linked", s_cell), Paragraph(f"{audit['refund_rows_linked']:,}", s_num), Paragraph(_rich("Matched 1:1 back to parent `order_id` to eliminate the +6h cross-midnight spillover."), s_cell)],
                [Paragraph("<b>Final Delivered Population (Q1)</b>", s_cell), Paragraph(f"<b>{audit['cleaned_delivered_orders_16w']:,}</b>", s_num), Paragraph(f"<b>{audit['cleaned_delivered_orders_pre_launch']:,}</b> pre-launch + <b>{audit['cleaned_delivered_orders_post_launch']:,}</b> post-launch (29,343 Night / 144,383 Day).", s_cell)],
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
                    ("PADDING", (0, 0), (-1, -1), 4.2),
                ]
            )
        )
        story.append(audit_tbl)
        story.append(Spacer(1, 6))

        story.append(Paragraph("2. Complete Answers to All 12 Core Questions", s_h2))
        human_q_text = {
            "Q6": "Night: -₹24.36/order | Day: +₹94.88/order (if refunds incur 100% spoilage: Night -₹34.44, Day +₹86.76)",
            "Q7": "Hyderabad (-₹54.67/order primary; -₹63.64 spoilage sensitivity), closely followed by Gurugram (-₹53.49/order)",
            "Q10": "3,702 duplicate rows removed (3,685 non-test + 17 test; 0 financial conflicts)",
            "Q11": "102,224 raw rows stamped in UTC (100% legacy POS logs shifted +05:30 to IST)",
        }
        q_rows = [
            [
                Paragraph("#", s_cell_hdr),
                Paragraph("Question", s_cell_hdr),
                Paragraph("Verified Result", s_cell_hdr),
                Paragraph("SQL Query File", s_cell_hdr),
            ]
        ]
        for a in answers:
            qid = a["question_id"]
            ans_str = human_q_text.get(qid, a["answer"])
            sql_ref = a["sql_ref"].split("::")[0]
            if qid in ("Q10", "Q11"):
                sql_ref = "sql/cleaning.sql + kpis.sql"
            q_rows.append(
                [
                    Paragraph(f"<b>{qid}</b>", s_cell),
                    Paragraph(_rich(a["question"]), s_cell),
                    Paragraph(_rich(ans_str), s_cell),
                    Paragraph(f"<font name='{FONT_MONO}' size='6.4'>{html.escape(sql_ref)}</font>", s_cell),
                ]
            )
        q_tbl = Table(q_rows, colWidths=[W * 0.068, W * 0.282, W * 0.425, W * 0.225])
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
        story.append(Spacer(1, 5))
        story.append(
            Paragraph(
                "<font color='#047857'><b>SQL Parity Check:</b></font> Every metric in Q1–Q12 above reproduces directly from the standalone repository queries (<font name='DejaVuMono' size='6.7'>sql/cleaning.sql</font>, <font name='DejaVuMono' size='6.7'>sql/kpis.sql</font>, <font name='DejaVuMono' size='6.7'>sql/profitability.sql</font>, <font name='DejaVuMono' size='6.7'>sql/experiment.sql</font>), matching the Python pipeline across 316,981 delivered orders, ₹95,121,024.41 post-launch Net GMV, and ₹2,060,800 across 896 store-nights.",
                s_cell,
            )
        )
        story.append(PageBreak())

        # ================= PAGE 3: UNIT ECONOMICS & CITY PERFORMANCE =================
        story.append(Paragraph("3. Night vs. Day Economics Across Cities (Q6, Q7, Q2)", s_h2))
        story.append(
            Paragraph(
                "Using the supplied cost parameters, Net Revenue captures Zippto's 22% take rate on Net GMV less discounts plus collected delivery fees. From there we deduct hourly rider pay (₹58.00 overnight vs ₹34.81 daytime average), ₹7.00 per order in packaging, and ₹2,300 per store-night across all 16 night-enabled stores (896 store-nights = ₹2,060,800; zero store-nights had zero orders). Under the stricter spoilage sensitivity where 100% of refunded merchandise value is absorbed, night contribution widens to -₹34.44 per order.",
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
                [Paragraph("<b>Net Revenue (Primary)</b>", s_cell), Paragraph(f"<b>{_fmt_inr(night_r['net_revenue_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(night_r['net_revenue_a']/int(night_r['delivered_orders']))}</b>", s_num), Paragraph(f"<b>{_fmt_inr(day_r['net_revenue_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(day_r['net_revenue_a']/int(day_r['delivered_orders']))}</b>", s_num)],
                [Paragraph("Rider Payout + Packaging (₹7)", s_cell), Paragraph(_fmt_inr(-(night_r["rider_cost_inr"] + night_r["packaging_cost_inr"])), s_num), Paragraph("-₹65.00", s_num), Paragraph(_fmt_inr(-(day_r["rider_cost_inr"] + day_r["packaging_cost_inr"])), s_num), Paragraph(_fmt_inr(-(day_r["rider_cost_inr"] + day_r["packaging_cost_inr"]) / int(day_r["delivered_orders"])), s_num)],
                [Paragraph("Fixed Night Store Rent (896 Nights)", s_cell), Paragraph(_fmt_inr(-night_r["night_store_cost_inr"]), s_num), Paragraph(_fmt_inr(-night_r["night_store_cost_inr"] / int(night_r["delivered_orders"])), s_num), Paragraph("₹0.00", s_num), Paragraph("₹0.00", s_num)],
                [Paragraph("<b>Contribution Margin (Primary)</b>", s_cell), Paragraph(f"<b>{_fmt_inr(night_r['contribution_margin_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(night_r['cm_per_order_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(day_r['contribution_margin_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(day_r['cm_per_order_a'])}</b>", s_num)],
                [Paragraph("<i>Full Refund Spoilage Sensitivity</i>", s_cell), Paragraph(f"<i>{_fmt_inr(night_r['contribution_margin_b'])}</i>", s_num), Paragraph(f"<i>{_fmt_inr(night_r['cm_per_order_b'])}</i>", s_num), Paragraph(f"<i>{_fmt_inr(day_r['contribution_margin_b'])}</i>", s_num), Paragraph(f"<i>{_fmt_inr(day_r['cm_per_order_b'])}</i>", s_num)],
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
                    ("PADDING", (0, 0), (-1, -1), 3.7),
                ]
            )
        )
        story.append(ue_tbl)
        story.append(Spacer(1, 5))

        gmv_map = city_gmv_df.set_index("city")[["net_gmv", "city_rank"]].to_dict("index")
        c_rows = [
            [
                Paragraph("City", s_cell_hdr),
                Paragraph("Post-Launch Net GMV (Q2)", s_num_hdr),
                Paragraph("Night Orders", s_num_hdr),
                Paragraph("Ord / Night", s_num_hdr),
                Paragraph("AOV", s_num_hdr),
                Paragraph("Store / Ord", s_num_hdr),
                Paragraph("Var CM / Ord", s_num_hdr),
                Paragraph("Net CM / Ord", s_num_hdr),
                Paragraph("BEP / Night", s_num_hdr),
            ]
        ]
        for r in city_prof.itertuples():
            g_info = gmv_map.get(r.city, {})
            c_rows.append(
                [
                    Paragraph(f"<b>{r.city}</b>", s_cell),
                    Paragraph(f"#{int(g_info.get('city_rank', 0))} {_fmt_inr(float(g_info.get('net_gmv', 0.0)), 0)}", s_num),
                    Paragraph(f"{int(r.delivered_orders):,}", s_num),
                    Paragraph(f"{r.orders_per_store_night:.1f}", s_num),
                    Paragraph(_fmt_inr(r.aov), s_num),
                    Paragraph(_fmt_inr(r.night_store_cost_per_order), s_num),
                    Paragraph(_fmt_inr(r.variable_cm_per_order_a, 2, signed=True), s_num),
                    Paragraph(f"<b>{_fmt_inr(r.cm_per_order_a)}</b>", s_num),
                    Paragraph(f"{r.breakeven_orders_per_store_night_a:.1f}", s_num),
                ]
            )
        c_tbl = Table(c_rows, colWidths=[W * 0.12, W * 0.165, W * 0.095, W * 0.09, W * 0.095, W * 0.10, W * 0.115, W * 0.115, W * 0.105])
        c_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PAPER]),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.4, HAIRLINE),
                    ("PADDING", (0, 0), (-1, -1), 3.7),
                ]
            )
        )
        story.append(c_tbl)
        story.append(Spacer(1, 5))
        story.append(
            Paragraph(
                "Late-night ordering peaks early: 71.9% of night orders come in between 00:00 and 01:59 IST (41.9% in the midnight hour and 30.0% between 01:00 and 01:59), dropping off to 18.1% at 02:00 and just 10.1% in the final hour before 04:00. Night on-time delivery hits 80.31% against a 15-minute promise (versus 66.58% against 10 minutes during the day), though cancellations (4.10%) and refunds (2.72%) run meaningfully higher overnight.",
                s_body,
            )
        )
        story.append(PageBreak())

        # ================= PAGE 4: EXPERIMENT, COHORTS & SCENARIOS =================
        story.append(Paragraph("4. Free-Delivery Test &amp; Alternative Operating Plans (Q12 &amp; Q8)", s_h2))
        story.append(Image(str(chart2_path), width=W, height=W * (2.55 / 9.2)))
        story.append(Spacer(1, 5))

        exp_tbl = Table(
            [
                [
                    Paragraph("Experiment Readout (42,000 Assigned Users)", s_cell_hdr),
                    Paragraph(f"Control (₹25 Fee, N={int(ctrl_r['assigned_users']):,})", s_cell_hdr),
                    Paragraph(f"Free Delivery (₹0 Fee, N={int(free_r['assigned_users']):,})", s_cell_hdr),
                    Paragraph("Measured Difference", s_cell_hdr),
                ],
                [
                    Paragraph("<b>Night Orders / Assigned User (ITT)</b>", s_cell),
                    Paragraph(f"{ctrl_r['night_orders_per_user']:.4f} ({int(ctrl_r['total_night_orders']):,} orders)", s_cell),
                    Paragraph(f"{free_r['night_orders_per_user']:.4f} ({int(free_r['total_night_orders']):,} orders)", s_cell),
                    Paragraph("<b>+0.0966 (+14.85%)</b>, 95% CI [0.067, 0.126], p = 1.66e-10", s_cell),
                ],
                [
                    Paragraph("Share Placing ≥ 1 Night Order", s_cell),
                    Paragraph(f"{ctrl_r['conversion_rate_pct']:.2f}% ({int(ctrl_r['night_buyers']):,} buyers)", s_cell),
                    Paragraph(f"{free_r['conversion_rate_pct']:.2f}% ({int(free_r['night_buyers']):,} buyers)", s_cell),
                    Paragraph("+0.35 pp (p = 0.377) — driven by repeat buyers, not new conversion", s_cell),
                ],
                [
                    Paragraph("Pre-Launch Balance &amp; Day Halo", s_cell),
                    Paragraph(f"Pre: {ctrl_r['pre_launch_orders_per_user']:.4f} | Day: {ctrl_r['post_day_orders_per_user']:.4f}", s_cell),
                    Paragraph(f"Pre: {free_r['pre_launch_orders_per_user']:.4f} | Day: {free_r['post_day_orders_per_user']:.4f}", s_cell),
                    Paragraph("Pre-balance p = 0.826 (even split); Day halo p = 0.275 (none)", s_cell),
                ],
                [
                    Paragraph("<b>Total Variable Contribution Margin</b>", s_cell),
                    Paragraph(f"<b>{_fmt_inr(ctrl_r['total_variable_cm_a'])}</b> ({_fmt_inr(ctrl_r['variable_cm_a_per_user'])}/user)", s_cell),
                    Paragraph(f"<b>{_fmt_inr(free_r['total_variable_cm_a'])}</b> ({_fmt_inr(free_r['variable_cm_a_per_user'])}/user)", s_cell),
                    Paragraph("<b>-₹261,129.63 (-₹12.73/user, p = 7.31e-54) — margin-dilutive</b>", s_cell),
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
                    ("PADDING", (0, 0), (-1, -1), 3.7),
                ]
            )
        )
        story.append(exp_tbl)
        story.append(Spacer(1, 5))

        scenario_labels = [
            "Observed 8-Week Baseline",
            "End Free Delivery Across All 4 Cities",
            "Focus Bengaluru & Mumbai (3 Hubs Each, Paid ₹25 Fee)",
            "Optimistic: 2 Hubs/City + ₹29 Fee + 10% Higher Basket",
            "Downside: +15% Rider Pay, -10% Volume (Waiver Kept)",
        ]
        s_rows = [
            [
                Paragraph("Operating Plan Scenario (Hypothetical Assumptions)", s_cell_hdr),
                Paragraph("Cities", s_cell_hdr),
                Paragraph("Orders (8W)", s_num_hdr),
                Paragraph("8W CM (₹)", s_num_hdr),
                Paragraph("CM / Ord", s_num_hdr),
                Paragraph("BEP Ord/N", s_num_hdr),
            ]
        ]
        for idx, r in enumerate(presets.itertuples()):
            c_lbl = "All 4 Cities" if "Gurugram" in str(r.cities) else "BEN + MUM"
            lbl = scenario_labels[idx] if idx < len(scenario_labels) else str(r.scenario_name)
            s_rows.append(
                [
                    Paragraph(lbl, s_cell),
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
                    ("PADDING", (0, 0), (-1, -1), 3.7),
                ]
            )
        )
        story.append(s_tbl)
        story.append(Spacer(1, 6))

        story.append(Paragraph("5. Repeat Behaviour &amp; What Remains Unproven", s_h2))
        story.append(
            Paragraph(
                "Roughly one user in five (8,968 of 42,000, or 21.35%) tried midnight delivery over the eight-week launch window, and 7,687 ordered twice or more (<b>85.72%</b> repeat rate). The top 20% of night buyers account for <b>37.99%</b> of midnight GMV (33.97% of orders), while 925 frequent shoppers (6+ orders) drive 20.92% of night volume. Outside midnight hours, however, night buyers place daytime orders at virtually the exact same rate as day-only customers (3.439 vs 3.437 orders), indicating a distinct late-night occasion rather than cross-day habit spillover.",
                s_body,
            )
        )
        story.append(
            Paragraph(
                "A few gaps remain outside the operational files. Because dark-store rent (₹2,300/store-night) is billed flat without hourly staffing splits, exact cost savings from shutting stores after 02:00 IST need on-ground validation. Corporate overhead, marketing acquisition spend, and item-level margin mix are not part of this extract, and customer elasticity above a ₹25 delivery fee has not yet been live-tested.",
                s_body,
            )
        )

        doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return out_path


if __name__ == "__main__":
    dest = PROJECT_ROOT / "reports" / "NightOwl_Intelligence_CFO_Report.pdf"
    build_pdf(dest)
    print(f"Generated {dest} ({dest.stat().st_size:,} bytes)")
