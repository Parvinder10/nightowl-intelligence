"""Controlled analytical tools exposed to NightOwl CFO Copilot.

The LLM never writes SQL or invents calculations; it calls only these verified functions.
"""

from __future__ import annotations

import json
from typing import Any

import pandas as pd

from analytics.metrics import (
    compute_city_net_gmv_ranking,
    compute_core_kpis,
    compute_hourly_profile,
    compute_weekly_trends,
)
from analytics.profitability import (
    compute_city_profitability,
    compute_night_vs_day_profitability,
    compute_profitability_driver_bridge,
    compute_store_night_profitability,
)
from analytics.experimentation import analyze_experiment as run_experiment_analysis
from analytics.scenarios import ScenarioInputs, build_preset_scenarios, simulate_scenario
from analytics.segmentation import analyze_customer_behavior


METRIC_DEFINITIONS: dict[str, dict[str, str]] = {
    "night_order": {
        "name": "Night Order",
        "definition": "Cleaned delivered order placed between 00:00:00 and 03:59:59 IST.",
        "source": "questions.md / analytics.config",
        "caveat": "Orders at 04:00:00+ IST are Day orders; empirically Zippto has 0 orders between 04:00 and 05:59 IST.",
    },
    "since_launch": {
        "name": "Since Launch Period",
        "definition": "Orders placed on or after 2026-09-28 00:00:00 IST (Weeks 9–16, 56 days).",
        "source": "questions.md",
        "caveat": "Weeks 1–8 (2026-08-03 to 2026-09-27) are pre-launch daytime baseline.",
    },
    "net_gmv": {
        "name": "Net GMV",
        "definition": "Gross GMV of cleaned delivered orders minus parent-linked refunded GMV (GMV - refunds).",
        "source": "questions.md Q2 / sql/kpis.sql",
        "caveat": "Not equivalent to Net Revenue or Contribution Margin.",
    },
    "aov": {
        "name": "Average Order Value (AOV)",
        "definition": "Gross GMV divided by cleaned delivered orders.",
        "source": "questions.md Q4",
        "caveat": "Uses gross GMV rather than net revenue.",
    },
    "on_time_pct": {
        "name": "On-Time Delivery %",
        "definition": "Share of cleaned delivered orders with delivered_minutes <= promised_minutes.",
        "source": "questions.md Q5",
        "caveat": "Promised SLA differs by daypart: 15 minutes at night vs 10 minutes during day.",
    },
    "contribution_margin": {
        "name": "Contribution Margin (Method A Primary / Method B Sensitivity)",
        "definition": (
            "Method A: 22% * (Net GMV - Discount) + Delivery Fee - Rider Cost - Packaging (₹7) - Night Store Cost (₹2,300/store-night across all 896 store-nights). "
            "Method B sensitivity deducts 100% of refunds instead of 22%."
        ),
        "source": "cost_sheet.json, cost_rider_by_hour.csv, sql/profitability.sql",
        "caveat": "Excludes corporate SG&A, marketing CAC, and warehouse rent not in cost_sheet.json.",
    },
    "night_repeat_rate": {
        "name": "Night Repeat Rate",
        "definition": "Customers with >=2 delivered night orders since launch / Customers with >=1 delivered night order since launch * 100.",
        "source": "questions.md Q8",
        "caveat": "Measured over an 8-week observation window; does not establish long-term habit formation or causal retention.",
    },
    "refund_rate": {
        "name": "Refund Rate",
        "definition": "Parent-linked refunded GMV / Gross GMV * 100.",
        "source": "questions.md Q9",
        "caveat": "Refund rows (-R) are stamped +6h after the parent order; linked by parent order_id to prevent daypart misclassification.",
    },
    "itt_lift": {
        "name": "Free-Delivery Experiment ITT Lift",
        "definition": "Intention-to-Treat comparison across all 42,000 assigned users (including 0-order users): (Treatment Night Orders/User / Control Night Orders/User - 1) * 100.",
        "source": "experiment_assignment.csv, sql/experiment.sql",
        "caveat": "Statistical significance on order volume does not imply positive financial ROI.",
    },
}


class AnalyticalToolRegistry:
    """Stateful wrapper binding controlled tool methods to verified pipeline outputs."""

    def __init__(self, pipeline_output: dict[str, Any]) -> None:
        self.data = pipeline_output
        self.bundle = pipeline_output["bundle"]
        self.orders: pd.DataFrame = self.bundle["orders"]
        self.cancelled: pd.DataFrame = self.bundle["cancelled"]
        self.stores: pd.DataFrame = self.bundle["stores"]
        self.customers: pd.DataFrame = self.bundle["customers"]
        self.experiment: pd.DataFrame = self.bundle["experiment"]
        self.cost_params = self.bundle["cost_params"]

    def get_kpi(
        self,
        metric: str = "all",
        city: str | None = None,
        period: str = "post_launch",
    ) -> dict[str, Any]:
        """Return verified KPIs for the full 16 weeks or post-launch period, optionally filtered by city."""
        cities = [city] if city else None
        post_only = period != "all_16w"
        kpis = compute_core_kpis(
            self.orders, self.cancelled, post_launch_only=post_only, cities=cities
        )
        return {
            "tool": "get_kpi",
            "scope": {
                "metric": metric,
                "city": city or "All Cities",
                "period": "All 16 Weeks (W1-W16)" if not post_only else "Since Launch (W9-W16)",
                "population": "Cleaned delivered non-test orders",
            },
            "metrics": {k: round(v, 4) if isinstance(v, float) else v for k, v in kpis.items()},
            "source_ref": "analytics/metrics.py::compute_core_kpis | sql/kpis.sql",
        }

    def compare_cities(
        self, daypart: str = "Night", margin_method: str = "method_a"
    ) -> dict[str, Any]:
        """Compare all four cities on Net GMV, order volume, AOV, SLA, refund rate, and contribution margin."""
        dp = "Night" if str(daypart).lower() == "night" else "Day"
        city_gmv = compute_city_net_gmv_ranking(self.orders, post_launch_only=True)
        city_prof = compute_city_profitability(
            self.orders, self.stores, self.cost_params, daypart=dp
        )
        records = []
        cm_col = "cm_per_order_a" if margin_method == "method_a" else "cm_per_order_b"
        tot_col = (
            "contribution_margin_method_a"
            if margin_method == "method_a"
            else "contribution_margin_method_b"
        )
        for row in city_prof.itertuples():
            gmv_row = city_gmv.loc[city_gmv["city"] == row.city].iloc[0]
            records.append(
                {
                    "city": row.city,
                    "daypart": dp,
                    "orders": int(row.delivered_orders),
                    "orders_per_store_night": round(float(row.orders_per_store_night), 2),
                    "aov_inr": round(float(row.aov), 2),
                    "on_time_pct": round(float(row.on_time_pct), 2),
                    "refund_rate_pct": round(float(row.refund_rate_pct), 2),
                    "net_gmv_all_dayparts_inr": round(float(gmv_row["net_gmv"]), 2),
                    "city_rank_net_gmv": int(gmv_row["city_rank_net_gmv"]),
                    "total_contribution_margin_inr": round(float(getattr(row, tot_col)), 2),
                    "cm_per_order_inr": round(float(getattr(row, cm_col)), 2),
                    "cm_per_order_method_a_inr": round(float(row.cm_per_order_a), 2),
                    "cm_per_order_method_b_inr": round(float(row.cm_per_order_b), 2),
                    "night_store_cost_per_order_inr": round(float(row.night_store_cost_per_order), 2),
                    "breakeven_orders_per_store_night": (
                        round(float(row.breakeven_orders_per_store_night_a), 1)
                        if row.breakeven_orders_per_store_night_a < 1e6
                        else None
                    ),
                }
            )
        return {
            "tool": "compare_cities",
            "scope": {
                "daypart": dp,
                "margin_method": margin_method,
                "period": "Since Launch (W9-W16)",
                "population": f"Cleaned {dp.lower()} delivered orders + night-enabled store-night spine",
            },
            "cities": records,
            "source_ref": "analytics/profitability.py::compute_city_profitability | sql/profitability.sql::q7",
        }

    def get_margin_breakdown(
        self,
        daypart: str = "all",
        city: str | None = None,
        margin_method: str = "method_a",
    ) -> dict[str, Any]:
        """Return Night vs Day contribution margin, cost component breakdown, driver bridge, and store metrics."""
        cities = [city] if city else None
        prof = compute_night_vs_day_profitability(
            self.orders, self.stores, self.cost_params, cities=cities
        )
        bridge = compute_profitability_driver_bridge(prof, self.cost_params)
        store_df = compute_store_night_profitability(
            self.orders, self.stores, self.cost_params, cities=cities
        )
        out: dict[str, Any] = {
            "tool": "get_margin_breakdown",
            "scope": {
                "city": city or "All Cities",
                "daypart": daypart,
                "margin_method": margin_method,
                "period": "Since Launch (W9-W16)",
                "population": "Cleaned delivered orders + 16 night-enabled stores x 56 nights",
            },
            "night": {k: round(v, 2) if isinstance(v, float) else v for k, v in prof["night"].items()},
            "day": {k: round(v, 2) if isinstance(v, float) else v for k, v in prof["day"].items()},
            "gross_margin_pct": round(self.cost_params.gross_margin_on_goods * 100.0, 2),
            "cogs_share_pct": round((1.0 - self.cost_params.gross_margin_on_goods) * 100.0, 2),
            "rider_cost_gap_night_minus_day": round(
                prof["night"]["rider_cost_per_order"] - prof["day"]["rider_cost_per_order"], 2
            ),
            "breakeven_orders_per_store_night_a": round(prof["breakeven_orders_per_store_night_a"], 2),
            "actual_orders_per_store_night": round(prof["actual_orders_per_store_night"], 2),
            "driver_bridge": bridge.assign(
                impact_inr_per_order=lambda d: d["impact_inr_per_order"].round(2)
            ).to_dict(orient="records"),
            "store_summary_extremes": {
                "worst_store": store_df.round(2).iloc[0][["store_id", "city", "night_orders", "orders_per_night", "cm_per_order_a"]].to_dict(),
                "best_store": store_df.round(2).iloc[-1][["store_id", "city", "night_orders", "orders_per_night", "cm_per_order_a"]].to_dict(),
            },
            "source_ref": "analytics/profitability.py | sql/profitability.sql::q6",
        }
        return out

    def analyze_experiment(self, city: str | None = None) -> dict[str, Any]:
        """Return Intention-to-Treat free-delivery experiment metrics, balance checks, spillover, and ROI."""
        cities = [city] if city else None
        res = run_experiment_analysis(
            self.orders, self.customers, self.experiment, cities=cities
        )
        return {
            "tool": "analyze_experiment",
            "scope": {
                "city": city or "All Cities",
                "period": "Since Launch (W9-W16)",
                "population": f"All {res['assigned_users_total']:,} eligible assigned users (ITT denominator, incl. 0-order users)",
            },
            "assigned_users_total": res["assigned_users_total"],
            "control_users": res["control_users"],
            "free_delivery_users": res["free_delivery_users"],
            "control_night_orders": res["control_night_orders"],
            "free_delivery_night_orders": res["free_delivery_night_orders"],
            "primary_itt": {k: round(v, 6) for k, v in res["primary_itt"].items()},
            "conversion_itt": {k: round(v, 4) for k, v in res["conversion_itt"].items()},
            "intensity_among_buyers": {
                k: round(v, 4) if isinstance(v, float) else v
                for k, v in res["intensity_among_buyers"].items()
            },
            "day_spillover_itt": {k: round(v, 6) for k, v in res["day_spillover_itt"].items()},
            "unit_economics_itt": {
                **{
                    k: round(v, 4) if isinstance(v, float) else v
                    for k, v in res["unit_economics_itt"].items()
                },
                "total_var_cm_gap_control_minus_free_a": round(
                    res["unit_economics_itt"]["control_total_var_cm_a"]
                    - res["unit_economics_itt"]["free_delivery_total_var_cm_a"],
                    2,
                ),
            },
            "balance_checks": {
                k: round(v, 4) if isinstance(v, float) else v
                for k, v in res["balance_checks"].items()
            },
            "city_segments": res["city_segments"].round(4).to_dict(orient="records"),
            "source_ref": "analytics/experimentation.py | sql/experiment.sql::q12",
        }

    def get_customer_metrics(self, city: str | None = None) -> dict[str, Any]:
        """Return night repeat rate, buyer penetration, Pareto concentration, and observational day comparison."""
        cities = [city] if city else None
        res = analyze_customer_behavior(self.orders, self.customers, cities=cities)
        return {
            "tool": "get_customer_metrics",
            "scope": {
                "city": city or "All Cities",
                "period": "Since Launch (W9-W16, 8 weeks)",
                "population": "Cleaned delivered orders joined to 42,000 customers",
                "caveat": "Observational metrics only; 8-week window cannot prove long-term habit formation or causality.",
            },
            "total_customers": res["total_customers"],
            "night_buyers": res["night_buyers"],
            "night_penetration_pct": round(res["night_penetration_pct"], 2),
            "one_time_night_buyers": res["one_time_night_buyers"],
            "repeat_night_buyers": res["repeat_night_buyers"],
            "night_repeat_rate_pct": round(res["night_repeat_rate_pct"], 2),
            "concentration_top_pct": 20,
            "top_20_pct_gmv_share": round(res["top_20_pct_gmv_share"], 2),
            "top_20_pct_order_share": round(res["top_20_pct_order_share"], 2),
            "segment_summary": res["segment_summary"].round(2).to_dict(orient="records"),
            "observational_day_comparison": res["observational_day_comparison"]
            .round(3)
            .to_dict(orient="records"),
            "source_ref": "analytics/segmentation.py | sql/kpis.sql::q8",
        }

    def run_scenario(
        self,
        cities: list[str] | None = None,
        volume_change_pct: float = 0.0,
        aov_change_pct: float = 0.0,
        delivery_fee_inr: float | None = None,
        free_delivery_share: float | None = None,
        rider_cost_change_pct: float = 0.0,
        packaging_cost_inr: float | None = None,
        active_stores_per_city: int = 4,
        store_cost_change_pct: float = 0.0,
        margin_method: str = "method_a",
        name: str = "Copilot Simulation",
    ) -> dict[str, Any]:
        """Run a hypothetical financial what-if simulation using transparent unit-economics formulas."""
        city_tuple = tuple(cities) if cities else ("Bengaluru", "Mumbai", "Gurugram", "Hyderabad")
        inputs = ScenarioInputs(
            name=name,
            cities=city_tuple,
            volume_multiplier=1.0 + volume_change_pct / 100.0,
            aov_multiplier=1.0 + aov_change_pct / 100.0,
            delivery_fee_inr=delivery_fee_inr,
            free_delivery_share=free_delivery_share,
            rider_cost_multiplier=1.0 + rider_cost_change_pct / 100.0,
            packaging_cost_inr=packaging_cost_inr,
            night_store_cost_multiplier=1.0 + store_cost_change_pct / 100.0,
            active_stores_per_city=max(1, min(4, int(active_stores_per_city))),
            margin_method="method_b" if margin_method == "method_b" else "method_a",
        )
        out = simulate_scenario(self.orders, self.stores, self.cost_params, inputs)
        base_info = self.data["profitability"]["night"]
        eff_fee = (
            delivery_fee_inr
            if delivery_fee_inr is not None
            else round(base_info["delivery_fee_per_order"] / (1.0 - 0.5369), 2)
        )
        out["applied_unit_assumptions"] = {
            "rider_cost_per_order_inr": round(58.0 * (1.0 + rider_cost_change_pct / 100.0), 2),
            "paid_delivery_fee_inr": round(float(delivery_fee_inr) if delivery_fee_inr is not None else 25.0, 2),
            "free_delivery_waiver_pct": round(
                (free_delivery_share * 100.0) if free_delivery_share is not None else 53.69, 2
            ),
            "active_stores_per_city": max(1, min(4, int(active_stores_per_city))),
        }
        out["tool"] = "run_scenario"
        out["caveat"] = "Hypothetical sensitivity simulation based on linear unit-economics assumptions; NOT a causal forecast."
        out["source_ref"] = "analytics/scenarios.py::simulate_scenario"
        return out

    def retrieve_metric_definition(self, term: str) -> dict[str, Any]:
        """Retrieve exact challenge definition, formula, source, and caveat for a business term."""
        t = term.lower().strip()
        matches = {
            k: v
            for k, v in METRIC_DEFINITIONS.items()
            if t in k or t in v["name"].lower() or t in v["definition"].lower()
        }
        if not matches:
            matches = METRIC_DEFINITIONS
        return {
            "tool": "retrieve_metric_definition",
            "query": term,
            "definitions": matches,
            "source_ref": "questions.md, cost_sheet.json, analytics/config.py",
        }

    def get_data_quality_audit(self) -> dict[str, Any]:
        """Return cleaning audit numbers, duplicates, UTC rows, refund linkage, and validation status."""
        audit = self.bundle["audit"].to_dict()
        checks = [c.to_dict() for c in self.data["validations"]]
        return {
            "tool": "get_data_quality_audit",
            "audit": {k: v for k, v in audit.items() if k != "city_variants_normalized"},
            "validation_checks": checks,
            "source_ref": "analytics/cleaning.py | analytics/validation.py | sql/cleaning.sql",
        }

    def get_hourly_and_weekly_trends(self, view: str = "both") -> dict[str, Any]:
        """Return hourly night performance (00-03 IST) and weekly post-launch trend (W9-W16)."""
        hourly = compute_hourly_profile(self.orders, post_launch_only=True)
        night_hourly = hourly.loc[hourly["order_hour_ist"] < 4].round(2).to_dict(orient="records")
        weekly = compute_weekly_trends(self.orders)
        night_weekly = (
            weekly.loc[weekly["daypart"] == "Night"]
            .assign(week_start_date=lambda d: d["week_start_date"].astype(str))
            .round(2)
            .to_dict(orient="records")
        )
        return {
            "tool": "get_hourly_and_weekly_trends",
            "night_hourly_00_to_03": night_hourly,
            "night_weekly_w9_to_w16": night_weekly,
            "source_ref": "analytics/metrics.py::compute_hourly_profile, compute_weekly_trends",
        }

    def generate_cfo_report(self) -> dict[str, Any]:
        """Return structured executive briefing data synthesizing KPIs, profitability, RCT, and scenarios."""
        presets = build_preset_scenarios(
            self.orders, self.stores, self.cost_params, margin_method="method_a"
        )
        return {
            "tool": "generate_cfo_report",
            "challenge_answers": self.data["challenge_answers"],
            "kpi_summary": self.get_kpi()["metrics"],
            "margin_breakdown": self.get_margin_breakdown(),
            "city_comparison": self.compare_cities(daypart="Night")["cities"],
            "experiment": self.analyze_experiment(),
            "scenarios": presets[
                [
                    "scenario_name",
                    "projected_orders_8w",
                    "projected_cm_8w",
                    "projected_cm_per_order",
                    "cm_delta_vs_baseline_8w",
                    "breakeven_orders_per_store_night",
                ]
            ]
            .round(2)
            .to_dict(orient="records"),
            "source_ref": "Full validated NightOwl analytical pipeline",
        }

    def openai_tool_schemas(self) -> list[dict[str, Any]]:
        """OpenAI function-calling schema definitions for all approved analytical tools."""
        return [
            {
                "type": "function",
                "function": {
                    "name": "get_kpi",
                    "description": "Get verified Zippto business KPIs (delivered orders, GMV, Net GMV, AOV, on-time %, refund %, repeat rate, cancellation rate).",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "metric": {"type": "string", "description": "Metric focus or 'all'"},
                            "city": {"type": "string", "enum": ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"]},
                            "period": {"type": "string", "enum": ["post_launch", "all_16w"]},
                        },
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "compare_cities",
                    "description": "Compare Bengaluru, Mumbai, Gurugram, and Hyderabad on Net GMV, Night/Day CM per order, density, and break-even.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "daypart": {"type": "string", "enum": ["Night", "Day"]},
                            "margin_method": {"type": "string", "enum": ["method_a", "method_b"]},
                        },
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "get_margin_breakdown",
                    "description": "Get detailed Night vs Day contribution margin, cost component breakdown, driver bridge, and store extremes.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "daypart": {"type": "string", "enum": ["all", "Night", "Day"]},
                            "city": {"type": "string", "enum": ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"]},
                            "margin_method": {"type": "string", "enum": ["method_a", "method_b"]},
                        },
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "analyze_experiment",
                    "description": "Get Intention-to-Treat randomized free-delivery experiment results, confidence intervals, p-values, balance checks, day spillover, and variable margin ROI.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "city": {"type": "string", "enum": ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"]},
                        },
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "get_customer_metrics",
                    "description": "Get night customer repeat rate, frequency distribution, buyer penetration, and pre/post observational daytime activity.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "city": {"type": "string", "enum": ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"]},
                        },
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "run_scenario",
                    "description": "Simulate hypothetical what-if unit economics changes (rider cost %, AOV %, volume %, delivery fee, free delivery waiver share, store count).",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "cities": {"type": "array", "items": {"type": "string"}},
                            "volume_change_pct": {"type": "number"},
                            "aov_change_pct": {"type": "number"},
                            "delivery_fee_inr": {"type": "number"},
                            "free_delivery_share": {"type": "number"},
                            "rider_cost_change_pct": {"type": "number"},
                            "packaging_cost_inr": {"type": "number"},
                            "active_stores_per_city": {"type": "integer"},
                            "store_cost_change_pct": {"type": "number"},
                            "margin_method": {"type": "string", "enum": ["method_a", "method_b"]},
                        },
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "retrieve_metric_definition",
                    "description": "Retrieve exact definitions, formulas, and caveats for business terms (night_order, net_gmv, contribution_margin, itt_lift, etc.).",
                    "parameters": {
                        "type": "object",
                        "properties": {"term": {"type": "string"}},
                        "required": ["term"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "get_data_quality_audit",
                    "description": "Get raw vs cleaned counts, duplicate removal, UTC timestamp audit, and reconciliation check results.",
                    "parameters": {"type": "object", "properties": {}},
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "get_hourly_and_weekly_trends",
                    "description": "Get hourly night breakdown (00:00–03:59 IST) and weekly night trend (Weeks 9–16).",
                    "parameters": {"type": "object", "properties": {}},
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "generate_cfo_report",
                    "description": "Compile complete executive CFO report metrics across KPIs, unit economics, city ranking, experiment, and scenarios.",
                    "parameters": {"type": "object", "properties": {}},
                },
            },
        ]

    def execute_tool(self, tool_name: str, arguments: dict[str, Any] | str | None = None) -> dict[str, Any]:
        """Dispatch a tool call safely with parsed arguments."""
        if isinstance(arguments, str):
            args = json.loads(arguments) if arguments.strip() else {}
        else:
            args = dict(arguments or {})

        dispatch = {
            "get_kpi": self.get_kpi,
            "compare_cities": self.compare_cities,
            "get_margin_breakdown": self.get_margin_breakdown,
            "analyze_experiment": self.analyze_experiment,
            "get_customer_metrics": self.get_customer_metrics,
            "run_scenario": self.run_scenario,
            "retrieve_metric_definition": self.retrieve_metric_definition,
            "get_data_quality_audit": self.get_data_quality_audit,
            "get_hourly_and_weekly_trends": self.get_hourly_and_weekly_trends,
            "generate_cfo_report": self.generate_cfo_report,
        }
        if tool_name not in dispatch:
            return {"error": f"Unknown tool: {tool_name}"}
        return dispatch[tool_name](**args)
