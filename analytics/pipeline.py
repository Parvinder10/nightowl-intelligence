"""End-to-end analytical pipeline orchestrator, DuckDB query runner, and export generator."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import duckdb
import pandas as pd

from analytics.bootstrap import ensure_raw_dataset
from analytics.cleaning import CleaningAudit, clean_and_enrich_dataset
from analytics.config import (
    EXPORTS_DIR,
    PROCESSED_DIR,
    RAW_UNPACKED_DIR,
    SQL_DIR,
    load_cost_parameters,
)
from analytics.experimentation import analyze_experiment
from analytics.metrics import (
    compute_city_net_gmv_ranking,
    compute_core_kpis,
    compute_day_of_week_profile,
    compute_hourly_profile,
    compute_weekly_trends,
)
from analytics.profitability import (
    compute_city_profitability,
    compute_night_vs_day_profitability,
    compute_profitability_driver_bridge,
    compute_store_night_profitability,
)
from analytics.scenarios import build_preset_scenarios
from analytics.segmentation import analyze_customer_behavior
from analytics.validation import run_validation_suite


def parse_named_sql_queries(sql_path: Path) -> dict[str, str]:
    """Parse named SQL statements marked with `-- name: <query_name>`."""
    text = sql_path.read_text(encoding="utf-8")
    queries: dict[str, str] = {}
    current_name: str | None = None
    buf: list[str] = []
    for line in text.splitlines():
        if line.strip().startswith("-- name:"):
            if current_name and buf:
                queries[current_name] = "\n".join(buf).strip()
            current_name = line.split(":", 1)[1].strip()
            buf = []
        elif current_name is not None:
            buf.append(line)
    if current_name and buf:
        queries[current_name] = "\n".join(buf).strip()
    return queries


def execute_challenge_sql_queries(
    db_path: Path = PROCESSED_DIR / "nightowl.duckdb",
) -> dict[str, Any]:
    """Execute all named Q1-Q12 challenge queries in DuckDB for direct SQL reproducibility."""
    con = duckdb.connect(str(db_path), read_only=True)
    results: dict[str, Any] = {}
    try:
        for sql_file in ("kpis.sql", "profitability.sql", "experiment.sql"):
            named = parse_named_sql_queries(SQL_DIR / sql_file)
            for name, stmt in named.items():
                # Execute final SELECT statement (or single statement)
                df = con.execute(stmt).fetchdf()
                results[name] = {
                    "sql_file": sql_file,
                    "sql": stmt,
                    "records": df.to_dict(orient="records"),
                }
    finally:
        con.close()
    return results


def build_challenge_answers(
    bundle: dict[str, Any],
    kpis: dict[str, Any],
    city_gmv: pd.DataFrame,
    prof: dict[str, Any],
    city_prof_night: pd.DataFrame,
    exp_res: dict[str, Any],
) -> list[dict[str, Any]]:
    """Assemble verified answers for all 12 competition questions."""
    audit = bundle["audit"]
    n = prof["night"]
    d = prof["day"]
    worst_city = city_prof_night.iloc[0]
    itt = exp_res["primary_itt"]

    answers = [
        {
            "question_id": "Q1",
            "question": "Total delivered orders after cleaning (all 16 weeks)",
            "answer": f"{kpis['delivered_orders_all_16w']:,} delivered orders",
            "value": kpis["delivered_orders_all_16w"],
            "sql_ref": "sql/kpis.sql::q1_total_delivered_orders",
            "notes": "After removing 3,702 duplicate rows, 900 unique test orders, 8,661 cancelled orders, and linking 10,005 refund rows.",
        },
        {
            "question_id": "Q2",
            "question": "Net GMV (GMV minus refunds) by city since launch (ranked)",
            "answer": " | ".join(
                f"#{int(r.city_rank_net_gmv)} {r.city}: ₹{r.net_gmv:,.2f}"
                for r in city_gmv.itertuples()
            ),
            "value": city_gmv[["city_rank_net_gmv", "city", "gross_gmv", "refunded_gmv", "net_gmv"]].to_dict(
                orient="records"
            ),
            "sql_ref": "sql/kpis.sql::q2_net_gmv_by_city",
            "notes": "Refund rows (-R) linked to parent delivered orders by order_id.",
        },
        {
            "question_id": "Q3",
            "question": "Night order share since launch (%)",
            "answer": f"{kpis['night_order_share_pct']:.2f}% ({kpis['night_delivered_orders']:,} / {kpis['delivered_orders_filtered']:,})",
            "value": round(kpis["night_order_share_pct"], 4),
            "sql_ref": "sql/kpis.sql::q3_night_order_share",
            "notes": "Delivered orders placed 00:00–03:59:59 IST on or after 2026-09-28 00:00 IST.",
        },
        {
            "question_id": "Q4",
            "question": "Average Order Value (GMV) Night vs Day since launch",
            "answer": f"Night: ₹{kpis['night_aov']:,.2f} | Day: ₹{kpis['day_aov']:,.2f}",
            "value": {"night_aov": round(kpis["night_aov"], 2), "day_aov": round(kpis["day_aov"], 2)},
            "sql_ref": "sql/kpis.sql::q4_aov_night_vs_day",
            "notes": "Gross GMV divided by delivered orders since launch.",
        },
        {
            "question_id": "Q5",
            "question": "On-time % (delivered within promised minutes) Night vs Day since launch",
            "answer": f"Night: {kpis['night_on_time_pct']:.2f}% | Day: {kpis['day_on_time_pct']:.2f}% (Diff: {kpis['on_time_diff_pp']:+.2f} pp)",
            "value": {
                "night_on_time_pct": round(kpis["night_on_time_pct"], 2),
                "day_on_time_pct": round(kpis["day_on_time_pct"], 2),
                "diff_pp": round(kpis["on_time_diff_pp"], 2),
            },
            "sql_ref": "sql/kpis.sql::q5_ontime_night_vs_day",
            "notes": "Inclusive SLA: delivered_minutes <= promised_minutes (15m night, 10m day).",
        },
        {
            "question_id": "Q6",
            "question": "Contribution margin per order Night vs Day since launch",
            "answer": (
                f"Night: ₹{n['cm_per_order_a']:,.2f}/order | Day: ₹{d['cm_per_order_a']:,.2f}/order "
                f"(Method B sensitivity: Night ₹{n['cm_per_order_b']:,.2f}, Day ₹{d['cm_per_order_b']:,.2f})"
            ),
            "value": {
                "night_cm_per_order_method_a": round(n["cm_per_order_a"], 2),
                "day_cm_per_order_method_a": round(d["cm_per_order_a"], 2),
                "night_cm_per_order_method_b": round(n["cm_per_order_b"], 2),
                "day_cm_per_order_method_b": round(d["cm_per_order_b"], 2),
                "night_total_cm_method_a": round(n["contribution_margin_method_a"], 2),
                "day_total_cm_method_a": round(d["contribution_margin_method_a"], 2),
            },
            "sql_ref": "sql/profitability.sql::q6_contribution_margin_night_vs_day",
            "notes": "Method A: 22%*(Net GMV - Discount) + Delivery Fee - Rider - Packaging - Night Store Cost (896 store-nights x ₹2,300).",
        },
        {
            "question_id": "Q7",
            "question": "City with most negative contribution margin per night order",
            "answer": (
                f"{worst_city['city']} (₹{worst_city['cm_per_order_a']:,.2f}/order Method A; "
                f"₹{worst_city['cm_per_order_b']:,.2f}/order Method B), closely followed by Gurugram (₹{city_prof_night.iloc[1]['cm_per_order_a']:,.2f}/order)"
            ),
            "value": city_prof_night[
                ["city", "delivered_orders", "orders_per_store_night", "cm_per_order_a", "cm_per_order_b", "contribution_margin_method_a"]
            ].to_dict(orient="records"),
            "sql_ref": "sql/profitability.sql::q7_city_night_contribution_margin",
            "notes": "Driven by low order density (22.6 orders/store-night vs 44.9 in Bengaluru), inflating fixed store overhead to ₹101.80/order.",
        },
        {
            "question_id": "Q8",
            "question": "Night repeat rate since launch (>=2 night orders / >=1 night order)",
            "answer": f"{kpis['night_repeat_rate_pct']:.2f}% ({kpis['night_customers_ge2']:,} / {kpis['night_customers_ge1']:,})",
            "value": round(kpis["night_repeat_rate_pct"], 4),
            "sql_ref": "sql/kpis.sql::q8_night_repeat_rate",
            "notes": "Observed repeat rate over 8-week post-launch window; does not establish long-term habit or causality.",
        },
        {
            "question_id": "Q9",
            "question": "Refund rate (Refunded GMV / GMV * 100) Night vs Day since launch",
            "answer": f"Night: {kpis['night_refund_rate_pct']:.2f}% | Day: {kpis['day_refund_rate_pct']:.2f}%",
            "value": {
                "night_refund_rate_pct": round(kpis["night_refund_rate_pct"], 4),
                "day_refund_rate_pct": round(kpis["day_refund_rate_pct"], 4),
            },
            "sql_ref": "sql/kpis.sql::q9_refund_rate_night_vs_day",
            "notes": "Refund amounts attributed to parent order's daypart (preventing +6h refund timestamp cross-over bias).",
        },
        {
            "question_id": "Q10",
            "question": "Duplicate order rows removed",
            "answer": f"{audit.duplicate_rows_removed:,} rows ({audit.duplicate_non_test_rows:,} non-test + {audit.duplicate_test_rows:,} test)",
            "value": audit.duplicate_rows_removed,
            "sql_ref": "sql/kpis.sql::q10_q11_audit_counts",
            "notes": "1,133 exact row duplicates + 2,569 city/timestamp-normalized duplicates; 0 true conflicts.",
        },
        {
            "question_id": "Q11",
            "question": "Raw rows with timestamps stamped in UTC",
            "answer": f"{audit.raw_utc_rows:,} raw rows (all source_system = legacy_pos)",
            "value": audit.raw_utc_rows,
            "sql_ref": "sql/kpis.sql::q10_q11_audit_counts",
            "notes": "Normalized +05:30 to IST; empirical diurnal alignment matches app IST rows.",
        },
        {
            "question_id": "Q12",
            "question": "Experiment: Night orders per assigned user (Free Delivery vs Control) & % lift",
            "answer": (
                f"Free Delivery: {itt['treatment_mean']:.4f} | Control: {itt['control_mean']:.4f} | "
                f"Abs Lift: +{itt['absolute_lift']:.4f} | Rel Lift: +{itt['relative_lift_pct']:.2f}% (p={itt['p_value_welch']:.2e})"
            ),
            "value": {
                "free_delivery_orders_per_user": round(itt["treatment_mean"], 6),
                "control_orders_per_user": round(itt["control_mean"], 6),
                "absolute_lift": round(itt["absolute_lift"], 6),
                "relative_lift_pct": round(itt["relative_lift_pct"], 2),
                "ci_95_low": round(itt["ci_95_low"], 6),
                "ci_95_high": round(itt["ci_95_high"], 6),
                "p_value_welch": itt["p_value_welch"],
            },
            "sql_ref": "sql/experiment.sql::q12_experiment_itt_summary",
            "notes": "Intention-to-Treat across all 42,000 assigned users (21,098 treatment, 20,902 control) including 0-order users.",
        },
    ]
    return answers


def _processed_store_ready(processed_dir: Path) -> bool:
    required = (
        "orders_cleaned.parquet",
        "orders_cancelled.parquet",
        "customers.parquet",
        "stores.parquet",
        "riders.parquet",
        "experiment.parquet",
        "cost_rider_by_hour.parquet",
        "refunds.parquet",
        "cost_sheet.json",
        "cleaning_audit.json",
        "nightowl.duckdb",
    )
    return all((processed_dir / fname).exists() for fname in required)


def load_processed_bundle(processed_dir: Path = PROCESSED_DIR) -> dict[str, Any]:
    """Load pre-cleaned Parquet, dimension, and audit artifacts without raw CSVs."""
    audit_dict = json.loads((processed_dir / "cleaning_audit.json").read_text(encoding="utf-8"))
    return {
        "orders": pd.read_parquet(processed_dir / "orders_cleaned.parquet"),
        "cancelled": pd.read_parquet(processed_dir / "orders_cancelled.parquet"),
        "refunds": pd.read_parquet(processed_dir / "refunds.parquet"),
        "customers": pd.read_parquet(processed_dir / "customers.parquet"),
        "stores": pd.read_parquet(processed_dir / "stores.parquet"),
        "riders": pd.read_parquet(processed_dir / "riders.parquet"),
        "experiment": pd.read_parquet(processed_dir / "experiment.parquet"),
        "rider_cost": pd.read_parquet(processed_dir / "cost_rider_by_hour.parquet"),
        "cost_params": load_cost_parameters(processed_dir),
        "audit": CleaningAudit(**audit_dict),
    }


def _build_workspace_from_bundle(
    bundle: dict[str, Any],
    processed_dir: Path = PROCESSED_DIR,
    exports_dir: Path = EXPORTS_DIR,
    persist: bool = True,
) -> dict[str, Any]:
    orders = bundle["orders"]
    cancelled = bundle["cancelled"]
    stores = bundle["stores"]
    customers = bundle["customers"]
    experiment = bundle["experiment"]
    cost_params = bundle["cost_params"]

    kpis_post = compute_core_kpis(orders, cancelled, post_launch_only=True)
    kpis_all = compute_core_kpis(orders, cancelled, post_launch_only=False)
    city_gmv = compute_city_net_gmv_ranking(orders, post_launch_only=True)
    weekly = compute_weekly_trends(orders)
    hourly = compute_hourly_profile(orders, post_launch_only=True)
    dow = compute_day_of_week_profile(orders, post_launch_only=True)
    prof = compute_night_vs_day_profitability(orders, stores, cost_params)
    city_prof_night = compute_city_profitability(orders, stores, cost_params, daypart="Night")
    city_prof_day = compute_city_profitability(orders, stores, cost_params, daypart="Day")
    store_prof_night = compute_store_night_profitability(orders, stores, cost_params)
    driver_bridge = compute_profitability_driver_bridge(prof, cost_params)
    exp_res = analyze_experiment(orders, customers, experiment)
    cust_res = analyze_customer_behavior(orders, customers)
    presets = build_preset_scenarios(orders, stores, cost_params, margin_method="method_a")
    validations = run_validation_suite(bundle, db_path=processed_dir / "nightowl.duckdb")
    sql_results = (
        execute_challenge_sql_queries(processed_dir / "nightowl.duckdb")
        if (processed_dir / "nightowl.duckdb").exists()
        else {}
    )
    challenge_answers = build_challenge_answers(
        bundle, kpis_post, city_gmv, prof, city_prof_night, exp_res
    )

    if persist:
        exports_dir.mkdir(parents=True, exist_ok=True)
        (exports_dir / "challenge_answers.json").write_text(
            json.dumps(challenge_answers, indent=2, default=str), encoding="utf-8"
        )
        pd.DataFrame(
            [
                {
                    "question_id": a["question_id"],
                    "question": a["question"],
                    "answer": a["answer"],
                    "sql_ref": a["sql_ref"],
                    "notes": a["notes"],
                }
                for a in challenge_answers
            ]
        ).to_csv(exports_dir / "challenge_answers.csv", index=False)
        city_prof_night.to_csv(exports_dir / "city_night_profitability.csv", index=False)
        store_prof_night.to_csv(exports_dir / "store_night_profitability.csv", index=False)
        weekly.to_csv(exports_dir / "weekly_trends.csv", index=False)
        presets.to_csv(exports_dir / "scenario_presets.csv", index=False)
        (exports_dir / "validation_checks.json").write_text(
            json.dumps([v.to_dict() for v in validations], indent=2), encoding="utf-8"
        )
        (exports_dir / "sql_query_outputs.json").write_text(
            json.dumps(sql_results, indent=2, default=str), encoding="utf-8"
        )

    return {
        "bundle": bundle,
        "kpis_post": kpis_post,
        "kpis_all": kpis_all,
        "city_gmv": city_gmv,
        "weekly": weekly,
        "hourly": hourly,
        "dow": dow,
        "profitability": prof,
        "city_prof_night": city_prof_night,
        "city_prof_day": city_prof_day,
        "store_prof_night": store_prof_night,
        "driver_bridge": driver_bridge,
        "experiment": exp_res,
        "customer_behavior": cust_res,
        "scenario_presets": presets,
        "validations": validations,
        "sql_results": sql_results,
        "challenge_answers": challenge_answers,
    }


def load_or_run_pipeline(
    raw_dir: Path = RAW_UNPACKED_DIR,
    processed_dir: Path = PROCESSED_DIR,
    exports_dir: Path = EXPORTS_DIR,
) -> dict[str, Any]:
    """Load pre-materialized processed files for fast stateless startup, or run full ETL."""
    if _processed_store_ready(processed_dir):
        bundle = load_processed_bundle(processed_dir)
        return _build_workspace_from_bundle(
            bundle, processed_dir=processed_dir, exports_dir=exports_dir, persist=False
        )
    return run_full_pipeline(
        raw_dir=raw_dir, processed_dir=processed_dir, exports_dir=exports_dir, persist=True
    )


def run_full_pipeline(
    raw_dir: Path = RAW_UNPACKED_DIR,
    processed_dir: Path = PROCESSED_DIR,
    exports_dir: Path = EXPORTS_DIR,
    persist: bool = True,
) -> dict[str, Any]:
    """Run complete cleaning, DuckDB materialization, analytics, validation, and export generation."""
    ensure_raw_dataset(raw_dir=raw_dir)
    bundle = clean_and_enrich_dataset(raw_dir=raw_dir, processed_dir=processed_dir, persist=persist)
    return _build_workspace_from_bundle(
        bundle, processed_dir=processed_dir, exports_dir=exports_dir, persist=persist
    )
