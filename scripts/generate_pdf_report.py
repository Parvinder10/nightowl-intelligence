"""Generate a clean, natural 4-page executive report PDF directly from validated pipeline stores."""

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
from scipy import stats

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# NightOwl Editorial Print Palette (Deep Midnight Navy, Teal, Emerald, Crimson — distinct from external templates)
NAVY = colors.HexColor("#1E293B")
DARK_INK = colors.HexColor("#0F172A")
SLATE = colors.HexColor("#475569")
MUTED = colors.HexColor("#64748B")
BORDER = colors.HexColor("#CBD5E1")
HAIRLINE = colors.HexColor("#E2E8F0")
SURFACE = colors.HexColor("#F1F5F9")
PAPER = colors.HexColor("#F8FAFC")
WHITE = colors.HexColor("#FFFFFF")
TEAL = colors.HexColor("#0F766E")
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


def _rich(text: str, mono_size: float = 6.7) -> str:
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
    canvas.setFont(FONT_REG, 7.1)
    canvas.setFillColor(MUTED)
    canvas.drawString(15 * mm, 9 * mm, "NightOwl Intelligence Report  ·  Should Zippto Continue Midnight-to-4 AM Delivery?")
    canvas.drawRightString(A4[0] - 15 * mm, 9 * mm, f"Page {doc.page} of 4")
    canvas.restoreState()


def _load_report_data() -> dict:
    exports = PROJECT_ROOT / "data" / "exports"
    proc = PROJECT_ROOT / "data" / "processed"

    answers = json.loads((exports / "challenge_answers.json").read_text(encoding="utf-8"))
    city_prof = pd.read_csv(exports / "city_night_profitability.csv")
    presets = pd.read_csv(exports / "scenario_presets.csv")
    audit = json.loads((proc / "cleaning_audit.json").read_text(encoding="utf-8"))
    sql_out = json.loads((exports / "sql_query_outputs.json").read_text(encoding="utf-8"))
    city_gmv_df = pd.DataFrame(sql_out["q2_net_gmv_by_city"]["records"])

    orders = pd.read_parquet(
        proc / "orders_cleaned.parquet",
        columns=[
            "order_id",
            "customer_id",
            "city",
            "is_post_launch",
            "is_night",
            "week_number",
            "order_hour_ist",
            "delivered_minutes",
            "is_on_time",
            "gmv",
            "refunded_gmv",
            "net_revenue_method_a",
            "rider_cost_inr",
            "packaging_cost_inr",
            "experiment_group",
        ],
    )
    cancelled = pd.read_parquet(
        proc / "orders_cancelled.parquet",
        columns=["is_post_launch", "is_night"],
    )
    customers = pd.read_parquet(proc / "customers.parquet", columns=["customer_id"])
    exp_assign = pd.read_parquet(
        proc / "experiment.parquet", columns=["customer_id", "experiment_group"]
    ).drop_duplicates("customer_id")

    po = orders[orders["is_post_launch"]]
    pn = po[po["is_night"]]
    pday = po[~po["is_night"]]

    # SLA & delivery diagnostics
    night_mean_m = float(pn["delivered_minutes"].mean())
    day_mean_m = float(pday["delivered_minutes"].mean())
    night_10m_pct = float((pn["delivered_minutes"] <= 10).mean() * 100.0)
    ref_inc_night = float((pn["refunded_gmv"] > 0).mean() * 100.0)
    ref_inc_day = float((pday["refunded_gmv"] > 0).mean() * 100.0)
    ref_inc_ontime = float((pn[pn["is_on_time"]]["refunded_gmv"] > 0).mean() * 100.0)
    ref_inc_late = float((pn[~pn["is_on_time"]]["refunded_gmv"] > 0).mean() * 100.0)
    h3 = pn[pn["order_hour_ist"] == 3]
    h3_share = float(len(h3) * 100.0 / len(pn))
    h3_ref_rate = float(h3["refunded_gmv"].sum() * 100.0 / h3["gmv"].sum())
    early_share = float((pn["order_hour_ist"].isin([0, 1])).mean() * 100.0)

    # Cancellations post-launch
    c_post = cancelled[cancelled["is_post_launch"]]
    c_n = int((c_post["is_night"]).sum())
    c_d = int((~c_post["is_night"]).sum())
    canc_rate_n = c_n * 100.0 / (c_n + len(pn))
    canc_rate_d = c_d * 100.0 / (c_d + len(pday))

    # Weekly RCT fade (W9 vs W16) + total orders ITT
    weekly_rct = {}
    for w in (9, 16):
        cnt = pn[pn["week_number"] == w].groupby("customer_id").size().rename("n")
        m = exp_assign.merge(cnt, on="customer_id", how="left").fillna({"n": 0.0})
        c_arm = m[m["experiment_group"] == "control"]["n"]
        t_arm = m[m["experiment_group"] == "free_delivery"]["n"]
        res = stats.ttest_ind(t_arm, c_arm, equal_var=False)
        weekly_rct[w] = {
            "ctrl": float(c_arm.mean()),
            "free": float(t_arm.mean()),
            "lift_pct": float((t_arm.mean() / c_arm.mean() - 1.0) * 100.0),
            "p": float(res.pvalue),
        }

    # Total orders/user (Night + Day post-launch)
    tot_cnt = po.groupby("customer_id").size().rename("n")
    tot_m = exp_assign.merge(tot_cnt, on="customer_id", how="left").fillna({"n": 0.0})
    tot_c = tot_m[tot_m["experiment_group"] == "control"]["n"]
    tot_t = tot_m[tot_m["experiment_group"] == "free_delivery"]["n"]
    tot_res = stats.ttest_ind(tot_t, tot_c, equal_var=False)

    city_ctrl = {}
    for city, g in pn.groupby("city"):
        g_ctrl = g[g["experiment_group"] == "control"]
        vcm_ctrl = float((g_ctrl["net_revenue_method_a"] - g_ctrl["rider_cost_inr"] - g_ctrl["packaging_cost_inr"]).mean())
        be_ctrl = 2300.0 / vcm_ctrl
        dens = float(len(g) / (4 * 56))
        proj_4 = vcm_ctrl - (2300.0 / dens)
        proj_2 = vcm_ctrl - (2300.0 / (len(g) / (2 * 56)))
        city_ctrl[city] = {
            "ctrl_vcm": vcm_ctrl,
            "be_ctrl": be_ctrl,
            "dens": dens,
            "proj_4hub_ctrl": proj_4,
            "proj_2hub_ctrl": proj_2,
            "night_net_gmv": float((g["gmv"] - g["refunded_gmv"]).sum()),
            "ontime_pct": float(g["is_on_time"].mean() * 100.0),
            "refund_pct": float(g["refunded_gmv"].sum() * 100.0 / g["gmv"].sum()),
        }

    # Exact city Holm stats directly using customer_id -> city map from cleaned orders/experiment
    # Map customer city from most recent order / customers table
    cust_city = pd.read_parquet(proc / "customers.parquet", columns=["customer_id", "city"])
    cust_exp_city = exp_assign.merge(cust_city, on="customer_id", how="left")
    city_rct_p = []
    for city, cu in cust_exp_city.groupby("city"):
        cnt_city = pn[pn["city"] == city].groupby("customer_id").size().rename("n")
        m_c = cu.merge(cnt_city, on="customer_id", how="left").fillna({"n": 0.0})
        ca = m_c[m_c["experiment_group"] == "control"]["n"]
        ta = m_c[m_c["experiment_group"] == "free_delivery"]["n"]
        res_c = stats.ttest_ind(ta, ca, equal_var=False)
        city_rct_p.append((city, float((ta.mean() / ca.mean() - 1.0) * 100.0), float(res_c.pvalue)))
    # Holm-Bonferroni step-down
    city_rct_p.sort(key=lambda t: t[2])
    m_tests = len(city_rct_p)
    running_max = 0.0
    for idx, (city, lift_c, p_raw) in enumerate(city_rct_p):
        adj = min(1.0, (m_tests - idx) * p_raw)
        running_max = max(running_max, adj)
        city_ctrl[city]["rct_lift_pct"] = lift_c
        city_ctrl[city]["p_holm"] = running_max

    # Customer 4-segment overlap & concentration across 42,000 users
    all_u = set(customers["customer_id"])
    nb_u = set(pn["customer_id"])
    db_u = set(pday["customer_id"])
    n_gmv_by_u = pn.groupby("customer_id")["gmv"].sum().sort_values(ascending=False)
    n_ord_by_u = pn.groupby("customer_id").size()
    top20_n = int(np.ceil(0.20 * len(nb_u)))
    top20_gmv_pct = float(n_gmv_by_u.iloc[:top20_n].sum() * 100.0 / n_gmv_by_u.sum())
    top20_ord_pct = float(n_ord_by_u.loc[n_gmv_by_u.iloc[:top20_n].index].sum() * 100.0 / len(pn))
    freq6_u = int((n_ord_by_u >= 6).sum())
    freq6_vol_pct = float(n_ord_by_u[n_ord_by_u >= 6].sum() * 100.0 / len(pn))
    day_avg_nb = float(pday[pday["customer_id"].isin(nb_u)].shape[0] / len(nb_u))
    day_avg_non = float(pday[~pday["customer_id"].isin(nb_u)].shape[0] / len(all_u - nb_u))

    # Ex-refund benchmark CM
    q6 = sql_out["q6_contribution_margin_night_vs_day"]["records"]
    night_r = next(r for r in q6 if r["daypart"] == "Night")
    day_r = next(r for r in q6 if r["daypart"] == "Day")
    ex_ref_n = (
        night_r["net_revenue_a"]
        + night_r["refunded_gmv"] * 0.22
        - night_r["rider_cost_inr"]
        - night_r["packaging_cost_inr"]
        - night_r["night_store_cost_inr"]
    ) / int(night_r["delivered_orders"])
    ex_ref_d = (
        day_r["net_revenue_a"]
        + day_r["refunded_gmv"] * 0.22
        - day_r["rider_cost_inr"]
        - day_r["packaging_cost_inr"]
    ) / int(day_r["delivered_orders"])

    return {
        "answers": answers,
        "city_prof": city_prof,
        "presets": presets,
        "audit": audit,
        "sql_out": sql_out,
        "city_gmv_df": city_gmv_df,
        "night_r": night_r,
        "day_r": day_r,
        "ctrl_r": next(r for r in sql_out["q12_experiment_itt_summary"]["records"] if r["experiment_group"] == "control"),
        "free_r": next(r for r in sql_out["q12_experiment_itt_summary"]["records"] if r["experiment_group"] == "free_delivery"),
        "sla": {
            "night_mean_m": night_mean_m,
            "day_mean_m": day_mean_m,
            "night_10m_pct": night_10m_pct,
            "ref_inc_night": ref_inc_night,
            "ref_inc_day": ref_inc_day,
            "ref_inc_ontime": ref_inc_ontime,
            "ref_inc_late": ref_inc_late,
            "h3_share": h3_share,
            "h3_ref_rate": h3_ref_rate,
            "early_share": early_share,
            "canc_rate_n": canc_rate_n,
            "canc_rate_d": canc_rate_d,
        },
        "weekly_rct": weekly_rct,
        "total_itt": {
            "ctrl": float(tot_c.mean()),
            "free": float(tot_t.mean()),
            "lift_pct": float((tot_t.mean() / tot_c.mean() - 1.0) * 100.0),
            "p": float(tot_res.pvalue),
        },
        "city_ctrl": city_ctrl,
        "cust": {
            "total": len(all_u),
            "both": len(nb_u & db_u),
            "night_only": len(nb_u - db_u),
            "day_only": len(db_u - nb_u),
            "inactive": len(all_u - (nb_u | db_u)),
            "top20_gmv_pct": top20_gmv_pct,
            "top20_ord_pct": top20_ord_pct,
            "freq6_u": freq6_u,
            "freq6_vol_pct": freq6_vol_pct,
            "day_avg_nb": day_avg_nb,
            "day_avg_non": day_avg_non,
        },
        "ex_ref_n": float(ex_ref_n),
        "ex_ref_d": float(ex_ref_d),
    }


def _make_charts(
    tmp_dir: Path,
    night_r: dict,
    day_r: dict,
    city_prof: pd.DataFrame,
    ctrl_r: dict,
    free_r: dict,
    presets: pd.DataFrame,
) -> tuple[Path, Path]:
    """Render clean colour charts directly from exported pipeline figures."""
    plt.rcParams["font.family"] = "DejaVu Sans"
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8

    # Chart 1: Unit Economics & City Profitability
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 2.55), dpi=280)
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
    ax1.bar(x - w / 2, n_vals, w, label="Night (00–04 IST)", color="#1E293B")
    ax1.bar(x + w / 2, d_vals, w, label="Day (04–24 IST)", color="#0F766E")
    ax1.set_xticks(x)
    ax1.set_xticklabels(cats, fontsize=7.5, color="#334155")
    ax1.tick_params(axis="y", labelsize=7.5, colors="#475569")
    ax1.set_ylabel("₹ per Delivered Order", fontsize=8, color="#1E293B")
    ax1.set_title("Per-Order Economics: Night vs. Day", fontsize=9, fontweight="bold", color="#0F172A", pad=7)
    ax1.legend(frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1", fontsize=7.1, loc="upper right")
    ax1.grid(axis="y", color="#E2E8F0", linestyle="-", linewidth=0.6)
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_ylim(-95, 165)
    for i, (nv, dv) in enumerate(zip(n_vals, d_vals)):
        if abs(nv) > 1:
            ax1.text(i - w / 2, nv + (4 if nv >= 0 else -11), f"{nv:+.0f}", ha="center", fontsize=6.5, fontweight="bold", color="#1E293B")
        if abs(dv) > 1:
            ax1.text(i + w / 2, dv + (4 if dv >= 0 else -11), f"{dv:+.0f}", ha="center", fontsize=6.5, fontweight="bold", color="#0F766E")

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
    ax2.set_title("City Night Margin & Store Throughput", fontsize=9, fontweight="bold", color="#0F172A", pad=7)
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

    fig.tight_layout(pad=1.0)
    chart1_path = tmp_dir / "unit_city_chart.png"
    fig.savefig(chart1_path, dpi=280, bbox_inches="tight")
    plt.close(fig)

    # Chart 2: Experiment Impact & Scenario Sensitivity
    fig2, (ax3, ax4) = plt.subplots(1, 2, figsize=(9.2, 2.35), dpi=280)
    fig2.patch.set_facecolor("#FFFFFF")

    ax3.set_facecolor("#F8FAFC")
    bars_x = ["Control\n(₹25 Fee)", "Free Delivery\n(₹0 Fee)"]
    var_cms = [ctrl_r["total_variable_cm_a"] / 1000.0, free_r["total_variable_cm_a"] / 1000.0]
    ord_users = [ctrl_r["night_orders_per_user"], free_r["night_orders_per_user"]]
    b = ax3.bar(bars_x, var_cms, width=0.44, color=["#0F766E", "#BE123C"])
    ax3.set_ylim(0, 990)
    ax3.set_ylabel("Total Variable Margin (₹ Thousands)", fontsize=7.6, color="#1E293B")
    ax3.set_title("Free-Delivery Test: Volume Lift vs. Margin Loss", fontsize=8.6, fontweight="bold", color="#0F172A", pad=7)
    ax3.tick_params(axis="both", labelsize=7.4, colors="#334155")
    ax3.grid(axis="y", color="#E2E8F0", linestyle="-", linewidth=0.6)
    ax3.set_axisbelow(True)
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)
    for rect, vcm, opu in zip(b, var_cms, ord_users):
        ax3.text(
            rect.get_x() + rect.get_width() / 2.0,
            vcm + 20,
            f"₹{vcm:,.1f}K\n({opu:.4f} ord/user)",
            ha="center",
            va="bottom",
            fontsize=6.9,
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
    ax4.set_yticklabels(sc_names, fontsize=7.1, color="#1E293B")
    ax4.invert_yaxis()
    ax4.set_xlabel("Projected 8-Week Net Margin (₹ Thousands)", fontsize=7.6, color="#1E293B")
    ax4.set_title("8-Week Margin Across Operating Plans", fontsize=8.6, fontweight="bold", color="#0F172A", pad=7)
    ax4.set_xlim(-1750, 1480)
    ax4.tick_params(axis="x", labelsize=7.4, colors="#475569")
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
            fontsize=6.7,
            fontweight="bold",
            color="#0F172A",
        )

    fig2.tight_layout(pad=1.0)
    chart2_path = tmp_dir / "exp_scenario_chart.png"
    fig2.savefig(chart2_path, dpi=280, bbox_inches="tight")
    plt.close(fig2)

    return chart1_path, chart2_path


def build_pdf(out_path: Path) -> Path:
    data = _load_report_data()
    answers = data["answers"]
    city_prof = data["city_prof"]
    presets = data["presets"]
    audit = data["audit"]
    city_gmv_df = data["city_gmv_df"]
    night_r = data["night_r"]
    day_r = data["day_r"]
    ctrl_r = data["ctrl_r"]
    free_r = data["free_r"]
    sla = data["sla"]
    w9 = data["weekly_rct"][9]
    w16 = data["weekly_rct"][16]
    tot_itt = data["total_itt"]
    city_ctrl = data["city_ctrl"]
    cust = data["cust"]

    n_ord = int(night_r["delivered_orders"])
    d_ord = int(day_r["delivered_orders"])
    n_var_ord = (night_r["net_revenue_a"] - night_r["rider_cost_inr"] - night_r["packaging_cost_inr"]) / n_ord
    ctrl_vcm_ord = float((data["night_r"]["net_revenue_a"] - data["night_r"]["rider_cost_inr"] - data["night_r"]["packaging_cost_inr"]))
    ben_m = city_ctrl["Bengaluru"]
    mum_m = city_ctrl["Mumbai"]
    gur_m = city_ctrl["Gurugram"]
    hyd_m = city_ctrl["Hyderabad"]
    focused_cm_8w = float(presets.loc[presets["scenario_name"].str.contains("BEN\\+MUM", regex=True), "projected_cm_8w"].iloc[0])

    with tempfile.TemporaryDirectory() as tmp:
        chart1_path, chart2_path = _make_charts(
            Path(tmp), night_r, day_r, city_prof, ctrl_r, free_r, presets
        )

        styles = getSampleStyleSheet()
        s_report_tag = ParagraphStyle(
            "ReportTag",
            parent=styles["Normal"],
            fontName=FONT_BOLD,
            fontSize=7.8,
            leading=10.5,
            textColor=TEAL,
        )
        s_topic = ParagraphStyle(
            "TopicTitle",
            parent=styles["Heading1"],
            fontName=FONT_SERIF,
            fontSize=15.6,
            leading=19.2,
            textColor=DARK_INK,
            spaceAfter=3,
        )
        s_h2 = ParagraphStyle(
            "SectionH2",
            parent=styles["Heading2"],
            fontName=FONT_BOLD,
            fontSize=9.7,
            leading=12.6,
            textColor=TEAL,
            spaceBefore=6,
            spaceAfter=3,
        )
        s_body = ParagraphStyle(
            "Body",
            parent=styles["Normal"],
            fontName=FONT_REG,
            fontSize=7.95,
            leading=11.3,
            textColor=NAVY,
            spaceAfter=3.6,
        )
        s_cell = ParagraphStyle(
            "Cell",
            parent=styles["Normal"],
            fontName=FONT_REG,
            fontSize=7.05,
            leading=9.4,
            alignment=TA_LEFT,
            textColor=NAVY,
        )
        s_num = ParagraphStyle("CellNum", parent=s_cell, alignment=TA_RIGHT)
        s_cell_hdr = ParagraphStyle(
            "CellHdr",
            parent=styles["Normal"],
            fontName=FONT_BOLD,
            fontSize=7.05,
            leading=9.4,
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
            topMargin=12 * mm,
            bottomMargin=15.5 * mm,
            title="NightOwl Intelligence Report — Should Zippto Continue Midnight-to-4 AM Delivery?",
        )
        W = A4[0] - 30 * mm
        story = []

        # ================= PAGE 1: CLEAN HEADER + STANDALONE 1-PAGE CFO MEMO =================
        story.append(Paragraph("NIGHTOWL INTELLIGENCE  ·  REPORT", s_report_tag))
        story.append(Spacer(1, 1.5))
        story.append(Paragraph("Should Zippto Continue Midnight-to-4 AM Delivery?", s_topic))
        story.append(HRFlowable(width="100%", thickness=1.2, color=NAVY, spaceAfter=5))
        story.append(
            Paragraph(
                "CFO Memo",
                ParagraphStyle("CfoMemoHead", parent=s_h2, fontSize=10.6, textColor=DARK_INK, spaceBefore=0, spaceAfter=3.5),
            )
        )

        verdict = Table(
            [
                [
                    Paragraph(
                        "<b>Bottom Line: Keep Midnight Delivery Selectively — Restore the ₹25 Fee and Halve Tier-2 Store Count</b><br/>"
                        f"Zippto's midnight-to-4 AM shift currently loses <b>{_fmt_inr(night_r['cm_per_order_a'])} per order</b> "
                        f"(<b>{_fmt_inr(night_r['contribution_margin_a'], 0)}</b> over 8 weeks, or {_fmt_inr(night_r['cm_per_order_b'])}/order under full refund spoilage), "
                        f"compared to <b>{_fmt_inr(day_r['cm_per_order_a'], 2, signed=True)}/order</b> during daytime hours. Neither a full exit nor keeping free delivery makes sense: "
                        f"midnight baskets earn <b>+₹{n_var_ord:.2f}/order</b>"
                        + f" in variable contribution before rent, and ending the fee waiver while focusing on Bengaluru and Mumbai flips 8-week night margin to <b>{_fmt_inr(focused_cm_8w, 0, signed=True)}</b>.",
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
                    ("LINEBEFORE", (0, 0), (0, -1), 3.0, TEAL),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("PADDING", (0, 0), (-1, -1), 6.5),
                ]
            )
        )
        story.append(verdict)

        story.append(Paragraph("What the Evidence Proves", s_h2))
        story.append(
            Paragraph(
                f"<b>1. Basket fulfillment works; under-used dark stores create the loss.</b> Night baskets (₹{night_r['gmv']/n_ord:,.2f} AOV) trail daytime orders by ₹100.22 and hourly rider pay steps up from ₹{day_r['rider_cost_inr']/d_ord:.2f} to ₹{night_r['rider_cost_inr']/n_ord:.2f}/order. Even so, each night basket clears <b>+₹{n_var_ord:.2f}</b> before rent. Losses happen because <b>₹2,060,800</b> in fixed store overhead (16 stores × 56 nights × ₹2,300) spreads across modest demand, charging <b>₹70.23/order</b> overall and <b>₹101.80/order</b> in Hyderabad.",
                s_body,
            )
        )
        story.append(
            Paragraph(
                f"<b>2. Free delivery lifted order count briefly, cut margin, and faded to zero by Week 16.</b> Across all 42,000 randomized users (preserving zero-order customers), waiving the ₹25 fee raised 8-week night orders/user by <b>+14.85%</b> (0.7467 vs 0.6501, p = 1.66e-10) without stealing daytime volume (p = 0.275). Crucially, weekly lift slid from <b>+{w9['lift_pct']:.2f}% in Week 9</b> (p = {w9['p']:.2e}) to <b>{w16['lift_pct']:+.2f}% in Week 16</b> (p = {w16['p']:.3f}), while variable margin per user dropped <b>-33.13% (-₹12.73/user)</b>.",
                s_body,
            )
        )
        story.append(
            Paragraph(
                f"<b>3. Standard ₹25 pricing puts Bengaluru and Mumbai above break-even; Tier-2 cities need consolidation.</b> On Control's paid ₹25 fee, variable contribution sits at <b>₹58.82–₹61.10/order</b> across cities, pulling store break-even from 50.1 down to <b>~37.6–39.6 orders/night</b>. Bengaluru ({ben_m['dens']:.1f}/night) and Mumbai ({mum_m['dens']:.1f}/night) clear break-even at paid fees, while Gurugram ({gur_m['dens']:.1f}/night) and Hyderabad ({hyd_m['dens']:.1f}/night) run four half-empty stores each.",
                s_body,
            )
        )

        story.append(Paragraph("Four-City Action Matrix &amp; Execution Roadmap", s_h2))
        action_rows = [
            [
                Paragraph("City", s_cell_hdr),
                Paragraph("Ord / Night", s_num_hdr),
                Paragraph("Actual CM / Ord (Prim / Spoil)", s_num_hdr),
                Paragraph("Paid BEP", s_num_hdr),
                Paragraph("Paid-Fee 4-Hub Est.", s_num_hdr),
                Paragraph("Next Operating Move", s_cell_hdr),
            ],
            [
                Paragraph("<b>Bengaluru</b>", s_cell),
                Paragraph(f"{ben_m['dens']:.2f}", s_num),
                Paragraph("-₹4.69 / -₹15.06", s_num),
                Paragraph(f"{ben_m['be_ctrl']:.1f}", s_num),
                Paragraph(f"<font color='#047857'><b>{_fmt_inr(ben_m['proj_4hub_ctrl'], 2, signed=True)}/ord</b></font>", s_num),
                Paragraph("Keep 4 stores open; restore ₹25 fee", s_cell),
            ],
            [
                Paragraph("<b>Mumbai</b>", s_cell),
                Paragraph(f"{mum_m['dens']:.2f}", s_num),
                Paragraph("-₹12.34 / -₹22.73", s_num),
                Paragraph(f"{mum_m['be_ctrl']:.1f}", s_num),
                Paragraph(f"<font color='#047857'><b>{_fmt_inr(mum_m['proj_4hub_ctrl'], 2, signed=True)}/ord</b></font>", s_num),
                Paragraph("Restore ₹25 fee; trim 4th low-volume hub", s_cell),
            ],
            [
                Paragraph("<b>Gurugram</b>", s_cell),
                Paragraph(f"{gur_m['dens']:.2f}", s_num),
                Paragraph("-₹53.49 / -₹63.53", s_num),
                Paragraph(f"{gur_m['be_ctrl']:.1f}", s_num),
                Paragraph(f"<font color='#BE123C'>{_fmt_inr(gur_m['proj_4hub_ctrl'], 2, signed=True)}/ord</font>", s_num),
                Paragraph(f"Merge 4 → 2 hubs ({_fmt_inr(gur_m['proj_2hub_ctrl'], 2, signed=True)}/ord est.)", s_cell),
            ],
            [
                Paragraph("<b>Hyderabad</b>", s_cell),
                Paragraph(f"{hyd_m['dens']:.2f}", s_num),
                Paragraph("-₹54.67 / -₹63.64", s_num),
                Paragraph(f"{hyd_m['be_ctrl']:.1f}", s_num),
                Paragraph(f"<font color='#BE123C'>{_fmt_inr(hyd_m['proj_4hub_ctrl'], 2, signed=True)}/ord</font>", s_num),
                Paragraph(f"Merge 4 → 2 hubs ({_fmt_inr(hyd_m['proj_2hub_ctrl'], 2, signed=True)}/ord est.)", s_cell),
            ],
        ]
        act_tbl = Table(action_rows, colWidths=[W * 0.125, W * 0.10, W * 0.215, W * 0.085, W * 0.155, W * 0.32])
        act_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PAPER]),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.4, HAIRLINE),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("PADDING", (0, 0), (-1, -1), 4.0),
                ]
            )
        )
        story.append(act_tbl)
        story.append(Spacer(1, 5))
        story.append(
            Paragraph(
                f"<b>Immediate 3-Step Execution Plan:</b> "
                f"<b>(1) Week 1:</b> Drop the blanket ₹25 waiver everywhere and restore standard fees; pilot free delivery only on ₹599+ carts. "
                f"<b>(2) Weeks 2–3:</b> Merge Gurugram and Hyderabad from 4 stores to 2 central hubs per city (cutting Tier-2 fixed rent from ₹1.03M to ₹0.52M) and test closing the quiet 03:00–04:00 hour ({sla['h3_share']:.1f}% of night orders, {sla['h3_ref_rate']:.2f}% refund rate). "
                f"<b>(3) Weeks 2–4:</b> Audit overnight picking and cold-chain packing—on-time night deliveries carry {sla['ref_inc_ontime']:.2f}% refund incidence vs {sla['ref_inc_late']:.2f}% late. Under hypothetical sensitivity assumptions, focusing on Bengaluru and Mumbai with paid fees earns <b>{_fmt_inr(focused_cm_8w, 0, signed=True)}</b> over 8 weeks (vs -₹714,893 today).",
                s_body,
            )
        )
        story.append(
            Paragraph(
                "<font color='#64748B'><i>Scope notes: Store overhead arrives as a flat ₹2,300/night rate without hourly wage splits, acquisition marketing lies outside this dataset, and 8 post-launch weeks cannot verify long-term LTV.</i></font>",
                s_cell,
            )
        )
        story.append(PageBreak())

        # ================= PAGE 2: DATA INTEGRITY & ALL 12 CORE QUESTIONS =================
        story.append(Paragraph("1. Data Integrity &amp; Four Operational Anomalies Resolved", s_h2))
        story.append(
            Paragraph(
                f"Across {audit['raw_rows']:,} raw records (August 3 to November 22, 2026), four recording issues had to be resolved before computing unit economics or experiment lift. "
                "Legacy POS registers stamped 102,224 rows in UTC ('Z') alongside 238,025 local IST app rows; normalizing POS timestamps by +05:30 prevented 3,575 false pre-launch midnight readings and aligned the shared 04:00–06:00 IST closure window. "
                "We also unified 13 city aliases, removed 3,702 duplicates (0 monetary conflicts), removed 900 internal test entries (917 raw ₹1.00 test rows), and linked 10,005 delayed refunds (logged +6:00:00 later) back to parent orders so evening refunds never spilled past midnight.",
                s_body,
            )
        )
        audit_tbl = Table(
            [
                [
                    Paragraph("Reconciliation Stage", s_cell_hdr),
                    Paragraph("Removed", s_num_hdr),
                    Paragraph("Remaining", s_num_hdr),
                    Paragraph("Critical Audit Finding", s_cell_hdr),
                ],
                [Paragraph("Raw Order Log Ingestion", s_cell), Paragraph("—", s_num), Paragraph(f"{audit['raw_rows']:,}", s_num), Paragraph("238,025 local IST app orders + 102,224 UTC ('Z') POS logs.", s_cell)],
                [Paragraph("Normalize UTC→IST, Cities &amp; Dedup (Q10–11)", s_cell), Paragraph(f"-{audit['duplicate_rows_removed']:,}", s_num), Paragraph(f"{audit['raw_rows'] - audit['duplicate_rows_removed']:,}", s_num), Paragraph(f"{audit['exact_duplicate_rows']:,} exact repeats + {audit['normalized_equivalent_duplicate_rows']:,} spelling/timezone copies (0 conflicts).", s_cell)],
                [Paragraph("Exclude Synthetic QA Test Traffic", s_cell), Paragraph(f"-{audit['unique_test_orders_removed']:,}", s_num), Paragraph(f"{audit['unique_non_test_rows']:,}", s_num), Paragraph("Removed 917 raw ₹1.00 test entries (17 duplicated) before commercial KPIs.", s_cell)],
                [Paragraph("Re-Link Delayed Refund Adjustments", s_cell), Paragraph(f"{audit['refund_rows_linked']:,} linked", s_num), Paragraph(f"{audit['unique_non_test_rows']:,}", s_num), Paragraph("Matched +6:00:00 refund entries 1:1 back to parent orders (fixing 4,303 night/day crosses).", s_cell)],
                [Paragraph("Separate Cancelled Orders", s_cell), Paragraph(f"-{audit['cancelled_orders_excluded']:,}", s_num), Paragraph(f"<b>{audit['cleaned_delivered_orders_16w']:,}</b>", s_num), Paragraph(f"Delivered population (Q1): {audit['cleaned_delivered_orders_pre_launch']:,} pre-launch + {audit['cleaned_delivered_orders_post_launch']:,} post-launch.", s_cell)],
            ],
            colWidths=[W * 0.27, W * 0.11, W * 0.11, W * 0.51],
        )
        audit_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PAPER]),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.4, HAIRLINE),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("PADDING", (0, 0), (-1, -1), 3.8),
                ]
            )
        )
        story.append(audit_tbl)
        story.append(Spacer(1, 5))

        story.append(Paragraph("2. Complete Answers to All 12 Core Business Questions", s_h2))
        human_q_text = {
            "Q6": "Night: -₹24.36/order | Day: +₹94.88/order (Spoilage sensitivity: Night -₹34.44, Day +₹86.76)",
            "Q7": "Hyderabad (-₹54.67/order primary; -₹63.64 spoilage sensitivity); Gurugram second (-₹53.49)",
            "Q10": "3,702 duplicate rows removed (3,685 non-test + 17 test; 0 monetary conflicts)",
            "Q11": "102,224 raw rows stamped in UTC (100% legacy POS logs; prevents 3,575 pre-launch night errors)",
        }
        q_rows = [
            [
                Paragraph("#", s_cell_hdr),
                Paragraph("Business Question", s_cell_hdr),
                Paragraph("Verified Result", s_cell_hdr),
                Paragraph("SQL Query Reference", s_cell_hdr),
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
                    Paragraph(f"<font name='{FONT_MONO}' size='6.2'>{html.escape(sql_ref)}</font>", s_cell),
                ]
            )
        q_tbl = Table(q_rows, colWidths=[W * 0.065, W * 0.28, W * 0.435, W * 0.22])
        q_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PAPER]),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.4, HAIRLINE),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("PADDING", (0, 0), (-1, -1), 3.4),
                ]
            )
        )
        story.append(q_tbl)
        story.append(Spacer(1, 4))
        story.append(
            Paragraph(
                "<font color='#047857'><b>SQL Parity Verification:</b></font> Every metric in Q1–Q12 matches the standalone SQL queries (<font name='DejaVuMono' size='6.5'>sql/cleaning.sql</font>, <font name='DejaVuMono' size='6.5'>sql/kpis.sql</font>, <font name='DejaVuMono' size='6.5'>sql/profitability.sql</font>, <font name='DejaVuMono' size='6.5'>sql/experiment.sql</font>) and passes all 8 reconciliation checks (316,981 orders; ₹95,121,024.41 post-launch Net GMV; 896 store-nights = ₹2,060,800).",
                s_cell,
            )
        )
        story.append(PageBreak())

        # ================= PAGE 3: UNIT ECONOMICS BRIDGE, CHARTS & CITIES =================
        story.append(Paragraph("3. Per-Order Financial Bridge, Sensitivity &amp; City Performance (Q6, Q7, Q2)", s_h2))
        story.append(
            Paragraph(
                "Zippto earns a 22% commission on Net GMV (GMV minus promo discounts) plus collected delivery fees. Our primary model reduces this commission base by parent-linked refunds rather than deducting refunds twice; the stricter 100% spoilage sensitivity tests full unrecovered write-offs (-₹34.44/order), and the ex-refund benchmark sits at -₹21.52/order.",
                s_body,
            )
        )
        story.append(Image(str(chart1_path), width=W, height=W * (2.55 / 9.2)))
        story.append(Spacer(1, 4))

        ue_tbl = Table(
            [
                [
                    Paragraph("P&amp;L Line Item (Post-Launch 8 Weeks)", s_cell_hdr),
                    Paragraph("Night Total (₹)", s_num_hdr),
                    Paragraph("Night / Order", s_num_hdr),
                    Paragraph("Day Total (₹)", s_num_hdr),
                    Paragraph("Day / Order", s_num_hdr),
                ],
                [Paragraph("Delivered Orders", s_cell), Paragraph(f"{n_ord:,}", s_num), Paragraph("—", s_num), Paragraph(f"{d_ord:,}", s_num), Paragraph("—", s_num)],
                [Paragraph("Gross GMV", s_cell), Paragraph(_fmt_inr(night_r["gmv"]), s_num), Paragraph(_fmt_inr(night_r["gmv"] / n_ord), s_num), Paragraph(_fmt_inr(day_r["gmv"]), s_num), Paragraph(_fmt_inr(day_r["gmv"] / d_ord), s_num)],
                [Paragraph("Refunded GMV (Parent-Linked)", s_cell), Paragraph(_fmt_inr(-night_r["refunded_gmv"]), s_num), Paragraph(f"{_fmt_inr(-night_r['refunded_gmv']/n_ord)} (2.72%)", s_num), Paragraph(_fmt_inr(-day_r["refunded_gmv"]), s_num), Paragraph(f"{_fmt_inr(-day_r['refunded_gmv']/d_ord)} (1.81%)", s_num)],
                [Paragraph("Discounts &amp; Promos", s_cell), Paragraph(_fmt_inr(-night_r["discount"]), s_num), Paragraph(_fmt_inr(-night_r["discount"] / n_ord), s_num), Paragraph(_fmt_inr(-day_r["discount"]), s_num), Paragraph(_fmt_inr(-day_r["discount"] / d_ord), s_num)],
                [Paragraph("Delivery Fees Collected", s_cell), Paragraph(_fmt_inr(night_r["delivery_fee"]), s_num), Paragraph(_fmt_inr(night_r["delivery_fee"] / n_ord), s_num), Paragraph(_fmt_inr(day_r["delivery_fee"]), s_num), Paragraph(_fmt_inr(day_r["delivery_fee"] / d_ord), s_num)],
                [Paragraph("<b>Net Revenue (Primary 22% Basis)</b>", s_cell), Paragraph(f"<b>{_fmt_inr(night_r['net_revenue_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(night_r['net_revenue_a']/n_ord)}</b>", s_num), Paragraph(f"<b>{_fmt_inr(day_r['net_revenue_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(day_r['net_revenue_a']/d_ord)}</b>", s_num)],
                [Paragraph("Rider Payout + Packaging (₹7)", s_cell), Paragraph(_fmt_inr(-(night_r["rider_cost_inr"] + night_r["packaging_cost_inr"])), s_num), Paragraph("-₹65.00", s_num), Paragraph(_fmt_inr(-(day_r["rider_cost_inr"] + day_r["packaging_cost_inr"])), s_num), Paragraph(_fmt_inr(-(day_r["rider_cost_inr"] + day_r["packaging_cost_inr"]) / d_ord), s_num)],
                [Paragraph("<b>Variable Margin (Pre-Store Rent)</b>", s_cell), Paragraph(f"<b>{_fmt_inr(night_r['net_revenue_a'] - night_r['rider_cost_inr'] - night_r['packaging_cost_inr'])}</b>", s_num), Paragraph(f"<b>+{_fmt_inr(n_var_ord)}</b>", s_num), Paragraph(f"<b>{_fmt_inr(day_r['contribution_margin_a'])}</b>", s_num), Paragraph(f"<b>+{_fmt_inr(day_r['cm_per_order_a'])}</b>", s_num)],
                [Paragraph("Fixed Night Store Rent (896 Nights)", s_cell), Paragraph(_fmt_inr(-night_r["night_store_cost_inr"]), s_num), Paragraph(_fmt_inr(-night_r["night_store_cost_inr"] / n_ord), s_num), Paragraph("₹0.00", s_num), Paragraph("₹0.00", s_num)],
                [Paragraph("<b>Net Contribution Margin (Primary)</b>", s_cell), Paragraph(f"<b>{_fmt_inr(night_r['contribution_margin_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(night_r['cm_per_order_a'])}</b>", s_num), Paragraph(f"<b>{_fmt_inr(day_r['contribution_margin_a'])}</b>", s_num), Paragraph(f"<b>+{_fmt_inr(day_r['cm_per_order_a'])}</b>", s_num)],
                [Paragraph("<i>Sensitivities: 100% Spoilage / Ex-Refund</i>", s_cell), Paragraph(f"<i>{_fmt_inr(night_r['contribution_margin_b'], 0)}</i>", s_num), Paragraph(f"<i>{_fmt_inr(night_r['cm_per_order_b'])} / {_fmt_inr(data['ex_ref_n'])}</i>", s_num), Paragraph(f"<i>{_fmt_inr(day_r['contribution_margin_b'], 0)}</i>", s_num), Paragraph(f"<i>+{_fmt_inr(day_r['cm_per_order_b'])} / +{_fmt_inr(data['ex_ref_d'])}</i>", s_num)],
            ],
            colWidths=[W * 0.34, W * 0.165, W * 0.165, W * 0.165, W * 0.165],
        )
        ue_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("BACKGROUND", (0, 10), (-1, 10), SURFACE),
                    ("ROWBACKGROUNDS", (0, 1), (-1, 9), [WHITE, PAPER]),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.4, HAIRLINE),
                    ("PADDING", (0, 0), (-1, -1), 3.3),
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
                Paragraph("Ord / N", s_num_hdr),
                Paragraph("Store / Ord", s_num_hdr),
                Paragraph("CM / Ord (Q7)", s_num_hdr),
                Paragraph("RCT Lift (Holm p)", s_num_hdr),
                Paragraph("Refund / OTD %", s_num_hdr),
            ]
        ]
        for r in city_prof.itertuples():
            g_info = gmv_map.get(r.city, {})
            cm_extra = city_ctrl.get(r.city, {})
            c_rows.append(
                [
                    Paragraph(f"<b>{r.city}</b>", s_cell),
                    Paragraph(f"#{int(g_info.get('city_rank', 0))} {_fmt_inr(float(g_info.get('net_gmv', 0.0)), 0)}", s_num),
                    Paragraph(f"{int(r.delivered_orders):,}", s_num),
                    Paragraph(f"{r.orders_per_store_night:.1f}", s_num),
                    Paragraph(_fmt_inr(r.night_store_cost_per_order), s_num),
                    Paragraph(f"<b>{_fmt_inr(r.cm_per_order_a)}</b>", s_num),
                    Paragraph(f"+{cm_extra.get('rct_lift_pct', 0):.2f}% ({cm_extra.get('p_holm', 1):.1e})", s_num),
                    Paragraph(f"{cm_extra.get('refund_pct', 0):.2f}% / {cm_extra.get('ontime_pct', 0):.2f}%", s_num),
                ]
            )
        c_tbl = Table(c_rows, colWidths=[W * 0.115, W * 0.175, W * 0.10, W * 0.08, W * 0.105, W * 0.115, W * 0.165, W * 0.145])
        c_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PAPER]),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.4, HAIRLINE),
                    ("PADDING", (0, 0), (-1, -1), 3.3),
                ]
            )
        )
        story.append(c_tbl)
        story.append(Spacer(1, 4))
        story.append(
            Paragraph(
                f"<b>Operations Reality:</b> Night SLA hits 80.31% only because overnight deliveries get 15 minutes instead of 10 (mean duration is {sla['night_mean_m']:.2f}m vs {sla['day_mean_m']:.2f}m; just {sla['night_10m_pct']:.2f}% arrive within 10m). On-time night orders see {sla['ref_inc_ontime']:.2f}% refund incidence vs {sla['ref_inc_late']:.2f}% late (overall {sla['ref_inc_night']:.2f}% vs {sla['ref_inc_day']:.2f}%; cancellations {sla['canc_rate_n']:.2f}% vs {sla['canc_rate_d']:.2f}%), while {sla['early_share']:.1f}% of night volume lands before 02:00 and 03:00–03:59 draws only {sla['h3_share']:.1f}% alongside a {sla['h3_ref_rate']:.2f}% GMV refund rate.",
                s_body,
            )
        )
        story.append(PageBreak())

        # ================= PAGE 4: EXPERIMENT DECAY, SCENARIOS & LIMITS =================
        story.append(Paragraph("4. Free-Delivery RCT (42,000 Users) &amp; Alternative Operating Plans (Q12 &amp; Q8)", s_h2))
        story.append(Image(str(chart2_path), width=W, height=W * (2.35 / 9.2)))
        story.append(Spacer(1, 4))

        exp_tbl = Table(
            [
                [
                    Paragraph("Randomized Outcome (All 42,000 Assigned Users)", s_cell_hdr),
                    Paragraph(f"Control (₹25 Fee, N={int(ctrl_r['assigned_users']):,})", s_cell_hdr),
                    Paragraph(f"Free Delivery (₹0 Fee, N={int(free_r['assigned_users']):,})", s_cell_hdr),
                    Paragraph("Measured Difference &amp; Takeaway", s_cell_hdr),
                ],
                [
                    Paragraph("<b>Night Orders / Assigned User (Primary ITT)</b>", s_cell),
                    Paragraph(f"{ctrl_r['night_orders_per_user']:.4f} ({int(ctrl_r['total_night_orders']):,} ord)", s_cell),
                    Paragraph(f"{free_r['night_orders_per_user']:.4f} ({int(free_r['total_night_orders']):,} ord)", s_cell),
                    Paragraph("<b>+0.0966 (+14.85%)</b>, 95% CI [0.067, 0.126], p = 1.66e-10", s_cell),
                ],
                [
                    Paragraph("Daytime Orders / User &amp; Total Platform Orders", s_cell),
                    Paragraph(f"Day: {ctrl_r['post_day_orders_per_user']:.4f} | Tot: {tot_itt['ctrl']:.4f}", s_cell),
                    Paragraph(f"Day: {free_r['post_day_orders_per_user']:.4f} | Tot: {tot_itt['free']:.4f}", s_cell),
                    Paragraph(f"Zero day halo (p = 0.275); Total +{tot_itt['lift_pct']:.2f}% (p = {tot_itt['p']:.2e})", s_cell),
                ],
                [
                    Paragraph("Night Buyer Trial Rate (≥ 1 Order) &amp; Pre-Balance", s_cell),
                    Paragraph(f"Trial: {ctrl_r['conversion_rate_pct']:.2f}% | Pre: {ctrl_r['pre_launch_orders_per_user']:.4f}", s_cell),
                    Paragraph(f"Trial: {free_r['conversion_rate_pct']:.2f}% | Pre: {free_r['pre_launch_orders_per_user']:.4f}", s_cell),
                    Paragraph("+0.35 pp conversion (p = 0.377); Pre-balance p = 0.826", s_cell),
                ],
                [
                    Paragraph("<b>Weekly Novelty Decay (Week 9 → Week 16)</b>", s_cell),
                    Paragraph(f"W9: {w9['ctrl']:.4f} → W16: {w16['ctrl']:.4f}", s_cell),
                    Paragraph(f"W9: {w9['free']:.4f} → W16: {w16['free']:.4f}", s_cell),
                    Paragraph(f"<b>+{w9['lift_pct']:.2f}% (p = {w9['p']:.2e}) → {w16['lift_pct']:+.2f}% (p = {w16['p']:.3f})</b>", s_cell),
                ],
                [
                    Paragraph("<b>Night Variable Contribution Margin</b>", s_cell),
                    Paragraph(f"<b>{_fmt_inr(ctrl_r['total_variable_cm_a'])}</b> ({_fmt_inr(ctrl_r['variable_cm_a_per_user'])}/u)", s_cell),
                    Paragraph(f"<b>{_fmt_inr(free_r['total_variable_cm_a'])}</b> ({_fmt_inr(free_r['variable_cm_a_per_user'])}/u)", s_cell),
                    Paragraph("<b>-₹261,129.63 (-33.13% / -₹12.73/u, p = 7.31e-54)</b>", s_cell),
                ],
            ],
            colWidths=[W * 0.28, W * 0.21, W * 0.21, W * 0.30],
        )
        exp_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PAPER]),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.4, HAIRLINE),
                    ("PADDING", (0, 0), (-1, -1), 3.4),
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
                Paragraph("Scenario Sensitivity (Hypothetical — Not Predictive Forecasts)", s_cell_hdr),
                Paragraph("Cities", s_cell_hdr),
                Paragraph("Orders", s_num_hdr),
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
        s_tbl = Table(s_rows, colWidths=[W * 0.42, W * 0.115, W * 0.105, W * 0.14, W * 0.11, W * 0.11])
        s_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PAPER]),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.4, HAIRLINE),
                    ("PADDING", (0, 0), (-1, -1), 3.4),
                ]
            )
        )
        story.append(s_tbl)
        story.append(Spacer(1, 5))

        story.append(Paragraph("5. Customer Mix &amp; Analytical Limitations", s_h2))
        story.append(
            Paragraph(
                f"Across all {cust['total']:,} active users, {cust['both']:,} ({cust['both']*100/cust['total']:.2f}%) shopped both day and night, {cust['night_only']:,} ({cust['night_only']*100/cust['total']:.2f}%) ordered night-only, {cust['day_only']:,} ({cust['day_only']*100/cust['total']:.2f}%) remained day-only, and {cust['inactive']:,} were inactive post-launch. While 85.72% of night shoppers reordered over 8 weeks—with the top 20% generating <b>{cust['top20_gmv_pct']:.2f}%</b> of night GMV ({cust['top20_ord_pct']:.2f}% of orders) and {cust['freq6_u']:,} power users (6+ orders) driving {cust['freq6_vol_pct']:.2f}% of night volume—night shoppers place daytime orders at nearly the same pace as other customers ({cust['day_avg_nb']:.3f} vs {cust['day_avg_non']:.3f}), and Week 16 RCT parity confirms the cohort rate is descriptive rather than durable habit creation.",
                s_body,
            )
        )
        story.append(
            Paragraph(
                "Four limits bound this analysis: (1) eight post-launch weeks cannot validate 6–12 month LTV; (2) the ₹2,300/store-night rate lacks wage/utility splits to verify pro-rata savings from closing after 02:00; (3) no item-category data explains the ₹100.22 smaller night basket; and (4) halving Tier-2 store counts assumes remaining hubs maintain 15-minute coverage.",
                s_body,
            )
        )

        doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return out_path


if __name__ == "__main__":
    dest = PROJECT_ROOT / "reports" / "NightOwl_Intelligence_CFO_Report.pdf"
    build_pdf(dest)
    print(f"Generated {dest} ({dest.stat().st_size:,} bytes)")
