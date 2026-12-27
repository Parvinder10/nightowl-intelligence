"""Interactive What-If Financial Decision & Sensitivity Modeling Engine."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Literal

import pandas as pd

from analytics.config import CostParameters
from analytics.profitability import build_store_night_spine


@dataclass(frozen=True)
class ScenarioInputs:
    """Explicit hypothetical scenario inputs (never claimed as causal predictions)."""

    name: str = "Custom Scenario"
    cities: tuple[str, ...] = ("Bengaluru", "Mumbai", "Gurugram", "Hyderabad")
    volume_multiplier: float = 1.0  # 1.0 = observed post-launch 8w volume
    aov_multiplier: float = 1.0  # 1.0 = observed AOV
    delivery_fee_inr: float | None = None  # If None, use baseline effective fee
    free_delivery_share: float | None = None  # If None, keep observed waiver share (53.69%)
    rider_cost_multiplier: float = 1.0  # 1.0 = ₹58/order
    packaging_cost_inr: float | None = None  # If None, use cost_sheet.json value
    night_store_cost_multiplier: float = 1.0  # 1.0 = ₹2,300/store-night
    active_stores_per_city: int = 4  # 1..4 night stores per selected city
    discount_rate_override: float | None = None  # Optional override (e.g. 0.0228)
    refund_rate_override: float | None = None  # Optional override (e.g. 0.0272)
    margin_method: Literal["method_a", "method_b"] = "method_a"


def compute_night_baseline_for_cities(
    orders: pd.DataFrame,
    stores: pd.DataFrame,
    cost_params: CostParameters,
    cities: tuple[str, ...] = ("Bengaluru", "Mumbai", "Gurugram", "Hyderabad"),
) -> dict[str, Any]:
    """Compute observed 8-week night baseline inputs for selected cities."""
    post_night = orders.loc[
        orders["is_post_launch"] & orders["is_night"] & orders["city"].isin(cities)
    ]
    spine = build_store_night_spine(orders, stores, cost_params, cities=cities)

    n = int(len(post_night))
    gmv = float(post_night["gmv"].sum())
    refunded = float(post_night["refunded_gmv"].sum())
    discount = float(post_night["discount"].sum())
    fee = float(post_night["delivery_fee"].sum())
    rider = float(post_night["rider_cost_inr"].sum())
    pkg = float(post_night["packaging_cost_inr"].sum())
    store_fixed = float(spine["night_store_cost_inr"].sum())

    n_nights = int(spine["night_date"].nunique()) if not spine.empty else 56
    n_stores = int(spine["store_id"].nunique()) if not spine.empty else 4 * len(cities)

    free_share = float((post_night["delivery_fee"] == 0).mean()) if n > 0 else 0.0
    paid_fee_avg = (
        float(post_night.loc[post_night["delivery_fee"] > 0, "delivery_fee"].mean())
        if (post_night["delivery_fee"] > 0).any()
        else 25.0
    )

    return {
        "orders": n,
        "gmv": gmv,
        "aov": (gmv / n) if n > 0 else 0.0,
        "refund_rate": (refunded / gmv) if gmv > 0 else 0.0,
        "discount_rate": (discount / gmv) if gmv > 0 else 0.0,
        "free_delivery_share": free_share,
        "paid_delivery_fee": paid_fee_avg,
        "effective_delivery_fee": (fee / n) if n > 0 else 0.0,
        "rider_cost_per_order": (rider / n) if n > 0 else 58.0,
        "packaging_cost_per_order": (pkg / n) if n > 0 else cost_params.packaging_cost_per_order,
        "night_store_cost_per_store_night": cost_params.night_store_cost_per_store_per_night_inr,
        "gross_margin_rate": cost_params.gross_margin_on_goods,
        "n_nights": n_nights,
        "n_stores": n_stores,
        "store_nights": len(spine),
        "fixed_store_cost": store_fixed,
    }


def simulate_scenario(
    orders: pd.DataFrame,
    stores: pd.DataFrame,
    cost_params: CostParameters,
    inputs: ScenarioInputs,
) -> dict[str, Any]:
    """Simulate 8-week and annualized Night P&L under transparent scenario assumptions."""
    base = compute_night_baseline_for_cities(orders, stores, cost_params, inputs.cities)

    proj_orders = base["orders"] * inputs.volume_multiplier
    proj_aov = base["aov"] * inputs.aov_multiplier
    proj_gmv = proj_orders * proj_aov

    disc_rate = (
        inputs.discount_rate_override
        if inputs.discount_rate_override is not None
        else base["discount_rate"]
    )
    ref_rate = (
        inputs.refund_rate_override
        if inputs.refund_rate_override is not None
        else base["refund_rate"]
    )
    proj_discount = proj_gmv * disc_rate
    proj_refunds = proj_gmv * ref_rate
    proj_net_gmv = proj_gmv - proj_refunds

    base_fee = inputs.delivery_fee_inr if inputs.delivery_fee_inr is not None else base["paid_delivery_fee"]
    waiver_share = (
        inputs.free_delivery_share
        if inputs.free_delivery_share is not None
        else base["free_delivery_share"]
    )
    effective_fee_per_order = base_fee * (1.0 - waiver_share)
    proj_delivery_fee = proj_orders * effective_fee_per_order

    gm = base["gross_margin_rate"]
    if inputs.margin_method == "method_a":
        proj_net_rev = gm * (proj_net_gmv - proj_discount) + proj_delivery_fee
    else:
        proj_net_rev = gm * (proj_gmv - proj_discount) + proj_delivery_fee - proj_refunds

    rider_per_ord = base["rider_cost_per_order"] * inputs.rider_cost_multiplier
    pkg_per_ord = (
        inputs.packaging_cost_inr
        if inputs.packaging_cost_inr is not None
        else base["packaging_cost_per_order"]
    )
    proj_rider = proj_orders * rider_per_ord
    proj_pkg = proj_orders * pkg_per_ord

    proj_stores = len(inputs.cities) * inputs.active_stores_per_city
    proj_store_nights = proj_stores * base["n_nights"]
    store_cost_per_night = base["night_store_cost_per_store_night"] * inputs.night_store_cost_multiplier
    proj_fixed_store = proj_store_nights * store_cost_per_night

    proj_var_cm = proj_net_rev - proj_rider - proj_pkg
    proj_cm = proj_var_cm - proj_fixed_store
    proj_var_cm_per_ord = (proj_var_cm / proj_orders) if proj_orders > 0 else 0.0
    proj_cm_per_ord = (proj_cm / proj_orders) if proj_orders > 0 else 0.0

    # Baseline contribution margin for exact selected cities under chosen method
    if inputs.margin_method == "method_a":
        base_net_rev = (
            gm * (base["gmv"] * (1 - base["refund_rate"] - base["discount_rate"]))
            + base["orders"] * base["effective_delivery_fee"]
        )
    else:
        base_net_rev = (
            gm * (base["gmv"] * (1 - base["discount_rate"]))
            + base["orders"] * base["effective_delivery_fee"]
            - base["gmv"] * base["refund_rate"]
        )
    base_cm = (
        base_net_rev
        - base["orders"] * base["rider_cost_per_order"]
        - base["orders"] * base["packaging_cost_per_order"]
        - base["fixed_store_cost"]
    )
    base_cm_per_ord = (base_cm / base["orders"]) if base["orders"] > 0 else 0.0

    breakeven_orders_store_night = (
        store_cost_per_night / proj_var_cm_per_ord if proj_var_cm_per_ord > 0 else float("inf")
    )
    actual_orders_store_night = (proj_orders / proj_store_nights) if proj_store_nights > 0 else 0.0

    return {
        "scenario_name": inputs.name,
        "cities": list(inputs.cities),
        "margin_method": inputs.margin_method,
        "is_hypothetical": True,
        "inputs": asdict(inputs),
        "baseline_8w_cm": float(base_cm),
        "baseline_cm_per_order": float(base_cm_per_ord),
        "projected_orders_8w": float(proj_orders),
        "projected_gmv_8w": float(proj_gmv),
        "projected_net_revenue_8w": float(proj_net_rev),
        "projected_rider_cost_8w": float(proj_rider),
        "projected_packaging_cost_8w": float(proj_pkg),
        "projected_fixed_store_cost_8w": float(proj_fixed_store),
        "projected_variable_cm_8w": float(proj_var_cm),
        "projected_cm_8w": float(proj_cm),
        "projected_cm_annualized_run_rate": float(proj_cm * (52.0 / 8.0)),
        "cm_delta_vs_baseline_8w": float(proj_cm - base_cm),
        "projected_variable_cm_per_order": float(proj_var_cm_per_ord),
        "projected_cm_per_order": float(proj_cm_per_ord),
        "projected_store_nights": int(proj_store_nights),
        "orders_per_store_night": float(actual_orders_store_night),
        "breakeven_orders_per_store_night": float(breakeven_orders_store_night),
    }


def build_preset_scenarios(
    orders: pd.DataFrame,
    stores: pd.DataFrame,
    cost_params: CostParameters,
    margin_method: Literal["method_a", "method_b"] = "method_a",
) -> pd.DataFrame:
    """Compute standard CFO comparison presets (Baseline, Base, Optimistic, Downside, Selective)."""
    presets = [
        ScenarioInputs(
            name="Baseline (Observed 8 Weeks)",
            margin_method=margin_method,
        ),
        ScenarioInputs(
            name="Base Case: End Free-Delivery Subsidy (Keep ₹25 Fee)",
            delivery_fee_inr=25.0,
            free_delivery_share=0.0,
            volume_multiplier=0.93,  # Conservative -7% volume reflecting removing ~14.85% lift from 54% treated share
            margin_method=margin_method,
        ),
        ScenarioInputs(
            name="City-Selective: Keep BEN+MUM (No Subsidy, Consolidate 4->3 Stores)",
            cities=("Bengaluru", "Mumbai"),
            delivery_fee_inr=25.0,
            free_delivery_share=0.0,
            volume_multiplier=0.93,
            active_stores_per_city=3,
            margin_method=margin_method,
        ),
        ScenarioInputs(
            name="Optimistic: All Cities, ₹29 Fee + Consolidate 4->2 Stores + AOV +10%",
            delivery_fee_inr=29.0,
            free_delivery_share=0.0,
            volume_multiplier=0.95,
            aov_multiplier=1.10,
            active_stores_per_city=2,
            margin_method=margin_method,
        ),
        ScenarioInputs(
            name="Downside: Rider +15% & Volume -10% (Subsidy Kept)",
            volume_multiplier=0.90,
            rider_cost_multiplier=1.15,
            margin_method=margin_method,
        ),
    ]
    rows = [simulate_scenario(orders, stores, cost_params, p) for p in presets]
    return pd.DataFrame(rows)
