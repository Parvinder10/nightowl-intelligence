"""Generate publication-grade PDF report with 1-page standalone CFO Memo on Page 1."""

from __future__ import annotations

import html
import json
import os
import re
import sys
from pathlib import Path

import matplotlib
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

# Editorial palette aligned with NightOwl Intelligence
INK = colors.HexColor("#142238")
NAVY = colors.HexColor("#1D3454")
COBALT = colors.HexColor("#345FE3")
PORCELAIN = colors.HexColor("#F3EEE3")
PAPER = colors.HexColor("#FCFBF8")
GOLD = colors.HexColor("#D4B779")
CORAL = colors.HexColor("#C04B42")
FOREST = colors.HexColor("#24634C")
SLATE = colors.HexColor("#475569")
LIGHT_BORDER = colors.HexColor("#CBD5E1")
SOFT_BG = colors.HexColor("#F8FAFC")


def _register_fonts() -> tuple[str, str, str]:
    """Register cross-platform DejaVu TTF fonts bundled with matplotlib for full ₹/Unicode support."""
    ttf_dir = Path(matplotlib.__file__).resolve().parent / "mpl-data" / "fonts" / "ttf"
    regular = ttf_dir / "DejaVuSans.ttf"
    bold = ttf_dir / "DejaVuSans-Bold.ttf"
    italic = ttf_dir / "DejaVuSans-Oblique.ttf"
    bold_italic = ttf_dir / "DejaVuSans-BoldOblique.ttf"
    mono = ttf_dir / "DejaVuSansMono.ttf"
    if regular.exists() and bold.exists() and mono.exists():
        pdfmetrics.registerFont(TTFont("DejaVu", str(regular)))
        pdfmetrics.registerFont(TTFont("DejaVu-Bold", str(bold)))
        pdfmetrics.registerFont(TTFont("DejaVu-Italic", str(italic if italic.exists() else regular)))
        pdfmetrics.registerFont(TTFont("DejaVu-BoldItalic", str(bold_italic if bold_italic.exists() else bold)))
        pdfmetrics.registerFont(TTFont("DejaVuMono", str(mono)))
        registerFontFamily(
            "DejaVu",
            normal="DejaVu",
            bold="DejaVu-Bold",
            italic="DejaVu-Italic",
            boldItalic="DejaVu-BoldItalic",
        )
        return "DejaVu", "DejaVu-Bold", "DejaVuMono"
    return "Helvetica", "Helvetica-Bold", "Courier"


FONT_REG, FONT_BOLD, FONT_MONO = _register_fonts()


def _fmt_inr(value: float, decimals: int = 2, signed: bool = False) -> str:
    """Format INR consistently as -₹1,234.56 or +₹1,234.56."""
    sign = ""
    if value < 0:
        sign = "-"
    elif signed and value > 0:
        sign = "+"
    return f"{sign}₹{abs(value):,.{decimals}f}"


def _rich(text: str, mono_size: float = 7.0) -> str:
    """Convert inline `code` spans and escape bare XML entities while preserving ReportLab tags."""
    # Escape ampersands not already forming valid XML entities
    text = re.sub(r"&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);)", "&amp;", text)
    # Render inline backtick identifiers cleanly in monospace
    return re.sub(
        r"`([^`]+)`",
        lambda m: f"<font name='{FONT_MONO}' size='{mono_size}'>{html.escape(m.group(1))}</font>",
        text,
    )


def _footer(canvas, doc):
    canvas.saveState()
    canvas.setFont(FONT_REG, 7.3)
    canvas.setFillColor(SLATE)
    canvas.drawString(
        14 * mm,
        9 * mm,
        "NightOwl Intelligence | Zippto Night Owl Decision Report | Verified Python + DuckDB SQL Pipeline",
    )
    canvas.drawRightString(A4[0] - 14 * mm, 9 * mm, f"Page {doc.page} of 4")
    canvas.restoreState()


def _load_exports():
    exports = PROJECT_ROOT / "data" / "exports"
    proc = PROJECT_ROOT / "data" / "processed"
    answers = json.loads((exports / "challenge_answers.json").read_text(encoding="utf-8"))
    by_id = {a["question_id"]: a for a in answers}
    city_prof = pd.read_csv(exports / "city_night_profitability.csv")
    presets = pd.read_csv(exports / "scenario_presets.csv")
    ai_eval = json.loads((exports / "ai_evaluation_results.json").read_text(encoding="utf-8"))
    audit = json.loads((proc / "cleaning_audit.json").read_text(encoding="utf-8"))
    sql_out = json.loads((exports / "sql_query_outputs.json").read_text(encoding="utf-8"))
    return answers, by_id, city_prof, presets, ai_eval, audit, sql_out


def build_pdf(out_path: Path) -> Path:
    answers, by_id, city_prof, presets, ai_eval, audit, sql_out = _load_exports()
    q6 = sql_out["q6_contribution_margin_night_vs_day"]["records"]
    night_r = next(r for r in q6 if r["daypart"] == "Night")
    day_r = next(r for r in q6 if r["daypart"] == "Day")
    q12 = sql_out["q12_experiment_itt_summary"]["records"]
    ctrl_r = next(r for r in q12 if r["experiment_group"] == "control")
    free_r = next(r for r in q12 if r["experiment_group"] == "free_delivery")

    styles = getSampleStyleSheet()
    s_title = ParagraphStyle(
        "TitleWhite",
        parent=styles["Heading1"],
        fontName=FONT_BOLD,
        fontSize=14.2,
        leading=17.5,
        textColor=PAPER,
        spaceAfter=2,
    )
    s_sub = ParagraphStyle(
        "SubGold",
        parent=styles["Normal"],
        fontName=FONT_REG,
        fontSize=8.0,
        leading=10.5,
        textColor=GOLD,
    )
    s_h2 = ParagraphStyle(
        "H2",
        parent=styles["Heading2"],
        fontName=FONT_BOLD,
        fontSize=10.0,
        leading=12.5,
        textColor=INK,
        spaceBefore=6,
        spaceAfter=3,
    )
    s_body = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontName=FONT_REG,
        fontSize=7.8,
        leading=10.8,
        textColor=colors.HexColor("#1E293B"),
        spaceAfter=3,
    )
    s_cell = ParagraphStyle(
        "Cell",
        parent=styles["Normal"],
        fontName=FONT_REG,
        fontSize=7.0,
        leading=9.2,
        alignment=TA_LEFT,
        textColor=colors.HexColor("#0F172A"),
    )
    s_num = ParagraphStyle(
        "CellNum",
        parent=s_cell,
        alignment=TA_RIGHT,
    )
    s_cell_hdr = ParagraphStyle(
        "CellHdr",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=7.1,
        leading=9.2,
        alignment=TA_LEFT,
        textColor=PAPER,
    )
    s_num_hdr = ParagraphStyle(
        "CellNumHdr",
        parent=s_cell_hdr,
        alignment=TA_RIGHT,
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=A4,
        leftMargin=14 * mm,
        rightMargin=14 * mm,
        topMargin=11 * mm,
        bottomMargin=13 * mm,
        title="NightOwl Intelligence — CFO Decision Memo & Full Report",
        author="Parvinder Kaur",
    )
    W = A4[0] - 28 * mm
    story = []

    # ================= PAGE 1: 1-PAGE STANDALONE CFO MEMO =================
    banner = Table(
        [
            [Paragraph("NIGHTOWL INTELLIGENCE — CFO DECISION MEMORANDUM", s_title)],
            [
                Paragraph(
                    _rich("To: Executive Leadership & CFO  |  Subject: Financial & Experimental Evaluation of Zippto Night Operations (00:00–04:00 IST)"),
                    s_sub,
                )
            ],
        ],
        colWidths=[W],
    )
    banner.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), INK),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, 0), 8),
                ("BOTTOMPADDING", (0, 1), (-1, 1), 8),
            ]
        )
    )
    story.append(banner)
    story.append(Spacer(1, 4.5))

    meta = Table(
        [
            [
                Paragraph(
                    _rich("<b>Dataset Scope:</b> 340,249 raw rows → 316,981 cleaned delivered orders (16 weeks: 2026-08-03 to 2026-11-22 IST)"),
                    s_cell,
                ),
                Paragraph(
                    _rich("<b>Post-Launch Window:</b> 8 weeks (2026-09-28+): 173,726 orders (29,343 Night | 144,383 Day) across 4 cities, 16 night stores"),
                    s_cell,
                ),
            ]
        ],
        colWidths=[W * 0.49, W * 0.51],
    )
    meta.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), SOFT_BG),
                ("BOX", (0, 0), (-1, -1), 0.5, LIGHT_BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, LIGHT_BORDER),
                ("PADDING", (0, 0), (-1, -1), 4.5),
            ]
        )
    )
    story.append(meta)
    story.append(Spacer(1, 4.5))

    verdict = Table(
        [
            [
                Paragraph(
                    _rich(
                        "<b>EXECUTIVE VERDICT — TARGETED RESTRUCTURING (NOT BLANKET SHUTDOWN, NOT BLANKET SUBSIDY)</b><br/>"
                        f"Night delivery currently loses <b>{_fmt_inr(night_r['cm_per_order_a'])}/order</b> "
                        f"(<b>{_fmt_inr(night_r['contribution_margin_a'], 0)}</b> over 8 weeks; Method B shrinkage sensitivity: "
                        f"<b>{_fmt_inr(night_r['cm_per_order_b'])}/order</b>) vs Day's <b>{_fmt_inr(day_r['cm_per_order_a'], 2, signed=True)}/order</b>. "
                        "However, night baskets earn <b>+₹45.87/order</b> variable margin before fixed store costs (+₹59.13 when the ₹25 fee is paid). "
                        "Losses stem from ₹2,300/store-night fixed overhead in low-density cities (Hyderabad -₹54.67/ord; Gurugram -₹53.49/ord) and a margin-destroying free-delivery waiver. "
                        "<b>Recommendation:</b> (1) Immediately end the blanket ₹25 free-delivery waiver; (2) Retain and optimize Bengaluru & Mumbai; (3) Consolidate (4→2 stores) or pause Hyderabad & Gurugram."
                    ),
                    s_body,
                )
            ]
        ],
        colWidths=[W],
    )
    verdict.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), PORCELAIN),
                ("LINEBEFORE", (0, 0), (0, -1), 3.5, COBALT),
                ("BOX", (0, 0), (-1, -1), 0.5, GOLD),
                ("PADDING", (0, 0), (-1, -1), 6.5),
            ]
        )
    )
    story.append(verdict)
    story.append(Spacer(1, 4.5))

    kpi_tbl = Table(
        [
            [
                Paragraph(
                    _rich("<b>Night CM / Order (Method A)</b><br/><font size='10.5' color='#C04B42'><b>-₹24.36</b></font><br/><font size='6.8'>Total: -₹714,893 | Day: +₹94.88</font>"),
                    s_cell,
                ),
                Paragraph(
                    _rich("<b>Night Variable CM (Pre-Fixed)</b><br/><font size='10.5' color='#24634C'><b>+₹45.87</b></font><br/><font size='6.8'>Control: +₹59.13 | Free Del: +₹34.43</font>"),
                    s_cell,
                ),
                Paragraph(
                    _rich("<b>Free-Delivery RCT Lift (ITT)</b><br/><font size='10.5' color='#345FE3'><b>+14.85%</b></font><br/><font size='6.8'>p = 1.66e-10 | Margin ROI: -₹261,130</font>"),
                    s_cell,
                ),
                Paragraph(
                    _rich("<b>Worst City (Hyderabad)</b><br/><font size='10.5' color='#C04B42'><b>-₹54.67/ord</b></font><br/><font size='6.8'>22.6 ord/store-night vs 48.8 BEP</font>"),
                    s_cell,
                ),
            ]
        ],
        colWidths=[W / 4.0] * 4,
    )
    kpi_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), PAPER),
                ("BOX", (0, 0), (-1, -1), 0.6, LIGHT_BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.6, LIGHT_BORDER),
                ("PADDING", (0, 0), (-1, -1), 5.5),
            ]
        )
    )
    story.append(kpi_tbl)

    story.append(Paragraph("Why CFO Concern Is Valid & Why Growth's Habit Hypothesis Fails", s_h2))
    ev_tbl = Table(
        [
            [
                Paragraph(_rich("Evidence Pillar"), s_cell_hdr),
                Paragraph(_rich("Verified Quantitative Finding (Verified against DuckDB SQL)"), s_cell_hdr),
                Paragraph(_rich("Decision Implication"), s_cell_hdr),
            ],
            [
                Paragraph(_rich("<b>1. Fixed Overhead Dilution</b>"), s_cell),
                Paragraph(
                    _rich("896 store-nights × ₹2,300 = ₹2,060,800 (₹70.23/ord). Bengaluru hits 45.0 ord/night (-₹4.69/ord); Hyderabad (22.6) & Gurugram (23.4) pay ₹98–102/ord overhead."),
                    s_cell,
                ),
                Paragraph(
                    _rich("Bengaluru & Mumbai clear break-even (~38.8 ord/night) once paid delivery is restored; Tier-2 cities require store consolidation."),
                    s_cell,
                ),
            ],
            [
                Paragraph(_rich("<b>2. Free-Delivery RCT (42K Users)</b>"), s_cell),
                Paragraph(
                    _rich("Free delivery lifted orders/user from 0.6501 to 0.7467 (+14.85%), but barely moved conversion (21.53% vs 21.18%) and surrendered ₹393,850 in waived fees."),
                    s_cell,
                ),
                Paragraph(
                    _rich("Total variable margin fell from ₹803,518 (control) to ₹542,389 (free delivery). Ending blanket waivers recovers ~₹272K/8W."),
                    s_cell,
                ),
            ],
            [
                Paragraph(_rich("<b>3. Habit & Spillover Check</b>"), s_cell),
                Paragraph(
                    _rich("Night repeat rate is 85.72% (8 weeks), but weekly night orders dropped -10.3% (W9: 3,946 → W16: 3,538) and RCT daytime order spillover was null (p = 0.275)."),
                    s_cell,
                ),
                Paragraph(
                    _rich("No causal proof of daytime habit creation; short-window repeat purchasing reflects a 21.35% night-owl niche, not cross-daypart lift."),
                    s_cell,
                ),
            ],
            [
                Paragraph(_rich("<b>4. Uncertainties & Gaps</b>"), s_cell),
                Paragraph(
                    _rich("Cost sheet lacks hourly labor split (02:00–04:00 is 28.2% of night volume) and refund shrinkage recovery split (Method B lowers CM to -₹34.44/ord)."),
                    s_cell,
                ),
                Paragraph(
                    _rich("Field-test 03:00–04:00 closure & ₹599+ basket threshold waivers before expanding night dark-store count."),
                    s_cell,
                ),
            ],
        ],
        colWidths=[W * 0.22, W * 0.44, W * 0.34],
    )
    ev_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [PAPER, SOFT_BG]),
                ("BOX", (0, 0), (-1, -1), 0.5, LIGHT_BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, LIGHT_BORDER),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 4.2),
            ]
        )
    )
    story.append(ev_tbl)

    story.append(Paragraph("30 / 60 / 90-Day CFO Execution Roadmap", s_h2))
    road_tbl = Table(
        [
            [
                Paragraph(
                    _rich("<b>Days 1–30 (Stop Leakage):</b> End blanket ₹25 free-delivery waiver across all cities; retain Bengaluru & Mumbai on paid ₹25 fee; launch controlled A/B test on ₹599+ minimum-order fee waivers."),
                    s_cell,
                ),
                Paragraph(
                    _rich("<b>Days 31–60 (Restructure Footprint):</b> Consolidate Hyderabad & Gurugram from 4 to 2 central night-hub stores (or pause); pilot closing 03:00–04:00 IST (10.1% of orders) and audit night picking to narrow the 2.72% vs 1.81% refund gap."),
                    s_cell,
                ),
                Paragraph(
                    _rich("<b>Days 61–90 (Scale Gate):</b> Audit 16-week post-launch cohorts and store-night P&L; re-enable additional dark stores only in zones sustaining ≥ 40 orders/store-night at positive contribution margin."),
                    s_cell,
                ),
            ]
        ],
        colWidths=[W / 3.0] * 3,
    )
    road_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), SOFT_BG),
                ("BOX", (0, 0), (-1, -1), 0.5, LIGHT_BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, LIGHT_BORDER),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 4.8),
            ]
        )
    )
    story.append(road_tbl)
    story.append(PageBreak())

    # ================= PAGE 2: DATA FORENSICS & ALL 12 CHALLENGE ANSWERS =================
    story.append(Paragraph(_rich("Section 1 — Data Forensics & Cleaning Audit (340,249 Raw → 316,981 Delivered)"), s_h2))
    story.append(
        Paragraph(
            _rich(
                f"Raw `orders.csv` ({audit['raw_rows']:,} rows, 16 weeks: 2026-08-03 to 2026-11-22 IST) contained mixed UTC (`legacy_pos`) and IST (`app`) timestamps, "
                "13 city spelling variants, QA test records (`C_TEST_QA`), duplicate `order_id`s, and `-R` refund rows stamped exactly +6.0 hours after parent orders."
            ),
            s_body,
        )
    )
    audit_tbl = Table(
        [
            [
                Paragraph("Cleaning Step / Forensic Check", s_cell_hdr),
                Paragraph("Count", s_num_hdr),
                Paragraph("Forensic Detail & Justification", s_cell_hdr),
            ],
            [
                Paragraph(_rich("Raw `orders.csv` rows"), s_cell),
                Paragraph(f"{audit['raw_rows']:,}", s_num),
                Paragraph(_rich("102,224 UTC (`legacy_pos`, `'Z'`) + 238,025 local IST (`app`). Hourly closure at 04–06 IST proves UTC+05:30 alignment."), s_cell),
            ],
            [
                Paragraph(_rich("Duplicates removed (Q10)"), s_cell),
                Paragraph(f"-{audit['duplicate_rows_removed']:,}", s_num),
                Paragraph(
                    _rich(f"{audit['exact_duplicate_rows']:,} exact + {audit['normalized_equivalent_duplicate_rows']:,} city/UTC-normalized equivalents; 0 true financial conflicts ({audit['duplicate_non_test_rows']:,} non-test + {audit['duplicate_test_rows']} test)."),
                    s_cell,
                ),
            ],
            [
                Paragraph(_rich("QA test orders excluded"), s_cell),
                Paragraph(f"-{audit['unique_test_orders_removed']:,}", s_num),
                Paragraph(_rich("`is_test=True`, `customer_id=C_TEST_QA`, `T...` IDs (contains all 171 cases where `discount > gmv`)."), s_cell),
            ],
            [
                Paragraph(_rich("Cancelled orders excluded"), s_cell),
                Paragraph(f"-{audit['cancelled_orders_excluded']:,}", s_num),
                Paragraph(_rich("Excluded from delivered KPIs per brief; tracked for diagnostics (4.10% night cancellation vs 2.49% day)."), s_cell),
            ],
            [
                Paragraph(_rich("Refund rows linked 1:1"), s_cell),
                Paragraph(f"{audit['refund_rows_linked']:,}", s_num),
                Paragraph(_rich("Every `-R` row stamped +6.0h after parent `DELIVERED` order (preventing 2,946 evening refunds from polluting night refund rate)."), s_cell),
            ],
            [
                Paragraph(_rich("<b>Final delivered orders (Q1)</b>"), s_cell),
                Paragraph(f"<b>{audit['cleaned_delivered_orders_16w']:,}</b>", s_num),
                Paragraph(
                    _rich(f"{audit['cleaned_delivered_orders_pre_launch']:,} pre-launch (W1–W8) + {audit['cleaned_delivered_orders_post_launch']:,} post-launch ({audit['post_launch_night_orders']:,} Night / {audit['post_launch_day_orders']:,} Day). 8/8 SQL parity PASS."),
                    s_cell,
                ),
            ],
        ],
        colWidths=[W * 0.25, W * 0.12, W * 0.63],
    )
    audit_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), INK),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [PAPER, SOFT_BG]),
                ("BOX", (0, 0), (-1, -1), 0.5, LIGHT_BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, LIGHT_BORDER),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 3.8),
            ]
        )
    )
    story.append(audit_tbl)
    story.append(Spacer(1, 5))

    story.append(Paragraph("Section 2 — All 12 Mandatory Competition Questions (Matched 1:1 to DuckDB SQL)", s_h2))
    q_rows = [
        [
            Paragraph("ID", s_cell_hdr),
            Paragraph("Business Question", s_cell_hdr),
            Paragraph("Verified Answer", s_cell_hdr),
            Paragraph("SQL Query Ref", s_cell_hdr),
        ]
    ]
    for a in answers:
        sql_ref = a["sql_ref"].replace("sql/", "")
        if "::" in sql_ref:
            sql_file, sql_name = sql_ref.split("::", 1)
            sql_html = f"<font name='{FONT_MONO}' size='5.8'>{html.escape(sql_file)}<br/>{html.escape(sql_name)}</font>"
        else:
            sql_html = f"<font name='{FONT_MONO}' size='5.8'>{html.escape(sql_ref)}</font>"
        q_rows.append(
            [
                Paragraph(f"<b>{a['question_id']}</b>", s_cell),
                Paragraph(_rich(a["question"]), s_cell),
                Paragraph(_rich(a["answer"]), s_cell),
                Paragraph(sql_html, s_cell),
            ]
        )
    q_tbl = Table(q_rows, colWidths=[W * 0.055, W * 0.25, W * 0.415, W * 0.28])
    q_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [PAPER, SOFT_BG]),
                ("BOX", (0, 0), (-1, -1), 0.5, LIGHT_BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, LIGHT_BORDER),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 3.3),
            ]
        )
    )
    story.append(q_tbl)
    story.append(PageBreak())

    # ================= PAGE 3: UNIT ECONOMICS & CITY COMPARISON =================
    story.append(Paragraph("Section 3 — Night vs Day Contribution Margin & Cost Allocation (Q6)", s_h2))
    story.append(
        Paragraph(
            _rich(
                "Per `cost_sheet.json` and `cost_rider_by_hour.csv`, primary accounting (Method A) sets Net Revenue = 22% × (Net GMV − Discount) + Delivery Fee, "
                "deducting hourly rider pay (₹58 at 00–03 IST vs ₹34.81 blended day), ₹7 packaging/order, and ₹2,300/store-night across a complete 16-store × 56-night spine "
                "(896 store-nights = ₹2,060,800; 0 zero-order store-nights observed). Method B deducts 100% of refunds as unrecovered shrinkage sensitivity."
            ),
            s_body,
        )
    )
    n_ord = int(night_r["delivered_orders"])
    d_ord = int(day_r["delivered_orders"])
    ue_tbl = Table(
        [
            [
                Paragraph(_rich("P&L Line Item (Post-Launch W9–W16)"), s_cell_hdr),
                Paragraph("Night Total (₹)", s_num_hdr),
                Paragraph("Night / Order", s_num_hdr),
                Paragraph("Day Total (₹)", s_num_hdr),
                Paragraph("Day / Order", s_num_hdr),
            ],
            [Paragraph("Delivered Orders", s_cell), Paragraph(f"{n_ord:,}", s_num), Paragraph("—", s_num), Paragraph(f"{d_ord:,}", s_num), Paragraph("—", s_num)],
            [Paragraph("Gross GMV", s_cell), Paragraph(_fmt_inr(night_r["gmv"]), s_num), Paragraph(_fmt_inr(night_r["gmv"] / n_ord), s_num), Paragraph(_fmt_inr(day_r["gmv"]), s_num), Paragraph(_fmt_inr(day_r["gmv"] / d_ord), s_num)],
            [Paragraph("Refunded GMV (Parent-Linked)", s_cell), Paragraph(_fmt_inr(-night_r["refunded_gmv"]), s_num), Paragraph(f"{_fmt_inr(-night_r['refunded_gmv']/n_ord)} (2.72%)", s_num), Paragraph(_fmt_inr(-day_r["refunded_gmv"]), s_num), Paragraph(f"{_fmt_inr(-day_r['refunded_gmv']/d_ord)} (1.81%)", s_num)],
            [Paragraph("Discounts", s_cell), Paragraph(_fmt_inr(-night_r["discount"]), s_num), Paragraph(_fmt_inr(-night_r["discount"] / n_ord), s_num), Paragraph(_fmt_inr(-day_r["discount"]), s_num), Paragraph(_fmt_inr(-day_r["discount"] / d_ord), s_num)],
            [Paragraph("Delivery Fees Collected", s_cell), Paragraph(_fmt_inr(night_r["delivery_fee"]), s_num), Paragraph(_fmt_inr(night_r["delivery_fee"] / n_ord), s_num), Paragraph(_fmt_inr(day_r["delivery_fee"]), s_num), Paragraph(_fmt_inr(day_r["delivery_fee"] / d_ord), s_num)],
            [Paragraph("<b>Net Revenue (Method A)</b>", s_cell), Paragraph(f"<b>{_fmt_inr(night_r['net_revenue_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(night_r['net_revenue_a']/n_ord)}</b>", s_num), Paragraph(f"<b>{_fmt_inr(day_r['net_revenue_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(day_r['net_revenue_a']/d_ord)}</b>", s_num)],
            [Paragraph("Rider Payout", s_cell), Paragraph(_fmt_inr(-night_r["rider_cost_inr"]), s_num), Paragraph("-₹58.00", s_num), Paragraph(_fmt_inr(-day_r["rider_cost_inr"]), s_num), Paragraph(_fmt_inr(-day_r["rider_cost_inr"] / d_ord), s_num)],
            [Paragraph("Packaging Cost", s_cell), Paragraph(_fmt_inr(-night_r["packaging_cost_inr"]), s_num), Paragraph("-₹7.00", s_num), Paragraph(_fmt_inr(-day_r["packaging_cost_inr"]), s_num), Paragraph("-₹7.00", s_num)],
            [Paragraph("Fixed Night Store Cost (896 Store-Nights)", s_cell), Paragraph(_fmt_inr(-night_r["night_store_cost_inr"]), s_num), Paragraph(_fmt_inr(-night_r["night_store_cost_inr"] / n_ord), s_num), Paragraph("₹0.00", s_num), Paragraph("₹0.00", s_num)],
            [Paragraph("<b>Contribution Margin (Method A)</b>", s_cell), Paragraph(f"<b>{_fmt_inr(night_r['contribution_margin_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(night_r['cm_per_order_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(day_r['contribution_margin_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(day_r['cm_per_order_a'])}</b>", s_num)],
            [Paragraph("<i>Sensitivity: Contribution Margin (Method B)</i>", s_cell), Paragraph(f"<i>{_fmt_inr(night_r['contribution_margin_b'])}</i>", s_num), Paragraph(f"<i>{_fmt_inr(night_r['cm_per_order_b'])}</i>", s_num), Paragraph(f"<i>{_fmt_inr(day_r['contribution_margin_b'])}</i>", s_num), Paragraph(f"<i>{_fmt_inr(day_r['cm_per_order_b'])}</i>", s_num)],
        ],
        colWidths=[W * 0.34, W * 0.17, W * 0.16, W * 0.17, W * 0.16],
    )
    ue_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), INK),
                ("BACKGROUND", (0, 10), (-1, 10), PORCELAIN),
                ("ROWBACKGROUNDS", (0, 1), (-1, 9), [PAPER, SOFT_BG]),
                ("BOX", (0, 0), (-1, -1), 0.5, LIGHT_BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, LIGHT_BORDER),
                ("PADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(ue_tbl)
    story.append(Spacer(1, 6))

    story.append(Paragraph(_rich("Section 4 — City Night Economics & Density Decomposition (Q7 & Q2)"), s_h2))
    c_rows = [
        [
            Paragraph("City", s_cell_hdr),
            Paragraph("Night Orders", s_num_hdr),
            Paragraph("Ord / Night", s_num_hdr),
            Paragraph("Night AOV", s_num_hdr),
            Paragraph("Store / Ord", s_num_hdr),
            Paragraph("Var CM / Ord", s_num_hdr),
            Paragraph("CM / Ord (A)", s_num_hdr),
            Paragraph("Total Night CM (A)", s_num_hdr),
            Paragraph("BEP Ord/N", s_num_hdr),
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
    c_tbl = Table(c_rows, colWidths=[W * 0.125, W * 0.105, W * 0.095, W * 0.105, W * 0.105, W * 0.115, W * 0.11, W * 0.145, W * 0.095])
    c_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [PAPER, SOFT_BG]),
                ("BOX", (0, 0), (-1, -1), 0.5, LIGHT_BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, LIGHT_BORDER),
                ("PADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(c_tbl)
    story.append(Spacer(1, 5))
    story.append(
        Paragraph(
            _rich(
                "<b>Hourly Concentration & Operational Diagnostics:</b> 71.9% of night volume occurs before 02:00 IST (00:00: 41.9%; 01:00: 30.0%; 02:00: 18.1%; 03:00: 10.1%). "
                "Night on-time delivery (80.31% on a 15m SLA) exceeds Day (66.58% on a 10m SLA), yet night cancellation rate (4.10%) and refund rate (2.72%) are 1.65× and 1.50× Day rates."
            ),
            s_body,
        )
    )
    story.append(PageBreak())

    # ================= PAGE 4: EXPERIMENT, CUSTOMER BEHAVIOR, SCENARIOS, AI & LIMITATIONS =================
    story.append(Paragraph("Section 5 — Randomized Free-Delivery Experiment (Intention-to-Treat, Q12)", s_h2))
    exp_tbl = Table(
        [
            [
                Paragraph("Experiment Metric (All 42,000 Assigned Users)", s_cell_hdr),
                Paragraph(f"Control (₹25 Fee, N={int(ctrl_r['assigned_users']):,})", s_cell_hdr),
                Paragraph(f"Free Delivery (₹0 Fee, N={int(free_r['assigned_users']):,})", s_cell_hdr),
                Paragraph("Lift / Statistical Verdict", s_cell_hdr),
            ],
            [
                Paragraph("<b>Night Orders / Assigned User (Primary ITT)</b>", s_cell),
                Paragraph(f"{ctrl_r['night_orders_per_user']:.4f} ({int(ctrl_r['total_night_orders']):,} orders)", s_cell),
                Paragraph(f"{free_r['night_orders_per_user']:.4f} ({int(free_r['total_night_orders']):,} orders)", s_cell),
                Paragraph("<b>+0.0966 (+14.85%)</b>, 95% CI [0.067, 0.126], Welch p = 1.66e-10", s_cell),
            ],
            [
                Paragraph("Buyer Conversion (≥ 1 Night Order)", s_cell),
                Paragraph(f"{ctrl_r['conversion_rate_pct']:.2f}% ({int(ctrl_r['night_buyers']):,} buyers)", s_cell),
                Paragraph(f"{free_r['conversion_rate_pct']:.2f}% ({int(free_r['night_buyers']):,} buyers)", s_cell),
                Paragraph("+0.35 pp (p = 0.376, NS) — lift came from repeat frequency, not acquisition", s_cell),
            ],
            [
                Paragraph(_rich("Pre-Launch Balance & Day Spillover"), s_cell),
                Paragraph(f"Pre: {ctrl_r['pre_launch_orders_per_user']:.4f} | Post Day: {ctrl_r['post_day_orders_per_user']:.4f}", s_cell),
                Paragraph(f"Pre: {free_r['pre_launch_orders_per_user']:.4f} | Post Day: {free_r['post_day_orders_per_user']:.4f}", s_cell),
                Paragraph("Pre-balance p = 0.826 (clean); Day spillover p = 0.275 (no habit halo)", s_cell),
            ],
            [
                Paragraph("<b>Total Variable Contribution Margin (Method A)</b>", s_cell),
                Paragraph(f"<b>{_fmt_inr(ctrl_r['total_variable_cm_a'])}</b> ({_fmt_inr(ctrl_r['variable_cm_a_per_user'])}/user)", s_cell),
                Paragraph(f"<b>{_fmt_inr(free_r['total_variable_cm_a'])}</b> ({_fmt_inr(free_r['variable_cm_a_per_user'])}/user)", s_cell),
                Paragraph("<b>-₹261,129.63 (-₹12.73/user, p = 2.09e-15) — margin-destructive</b>", s_cell),
            ],
        ],
        colWidths=[W * 0.27, W * 0.22, W * 0.22, W * 0.29],
    )
    exp_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), INK),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [PAPER, SOFT_BG]),
                ("BOX", (0, 0), (-1, -1), 0.5, LIGHT_BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, LIGHT_BORDER),
                ("PADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(exp_tbl)
    story.append(Spacer(1, 5))

    story.append(Paragraph("Section 6 — Hypothetical What-If Scenario Sensitivity (Not Causal Forecasts)", s_h2))
    s_rows = [
        [
            Paragraph("Scenario Assumption", s_cell_hdr),
            Paragraph("Scope", s_cell_hdr),
            Paragraph("Proj. Orders (8W)", s_num_hdr),
            Paragraph("Proj. 8W CM (₹)", s_num_hdr),
            Paragraph("CM / Order", s_num_hdr),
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
    s_tbl = Table(s_rows, colWidths=[W * 0.39, W * 0.125, W * 0.125, W * 0.135, W * 0.115, W * 0.11])
    s_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [PAPER, SOFT_BG]),
                ("BOX", (0, 0), (-1, -1), 0.5, LIGHT_BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, LIGHT_BORDER),
                ("PADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(s_tbl)
    story.append(Spacer(1, 5))

    story.append(Paragraph(_rich("Section 7 — Customer Behaviour, GenAI Grounding & Limitations"), s_h2))
    story.append(
        Paragraph(
            _rich(
                "<b>Customer Behaviour (Q8):</b> 8,968 of 42,000 customers (21.35%) ordered at night; 7,687 placed ≥ 2 orders (<b>85.72%</b> repeat rate). "
                "Top 20% of night buyers drive 40.3% of night GMV. However, night buyers' daytime orders (3.439) match non-night users (3.437), and 8 weeks cannot prove durable multi-quarter retention.<br/><br/>"
                f"<b>AI CFO Copilot & Verification:</b> Powered by 10 controlled analytical tools (`ai/tools.py`) + numeric auditor (`ai/grounding.py`) with zero arbitrary LLM SQL. "
                f"Evaluated across <b>{ai_eval['total_cases']}</b> benchmark cases ({ai_eval['total_numbers_checked']} numeric tokens audited) in `{ai_eval['mode_used']}` mode: "
                f"<b>{ai_eval['numerical_accuracy_pct']}%</b> numerical accuracy, <b>{ai_eval['groundedness_pct']}%</b> groundedness ({ai_eval['total_unverified_numbers']} unverified claims), and <b>{ai_eval['abstention_correctness_pct']}%</b> abstention on unanswerable/adversarial queries.<br/><br/>"
                "<b>Key Limitations:</b> (1) `cost_sheet.json` lacks hourly dark-store labor splits; (2) No corporate SG&A, CAC, or SKU-level margin mix; (3) Elasticity above ₹25 delivery fee requires controlled testing; (4) Public deployment operates in `deterministic_verified` mode when `OPENAI_API_KEY` is unset."
            ),
            s_body,
        )
    )

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return out_path


if __name__ == "__main__":
    dest = PROJECT_ROOT / "reports" / "NightOwl_Intelligence_CFO_Report.pdf"
    build_pdf(dest)
    print(f"Generated {dest} ({dest.stat().st_size:,} bytes)")
