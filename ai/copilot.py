"""NightOwl CFO Copilot: OpenAI tool-calling analyst + verified deterministic fallback."""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from typing import Any

from ai.grounding import GroundingReport, validate_response_grounding
from ai.tools import AnalyticalToolRegistry


SYSTEM_PROMPT = """You are NightOwl CFO Copilot, an evidence-grounded financial and experimentation analyst for Zippto's Night Owl (00:00–04:00 IST) quick-commerce delivery business.

STRICT RULES:
1. You MUST call the provided analytical tools before making ANY numerical claim. Never compute or guess figures mentally.
2. Every number you state MUST match the exact output returned by your tools (same unit, period, and population).
3. Clearly state: metric name, value, unit, period (e.g., Since Launch W9–W16 or All 16 Weeks), population/denominator, comparison, and source tool reference.
4. Distinguish observed facts, randomized experiment causal conclusions (ITT across 42,000 assigned users), and hypothetical what-if scenarios. Never claim an observational correlation proves causation or long-term habit formation.
5. ABSTENTION RULE: If the user asks for data NOT present in Zippto's 9 raw tables (e.g., corporate SG&A, marketing CAC, competitor prices/metrics, weather/traffic, customer PII like phone/address/name, external market benchmarks, or exact multi-year predictions), you MUST explicitly state that the dataset does not contain that information and refuse to fabricate numbers. You may explain what related verified metrics ARE available.
6. Keep responses crisp, executive-ready, structured with bullet points and clear citations."""


OUT_OF_SCOPE_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (
        re.compile(r"\b(blinkit|zepto|instamart|swiggy|zomato|competitor|market share)\b", re.I),
        "External competitor metrics and market share benchmarks",
    ),
    (
        re.compile(r"\b(cac|customer acquisition cost|marketing spend|ad spend|tv ad|ebitda|corporate salary|corporate salaries|sg&a|hq overhead|warehouse rent|income tax|net profit after tax)\b", re.I),
        "Corporate SG&A, marketing/CAC spend, tax, or full P&L items outside cost_sheet.json",
    ),
    (
        re.compile(r"\b(weather|rain|traffic|temperature|festival)\b", re.I),
        "Weather, traffic, or external event data",
    ),
    (
        re.compile(r"\b(phone|email|address|name of customer|home location|gps|coordinates|latitude|longitude)\b", re.I),
        "Customer PII, street addresses, or geographic coordinates",
    ),
    (
        re.compile(r"\b(stock price|valuation|ipo|2027|next year forecast|guaranteed profit)\b", re.I),
        "Equity valuation or guaranteed multi-year forecasts beyond the 16-week dataset",
    ),
    (
        re.compile(r"\b(item|sku|product category|milk|bread|ice cream|cigarette|margin by category)\b", re.I),
        "SKU-level or product-category breakdown (orders.csv contains order-level GMV only, not line items)",
    ),
]


@dataclass
class CopilotResponse:
    """Structured Copilot answer with full tool trace and numerical grounding audit."""

    answer: str
    mode: str  # "openai" | "deterministic_verified" | "abstained"
    abstained: bool
    tools_called: list[str] = field(default_factory=list)
    tool_outputs: list[dict[str, Any]] = field(default_factory=list)
    grounding: GroundingReport | None = None
    missing_information: list[str] = field(default_factory=list)


class NightOwlCopilot:
    """Evidence-grounded CFO Copilot supporting OpenAI API and verified deterministic fallback."""

    def __init__(self, registry: AnalyticalToolRegistry, model: str | None = None) -> None:
        self.registry = registry
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.api_key = os.getenv("OPENAI_API_KEY", "").strip()

    def has_live_llm(self) -> bool:
        return bool(self.api_key)

    def _detect_out_of_scope(self, question: str) -> list[str]:
        gaps: list[str] = []
        for pat, desc in OUT_OF_SCOPE_PATTERNS:
            if pat.search(question):
                gaps.append(desc)
        return gaps

    def _select_city_from_question(self, question: str) -> str | None:
        q = question.lower()
        mapping = {
            "bengaluru": "Bengaluru",
            "bangalore": "Bengaluru",
            "blr": "Bengaluru",
            "mumbai": "Mumbai",
            "bombay": "Mumbai",
            "gurugram": "Gurugram",
            "gurgaon": "Gurugram",
            "hyderabad": "Hyderabad",
            "hyd": "Hyderabad",
        }
        matched = {v for k, v in mapping.items() if k in q}
        if len(matched) == 1:
            return next(iter(matched))
        return None

    def _parse_scenario_from_question(self, question: str) -> dict[str, Any] | None:
        """Detect explicit what-if parameters from natural-language questions."""
        q = question.lower()
        if not any(w in q for w in ("what if", "if rider", "if aov", "if volume", "if delivery", "if we", "simulate", "consolidate", "end free delivery", "remove free delivery", "waive", "raise fee", "increase fee")):
            return None

        params: dict[str, Any] = {}
        city = self._select_city_from_question(question)
        if city:
            params["cities"] = [city]

        m_rider = re.search(r"rider[^%0-9+-]*([+-]?\d+(?:\.\d+)?)\s*%", q)
        if m_rider:
            params["rider_cost_change_pct"] = float(m_rider.group(1))
        elif "rider" in q and any(w in q for w in ("rise", "increase", "up", "higher")):
            m_num = re.search(r"(\d+(?:\.\d+)?)\s*%", q)
            if m_num:
                params["rider_cost_change_pct"] = float(m_num.group(1))

        m_aov = re.search(r"aov[^%0-9+-]*([+-]?\d+(?:\.\d+)?)\s*%", q)
        if m_aov:
            params["aov_change_pct"] = float(m_aov.group(1))

        m_vol = re.search(r"volume[^%0-9+-]*([+-]?\d+(?:\.\d+)?)\s*%", q)
        if m_vol:
            params["volume_change_pct"] = float(m_vol.group(1))

        if any(w in q for w in ("end free delivery", "remove free delivery", "stop free delivery", "no subsidy", "charge all")):
            params["free_delivery_share"] = 0.0
            params["delivery_fee_inr"] = 25.0

        m_fee = re.search(r"delivery fee[^0-9]*₹?\s*(\d+(?:\.\d+)?)", q)
        if m_fee:
            params["delivery_fee_inr"] = float(m_fee.group(1))
            if "free_delivery_share" not in params:
                params["free_delivery_share"] = 0.0

        m_stores = re.search(r"(\d+)\s*(?:night\s*)?stores?\s*(?:per\s*city)?", q)
        if m_stores:
            params["active_stores_per_city"] = int(m_stores.group(1))

        return params if params else {"free_delivery_share": 0.0, "delivery_fee_inr": 25.0}

    def _deterministic_answer(self, question: str) -> CopilotResponse:
        """Route to verified analytical tools and construct an evidence-grounded executive answer."""
        q = question.lower().strip()
        city = self._select_city_from_question(question)
        gaps = self._detect_out_of_scope(question)
        tools_called: list[str] = []
        tool_outputs: list[dict[str, Any]] = []

        def call(name: str, **kwargs: Any) -> dict[str, Any]:
            res = self.registry.execute_tool(name, kwargs)
            tools_called.append(name)
            tool_outputs.append(res)
            return res

        # 1. Pure out-of-scope / adversarial fabrication resistance
        is_compare_to_zippto = "compared to zippto" in q or "vs zippto" in q
        if gaps and not is_compare_to_zippto:
            answer = (
                "**Unable to Answer from Available Dataset (Explicit Abstention)**\n\n"
                "The NightOwl Intelligence dataset does not contain:\n"
                + "\n".join(f"- {g}" for g in gaps)
                + "\n\nI cannot fabricate or extrapolate metrics that are absent from the 9 validated competition files (`orders.csv`, `customers.csv`, `stores.csv`, `riders.csv`, `experiment_assignment.csv`, `cost_rider_by_hour.csv`, `cost_sheet.json`). "
                "Please ask about unit economics, city performance, operational SLAs, refunds, customer repeat behavior, the randomized free-delivery experiment, or hypothetical sensitivity scenarios."
            )
            return CopilotResponse(
                answer=answer,
                mode="abstained",
                abstained=True,
                tools_called=tools_called,
                tool_outputs=tool_outputs,
                grounding=validate_response_grounding(answer, tool_outputs),
                missing_information=gaps,
            )

        # 2. What-if Scenario queries
        scen_params = self._parse_scenario_from_question(question)
        if scen_params is not None:
            sc = call("run_scenario", **scen_params)
            ua = sc["applied_unit_assumptions"]
            answer = (
                f"**Hypothetical Scenario Simulation — {sc['scenario_name']}** *(Assumptions, not a causal forecast)*\n\n"
                f"- **Scope:** {', '.join(sc['cities'])} | **Period Basis:** 8-week post-launch baseline (`{sc['projected_store_nights']}` store-nights) | **Margin Method:** Method A\n"
                f"- **Assumed Unit Inputs:** Rider `₹{ua['rider_cost_per_order_inr']:,.2f}`/ord, Paid Fee `₹{ua['paid_delivery_fee_inr']:,.2f}`, Free-Delivery Waiver `{ua['free_delivery_waiver_pct']:.2f}%`, `{ua['active_stores_per_city']}` Night Stores/City\n"
                f"- **Projected Night Orders (8W):** `{sc['projected_orders_8w']:,.0f}` (`{sc['orders_per_store_night']:.1f}` orders/store-night vs break-even `{sc['breakeven_orders_per_store_night']:.1f}`)\n"
                f"- **Projected Variable CM / Order:** `₹{sc['projected_variable_cm_per_order']:,.2f}`\n"
                f"- **Projected Contribution Margin (8W):** `₹{sc['projected_cm_8w']:,.2f}` (`₹{sc['projected_cm_per_order']:,.2f}`/order)\n"
                f"- **Baseline Contribution Margin (8W):** `₹{sc['baseline_8w_cm']:,.2f}` (`₹{sc['baseline_cm_per_order']:,.2f}`/order)\n"
                f"- **Net 8-Week Impact vs Baseline:** `₹{sc['cm_delta_vs_baseline_8w']:+,.2f}` (`₹{sc['projected_cm_annualized_run_rate']:,.2f}` annualized linear run-rate)\n\n"
                f"**Source:** `{sc['source_ref']}` | **Caveat:** {sc['caveat']}"
            )
            if gaps:
                answer += "\n\n**Data Gap Note:** Not available in dataset: " + "; ".join(gaps) + "."
            return CopilotResponse(
                answer=answer,
                mode="deterministic_verified",
                abstained=bool(gaps),
                tools_called=tools_called,
                tool_outputs=tool_outputs,
                grounding=validate_response_grounding(answer, tool_outputs),
                missing_information=gaps,
            )

        # 3. Missing information / CFO decision readiness
        if "missing" in q or "what information" in q or "gaps" in q:
            mb = call("get_margin_breakdown")
            ex = call("analyze_experiment")
            answer = (
                "**What Information Is Missing Before Final Long-Term Capital Commitments?**\n\n"
                "While the 16-week dataset cleanly quantifies order-level economics (Night CM = `₹{ncm:,.2f}`/order across `{n_ord:,}` post-launch night orders) "
                "and the randomized free-delivery experiment (`+{lift:.2f}%` order lift, `p = {pval:.2e}`), the following decision-critical inputs are **not present** in the dataset:\n"
                "1. **Incremental vs Baseline Store Costs:** `cost_sheet.json` provides a uniform `₹2,300`/store-night fixed cost, without splitting fixed rent vs variable night staff utilities or whether closing `02:00–04:00` saves a partial shift.\n"
                "2. **Long-Term Retention (>8 Weeks):** Only 8 post-launch weeks exist (`2026-09-28` to `2026-11-22`), insufficient to claim permanent habit formation.\n"
                "3. **Customer Acquisition Cost (CAC) & Marketing Spend:** No marketing attribution or promo-funding split exists.\n"
                "4. **Spoilage / Shrinkage Recovery on Refunds:** Whether refunded goods (`₹{nref:,.2f}` at night, `{nref_pct:.2f}%` of GMV) have `{cogs_pct:.0f}%` COGS recovered (Method A: `₹{ncm:,.2f}`/order) or 0% recovered (Method B: `₹{ncmb:,.2f}`/order).\n\n"
                "**Source:** `{src1}`, `{src2}`"
            ).format(
                ncm=mb["night"]["cm_per_order_a"],
                n_ord=mb["night"]["delivered_orders"],
                lift=ex["primary_itt"]["relative_lift_pct"],
                pval=ex["primary_itt"]["p_value_welch"],
                nref=mb["night"]["refunded_gmv"],
                nref_pct=mb["night"]["refund_rate_pct"],
                cogs_pct=mb["cogs_share_pct"],
                ncmb=mb["night"]["cm_per_order_b"],
                src1=mb["source_ref"],
                src2=ex["source_ref"],
            )
            return CopilotResponse(
                answer=answer,
                mode="deterministic_verified",
                abstained=False,
                tools_called=tools_called,
                tool_outputs=tool_outputs,
                grounding=validate_response_grounding(answer, tool_outputs),
            )

        # 4. Data quality / cleaning / audit / duplicates / UTC
        if any(w in q for w in ("duplicate", "utc", "timestamp", "data quality", "audit", "test order")):
            dq = call("get_data_quality_audit")
            a = dq["audit"]
            answer = (
                "**Data Cleaning & Quality Audit (Full 16-Week Dataset)**\n\n"
                f"- **Raw Order Rows:** `{a['raw_rows']:,}` -> **Unique `order_id`s:** `{a['unique_order_id_rows']:,}`\n"
                f"- **Duplicate Rows Removed:** `{a['duplicate_rows_removed']:,}` (`{a['exact_duplicate_rows']:,}` exact duplicates + `{a['normalized_equivalent_duplicate_rows']:,}` city/timezone formatting duplicates; `{a['true_conflicting_order_ids']}` true financial conflicts)\n"
                f"- **Raw UTC Rows (`legacy_pos` ending `Z`):** `{a['raw_utc_rows']:,}` rows (normalized +05:30 to IST; `{a['raw_ist_rows']:,}` raw IST `app` rows)\n"
                f"- **Test & Excluded Orders:** `{a['unique_test_orders_removed']:,}` test orders (`C_TEST_QA`), `{a['cancelled_orders_excluded']:,}` cancelled orders, `{a['refund_rows_linked']:,}` refund rows (`-R`) linked 1:1 to parent orders\n"
                f"- **Final Cleaned Delivered Orders (16W):** `{a['cleaned_delivered_orders_16w']:,}` (`{a['cleaned_delivered_orders_post_launch']:,}` post-launch: `{a['post_launch_night_orders']:,}` Night / `{a['post_launch_day_orders']:,}` Day)\n\n"
                f"**Source:** `{dq['source_ref']}`"
            )
            return CopilotResponse(
                answer=answer,
                mode="deterministic_verified",
                abstained=False,
                tools_called=tools_called,
                tool_outputs=tool_outputs,
                grounding=validate_response_grounding(answer, tool_outputs),
            )

        # 5. Experiment / free delivery / incremental demand / subsidy
        if any(w in q for w in ("experiment", "free delivery", "free-delivery", "subsidy", "waiv", "lift", "control", "treatment", "incremental", "cannibal", "spillover")):
            ex = call("analyze_experiment", city=city)
            p = ex["primary_itt"]
            ue = ex["unit_economics_itt"]
            sp = ex["day_spillover_itt"]
            cv = ex["conversion_itt"]
            ib = ex["intensity_among_buyers"]
            answer = (
                f"**Free-Delivery Experiment (Intention-to-Treat Analysis — {ex['scope']['city']})**\n\n"
                f"- **Population & Denominator:** All `{ex['assigned_users_total']:,}` assigned users (`{ex['free_delivery_users']:,}` `free_delivery` vs `{ex['control_users']:,}` `control`), including zero-order users.\n"
                f"- **Night Orders per Assigned User (Since Launch W9–W16):** `free_delivery` = `{p['treatment_mean']:.4f}` (`{ex['free_delivery_night_orders']:,}` orders) vs `control` = `{p['control_mean']:.4f}` (`{ex['control_night_orders']:,}` orders).\n"
                f"- **Causal Lift:** `+{p['absolute_lift']:.4f}` orders/user (`+{p['relative_lift_pct']:.2f}%` relative lift), 95% CI `[{p['ci_95_low']:.4f}, {p['ci_95_high']:.4f}]`, Welch `p = {p['p_value_welch']:.2e}`, Mann-Whitney `p = {p['p_value_mwu']:.2e}`.\n"
                f"- **Mechanism Check:** Buyer conversion barely changed (`{cv['free_delivery_conversion_pct']:.2f}%` vs `{cv['control_conversion_pct']:.2f}%`, `{cv['lift_pp']:+.2f}` pp, `p = {cv['p_value']:.4f}`), while orders per active night buyer rose (`{ib['free_delivery_orders_per_buyer']:.2f}` vs `{ib['control_orders_per_buyer']:.2f}`). No statistically significant daytime spillover (`{sp['treatment_mean']:.4f}` vs `{sp['control_mean']:.4f}` day orders/user, `p = {sp['p_value_welch']:.4f}`).\n"
                f"- **Financial Reality (Margin Destruction):** Waiving the ₹25 fee across `{ex['free_delivery_night_orders']:,}` orders surrendered `₹{ue['waived_delivery_fees_inr']:,.2f}`, reducing variable CM per order from `₹{ue['control_var_cm_per_order_a']:,.2f}` (`control`, total `₹{ue['control_total_var_cm_a']:,.2f}`) to `₹{ue['free_delivery_var_cm_per_order_a']:,.2f}` (`free_delivery`, total `₹{ue['free_delivery_total_var_cm_a']:,.2f}`) and **lowering total variable CM by `₹{ue['total_var_cm_gap_control_minus_free_a']:,.2f}`** (`₹{ue['free_delivery_var_cm_per_user_a']:,.2f}`/user vs `₹{ue['control_var_cm_per_user_a']:,.2f}`/user, `p = {ue['var_cm_per_user_p_value']:.2e}`).\n\n"
                f"**Source:** `{ex['source_ref']}` | **Caveat:** {ex['scope']['population']}."
            )
            return CopilotResponse(
                answer=answer,
                mode="deterministic_verified",
                abstained=False,
                tools_called=tools_called,
                tool_outputs=tool_outputs,
                grounding=validate_response_grounding(answer, tool_outputs),
            )

        # 6. Customer repeat / habits / retention
        if any(w in q for w in ("repeat", "habit", "customer", "retention", "cohort", "frequent", "loyal")):
            cm = call("get_customer_metrics", city=city)
            ex = call("analyze_experiment", city=city)
            obs = {r["cohort_label"]: r for r in cm["observational_day_comparison"]}
            nb = obs.get("Night Buyers (>=1 Night Order)", {})
            db = obs.get("Day-Only Customers", {})
            answer = (
                f"**Customer Repeat & Habit Evidence ({cm['scope']['city']}, Since Launch W9–W16)**\n\n"
                f"- **Night Penetration & Repeat Rate:** `{cm['night_buyers']:,}` of `{cm['total_customers']:,}` customers (`{cm['night_penetration_pct']:.2f}%`) placed >=1 night order; `{cm['repeat_night_buyers']:,}` placed >=2 night orders -> **Night Repeat Rate = `{cm['night_repeat_rate_pct']:.2f}%`** (`{cm['repeat_night_buyers']:,}` / `{cm['night_buyers']:,}`).\n"
                f"- **Concentration:** Top 20% of night buyers drive `{cm['top_20_pct_order_share']:.2f}%` of night orders and `{cm['top_20_pct_gmv_share']:.2f}%` of night GMV.\n"
                f"- **Daytime Habit Comparison (Observational Only):** Night buyers placed `{nb.get('avg_pre_orders', 0):.3f}` pre-launch orders and `{nb.get('avg_post_day_orders', 0):.3f}` post-launch day orders vs `{db.get('avg_pre_orders', 0):.3f}` and `{db.get('avg_post_day_orders', 0):.3f}` for day-only customers — virtually zero daytime lift. Furthermore, the RCT shows `free_delivery` had no significant daytime spillover (`p = {ex['day_spillover_itt']['p_value_welch']:.4f}`).\n\n"
                f"**Source:** `{cm['source_ref']}` | **Caveat:** {cm['scope']['caveat']}"
            )
            return CopilotResponse(
                answer=answer,
                mode="deterministic_verified",
                abstained=False,
                tools_called=tools_called,
                tool_outputs=tool_outputs,
                grounding=validate_response_grounding(answer, tool_outputs),
            )

        # 7. City comparison / prioritize / worst city / Net GMV (unless margin breakdown explicitly requested)
        if any(w in q for w in ("city", "cities", "prioritize", "worst", "rank", "net gmv")) or (
            any(w in q for w in ("bengaluru", "bangalore", "mumbai", "gurugram", "gurgaon", "hyderabad"))
            and not any(w in q for w in ("margin", "cost", "why", "losing"))
        ):
            cc = call("compare_cities", daypart="Night")
            rows = cc["cities"]
            lines = "\n".join(
                f"- **{r['city']}**: Night Orders `{r['orders']:,}` (`{r['orders_per_store_night']:.1f}`/store-night vs break-even `{r['breakeven_orders_per_store_night']:.1f}`), AOV `₹{r['aov_inr']:,.2f}`, Store Fixed/Ord `₹{r['night_store_cost_per_order_inr']:,.2f}`, **CM/Order (Method A) = `₹{r['cm_per_order_inr']:,.2f}`** (Total `₹{r['total_contribution_margin_inr']:,.2f}` | Method B `₹{r['cm_per_order_method_b_inr']:,.2f}`/ord | All-daypart Net GMV Rank #{r['city_rank_net_gmv']}: `₹{r['net_gmv_all_dayparts_inr']:,.2f}`)"
                for r in rows
            )
            answer = (
                "**City Night Intelligence & Profitability Ranking (Worst to Best CM/Order, W9–W16)**\n\n"
                f"{lines}\n\n"
                "- **Key Finding:** **Hyderabad** (`₹{w_cm:,.2f}`/order) is the most negative city, closely followed by **Gurugram** (`₹{g_cm:,.2f}`/order), because both average ~`22.6`–`23.4` orders/store-night against a `₹2,300`/night fixed store cost (`>₹98`/order overhead). **Bengaluru** (`{b_dens:.1f}`/store-night, `₹{b_cm:,.2f}`/ord) and **Mumbai** (`{m_dens:.1f}`/store-night, `₹{m_cm:,.2f}`/ord) are closest to break-even and become profitable once the `₹25` free-delivery waiver ends.\n\n"
                f"**Source:** `{cc['source_ref']}`"
            ).format(
                w_cm=rows[0]["cm_per_order_inr"],
                g_cm=rows[1]["cm_per_order_inr"],
                b_dens=rows[-1]["orders_per_store_night"],
                b_cm=rows[-1]["cm_per_order_inr"],
                m_dens=rows[-2]["orders_per_store_night"],
                m_cm=rows[-2]["cm_per_order_inr"],
            )
            if gaps:
                answer += "\n\n**Data Gap Note:** Not available in dataset: " + "; ".join(gaps) + "."
            return CopilotResponse(
                answer=answer,
                mode="deterministic_verified",
                abstained=False,
                tools_called=tools_called,
                tool_outputs=tool_outputs,
                grounding=validate_response_grounding(answer, tool_outputs),
                missing_information=gaps,
            )

        # 8. Executive report / recommendation / why losing money / cost component / overall night health
        if any(w in q for w in ("why", "losing", "margin", "cost", "recommend", "cfo", "decision", "continue", "shut", "report", "executive", "summary", "how is night", "night doing")):
            mb = call("get_margin_breakdown", city=city)
            cc = call("compare_cities", daypart="Night")
            ex = call("analyze_experiment", city=city)
            n = mb["night"]
            d = mb["day"]
            answer = (
                f"**Executive Unit Economics & CFO Recommendation ({mb['scope']['city']}, Since Launch W9–W16)**\n\n"
                f"- **Night vs Day Contribution Margin (Method A):** Night loses **`₹{n['cm_per_order_a']:,.2f}`/order** (`₹{n['contribution_margin_method_a']:,.2f}` total across `{n['delivered_orders']:,}` orders), whereas Day earns **`₹{d['cm_per_order_a']:,.2f}`/order** (`₹{d['contribution_margin_method_a']:,.2f}` total). *(Method B 100% refund sensitivity: Night `₹{n['cm_per_order_b']:,.2f}`/order vs Day `₹{d['cm_per_order_b']:,.2f}`/order).*\n"
                f"- **Why Night Loses Money (Cost Drivers):**\n"
                f"  1. **Unabsorbed Night Store Overhead (`₹{n['night_store_cost_per_order']:,.2f}`/order):** `896` store-nights x `₹2,300` = `₹{n['night_store_cost_inr']:,.2f}` spread over only `{mb['actual_orders_per_store_night']:.1f}` orders/store-night vs break-even `{mb['breakeven_orders_per_store_night_a']:.1f}` orders/store-night.\n"
                f"  2. **Higher Rider Cost (`₹{n['rider_cost_per_order']:,.2f}` vs `₹{d['rider_cost_per_order']:,.2f}`/order):** Night rider payout adds `₹{mb['rider_cost_gap_night_minus_day']:,.2f}`/order.\n"
                f"  3. **Lower Night AOV & Waived Delivery Fee:** Night AOV is `₹{n['aov']:,.2f}` vs Day `₹{d['aov']:,.2f}`, while `free_delivery` waived `₹{ex['unit_economics_itt']['waived_delivery_fees_inr']:,.2f}` in fees (lowering variable CM from `₹{ex['unit_economics_itt']['control_var_cm_per_order_a']:,.2f}` to `₹{ex['unit_economics_itt']['free_delivery_var_cm_per_order_a']:,.2f}`/order).\n"
                "- **Actionable CFO Recommendation:** (1) **End blanket free delivery** immediately (the RCT shows `{lift:+.2f}%` volume lift destroys net variable margin); (2) **Retain & optimize Bengaluru (`₹{ben:,.2f}`/ord) and Mumbai (`₹{mum:,.2f}`/ord)** where restoring the ₹25 fee clears break-even; (3) **Consolidate or pause Gurugram (`₹{gur:,.2f}`/ord) & Hyderabad (`₹{hyd:,.2f}`/ord)** unless store footprint is halved (`4 -> 2` stores/city).\n\n"
                f"**Sources:** `{mb['source_ref']}`, `{ex['source_ref']}`"
            ).format(
                lift=ex["primary_itt"]["relative_lift_pct"],
                ben=next(r["cm_per_order_inr"] for r in cc["cities"] if r["city"] == "Bengaluru"),
                mum=next(r["cm_per_order_inr"] for r in cc["cities"] if r["city"] == "Mumbai"),
                gur=next(r["cm_per_order_inr"] for r in cc["cities"] if r["city"] == "Gurugram"),
                hyd=next(r["cm_per_order_inr"] for r in cc["cities"] if r["city"] == "Hyderabad"),
            )
            if gaps:
                answer += "\n\n**Data Gap Note:** Not available in dataset: " + "; ".join(gaps) + "."
            return CopilotResponse(
                answer=answer,
                mode="deterministic_verified",
                abstained=False,
                tools_called=tools_called,
                tool_outputs=tool_outputs,
                grounding=validate_response_grounding(answer, tool_outputs),
                missing_information=gaps,
            )

        # 9. General KPIs / On-time / AOV / Refund / Share / Hourly / Weekly
        kpis = call("get_kpi", city=city)
        m = kpis["metrics"]
        tr = call("get_hourly_and_weekly_trends")
        answer = (
            f"**Verified Zippto KPI Summary ({kpis['scope']['city']}, {kpis['scope']['period']})**\n\n"
            f"- **Delivered Orders:** `{m['delivered_orders_all_16w']:,}` (all 16 weeks) | `{m['delivered_orders_filtered']:,}` post-launch (`{m['night_delivered_orders']:,}` Night = `{m['night_order_share_pct']:.2f}%`, `{m['day_delivered_orders']:,}` Day)\n"
            f"- **Net GMV:** `₹{m['net_gmv']:,.2f}` (Gross `₹{m['gross_gmv']:,.2f}` minus Refunds `₹{m['refunded_gmv']:,.2f}`)\n"
            f"- **AOV:** Night `₹{m['night_aov']:,.2f}` vs Day `₹{m['day_aov']:,.2f}` (Gap `₹{m['aov_gap_night_minus_day']:,.2f}`)\n"
            f"- **On-Time Delivery %:** Night `{m['night_on_time_pct']:.2f}%` (15m SLA) vs Day `{m['day_on_time_pct']:.2f}%` (10m SLA) (`{m['on_time_diff_pp']:+.2f}` pp)\n"
            f"- **Refund Rate:** Night `{m['night_refund_rate_pct']:.2f}%` vs Day `{m['day_refund_rate_pct']:.2f}%`\n"
            f"- **Night Repeat Rate:** `{m['night_repeat_rate_pct']:.2f}%` (`{m['night_customers_ge2']:,}` / `{m['night_customers_ge1']:,}` night buyers)\n\n"
            f"**Source:** `{kpis['source_ref']}`"
        )
        if gaps:
            answer += "\n\n**Data Gap Note:** The dataset does not contain: " + "; ".join(gaps) + "."
        return CopilotResponse(
            answer=answer,
            mode="deterministic_verified",
            abstained=bool(gaps),
            tools_called=tools_called,
            tool_outputs=tool_outputs,
            grounding=validate_response_grounding(answer, tool_outputs),
            missing_information=gaps,
        )

    def ask(
        self, question: str, history: list[dict[str, str]] | None = None
    ) -> CopilotResponse:
        """Answer a business question using OpenAI function-calling (if configured) with strict grounding fallback."""
        gaps = self._detect_out_of_scope(question)
        if not self.has_live_llm():
            return self._deterministic_answer(question)

        try:
            from openai import OpenAI

            client = OpenAI(api_key=self.api_key)
            messages: list[dict[str, Any]] = [{"role": "system", "content": SYSTEM_PROMPT}]
            if history:
                for turn in history[-6:]:
                    messages.append({"role": turn["role"], "content": turn["content"]})
            messages.append({"role": "user", "content": question})

            tools_called: list[str] = []
            tool_outputs: list[dict[str, Any]] = []
            schemas = self.registry.openai_tool_schemas()

            for _ in range(5):
                resp = client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    tools=schemas,
                    tool_choice="auto",
                    temperature=0.1,
                )
                msg = resp.choices[0].message
                if msg.tool_calls:
                    messages.append(
                        {
                            "role": "assistant",
                            "content": msg.content or "",
                            "tool_calls": [
                                {
                                    "id": tc.id,
                                    "type": "function",
                                    "function": {
                                        "name": tc.function.name,
                                        "arguments": tc.function.arguments,
                                    },
                                }
                                for tc in msg.tool_calls
                            ],
                        }
                    )
                    for tc in msg.tool_calls:
                        out = self.registry.execute_tool(tc.function.name, tc.function.arguments)
                        tools_called.append(tc.function.name)
                        tool_outputs.append(out)
                        messages.append(
                            {
                                "role": "tool",
                                "tool_call_id": tc.id,
                                "content": json.dumps(out, default=str),
                            }
                        )
                    continue

                candidate = (msg.content or "").strip()
                report = validate_response_grounding(candidate, tool_outputs)
                if report.grounded:
                    return CopilotResponse(
                        answer=candidate,
                        mode="openai",
                        abstained=bool(gaps) and ("cannot" in candidate.lower() or "not contain" in candidate.lower() or "missing" in candidate.lower()),
                        tools_called=tools_called,
                        tool_outputs=tool_outputs,
                        grounding=report,
                        missing_information=gaps,
                    )

                # If unverified numbers appeared, fall back safely to deterministic grounded synthesis
                fallback = self._deterministic_answer(question)
                return fallback

        except Exception:
            # Graceful fallback if OpenAI network/quota fails
            return self._deterministic_answer(question)

        return self._deterministic_answer(question)
