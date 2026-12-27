"""Contribution margin, store-night spine allocation, and profitability driver decomposition."""

from __future__ import annotations

from typing import Any, Literal

import numpy as np
import pandas as pd

from analytics.config import CostParameters, LAUNCH_TIMESTAMP_IST
from analytics.metrics import filter_orders

MarginMethod = Literal["method_a", "method_b"]


def build_store_night_spine(
    orders: pd.DataFrame,
    stores: pd.DataFrame,
    cost_params: CostParameters,
    *,
    cities: list[str] | tuple[str, ...] | None = None,
    start_date: Any = None,
    end_date: Any = None,
) -> pd.DataFrame:
    """Build complete night-enabled store x calendar night spine, preserving zero-order store-nights."""
    post_orders = orders.loc[orders["is_post_launch"]]
    if post_orders.empty:
        return pd.DataFrame(
            columns=[
                "store_id",
                "city",
                "night_date",
                "order_count",
                "gmv",
                "refunded_gmv",
                "net_gmv",
                "discount",
                "delivery_fee",
                "net_revenue_a",
                "net_revenue_b",
                "rider_cost_inr",
                "packaging_cost_inr",
                "night_store_cost_inr",
                "cm_a",
                "cm_b",
            ]
        )

    min_dt = pd.Timestamp(start_date) if start_date is not None else pd.Timestamp(LAUNCH_TIMESTAMP_IST).normalize()
    max_dt = (
        pd.Timestamp(end_date)
        if end_date is not None
        else pd.Timestamp(post_orders["order_date_ist"].max()).normalize()
    )
    if min_dt < pd.Timestamp(LAUNCH_TIMESTAMP_IST).normalize():
        min_dt = pd.Timestamp(LAUNCH_TIMESTAMP_IST).normalize()

    dates = pd.date_range(min_dt, max_dt, freq="D").date
    night_stores = stores.loc[stores["night_enabled"]].copy()
    if cities:
        night_stores = night_stores.loc[night_stores["city"].isin(cities)]

    spine = (
        night_stores[["store_id", "city"]]
        .assign(_key=1)
        .merge(pd.DataFrame({"night_date": dates, "_key": 1}), on="_key")
        .drop(columns=["_key"])
    )

    night_df = filter_orders(
        orders,
        post_launch_only=True,
        cities=cities,
        daypart="Night",
        start_date=min_dt,
        end_date=max_dt,
    ).copy()
    if "net_gmv" not in night_df.columns:
        night_df["net_gmv"] = night_df["gmv"] - night_df["refunded_gmv"]
    if "net_revenue_method_a" not in night_df.columns:
        gm = cost_params.gross_margin_on_goods
        night_df["net_revenue_method_a"] = (
            gm * (night_df["net_gmv"] - night_df["discount"]) + night_df["delivery_fee"]
        )
    if "net_revenue_method_b" not in night_df.columns:
        gm = cost_params.gross_margin_on_goods
        night_df["net_revenue_method_b"] = (
            gm * (night_df["gmv"] - night_df["discount"])
            + night_df["delivery_fee"]
            - night_df["refunded_gmv"]
        )
    agg = night_df.groupby(["store_id", "order_date_ist"], as_index=False).agg(
        order_count=("order_id", "count"),
        gmv=("gmv", "sum"),
        refunded_gmv=("refunded_gmv", "sum"),
        net_gmv=("net_gmv", "sum"),
        discount=("discount", "sum"),
        delivery_fee=("delivery_fee", "sum"),
        net_revenue_a=("net_revenue_method_a", "sum"),
        net_revenue_b=("net_revenue_method_b", "sum"),
        rider_cost_inr=("rider_cost_inr", "sum"),
        packaging_cost_inr=("packaging_cost_inr", "sum"),
    )

    merged = spine.merge(
        agg, how="left", left_on=["store_id", "night_date"], right_on=["store_id", "order_date_ist"]
    ).drop(columns=["order_date_ist"])

    num_cols = [
        "order_count",
        "gmv",
        "refunded_gmv",
        "net_gmv",
        "discount",
        "delivery_fee",
        "net_revenue_a",
        "net_revenue_b",
        "rider_cost_inr",
        "packaging_cost_inr",
    ]
    for col in num_cols:
        merged[col] = merged[col].fillna(0.0)
    merged["order_count"] = merged["order_count"].astype(int)
    merged["night_store_cost_inr"] = cost_params.night_store_cost_per_store_per_night_inr
    merged["cm_a"] = (
        merged["net_revenue_a"]
        - merged["rider_cost_inr"]
        - merged["packaging_cost_inr"]
        - merged["night_store_cost_inr"]
    )
    merged["cm_b"] = (
        merged["net_revenue_b"]
        - merged["rider_cost_inr"]
        - merged["packaging_cost_inr"]
        - merged["night_store_cost_inr"]
    )
    return merged


def _summarize_segment(
    name: str,
    df: pd.DataFrame,
    fixed_store_cost: float,
    gross_margin_rate: float,
    store_nights: int = 0,
    zero_order_store_nights: int = 0,
) -> dict[str, Any]:
    n = int(len(df))
    gmv = float(df["gmv"].sum())
    refunded_gmv = float(df["refunded_gmv"].sum())
    net_gmv = float(df["net_gmv"].sum())
    discount = float(df["discount"].sum())
    delivery_fee = float(df["delivery_fee"].sum())
    net_rev_a = float(df["net_revenue_method_a"].sum())
    net_rev_b = float(df["net_revenue_method_b"].sum())
    rider = float(df["rider_cost_inr"].sum())
    pkg = float(df["packaging_cost_inr"].sum())

    var_cm_a = net_rev_a - rider - pkg
    var_cm_b = net_rev_b - rider - pkg
    cm_a = var_cm_a - fixed_store_cost
    cm_b = var_cm_b - fixed_store_cost

    # Additive waterfall decomposition (Method A)
    gross_margin_before_drag = gross_margin_rate * gmv
    refund_margin_drag = -gross_margin_rate * refunded_gmv
    discount_margin_drag = -gross_margin_rate * discount

    return {
        "daypart": name,
        "delivered_orders": n,
        "gmv": gmv,
        "aov": (gmv / n) if n > 0 else 0.0,
        "refunded_gmv": refunded_gmv,
        "refund_rate_pct": (refunded_gmv / gmv * 100.0) if gmv > 0 else 0.0,
        "net_gmv": net_gmv,
        "discount": discount,
        "delivery_fee": delivery_fee,
        "gross_margin_on_gmv": gross_margin_before_drag,
        "refund_margin_drag_method_a": refund_margin_drag,
        "refund_full_drag_method_b": -refunded_gmv,
        "discount_margin_drag": discount_margin_drag,
        "net_revenue_method_a": net_rev_a,
        "net_revenue_method_b": net_rev_b,
        "rider_cost_inr": rider,
        "packaging_cost_inr": pkg,
        "night_store_cost_inr": fixed_store_cost,
        "variable_cm_method_a": var_cm_a,
        "variable_cm_method_b": var_cm_b,
        "contribution_margin_method_a": cm_a,
        "contribution_margin_method_b": cm_b,
        "variable_cm_per_order_a": (var_cm_a / n) if n > 0 else 0.0,
        "variable_cm_per_order_b": (var_cm_b / n) if n > 0 else 0.0,
        "cm_per_order_a": (cm_a / n) if n > 0 else 0.0,
        "cm_per_order_b": (cm_b / n) if n > 0 else 0.0,
        "rider_cost_per_order": (rider / n) if n > 0 else 0.0,
        "packaging_cost_per_order": (pkg / n) if n > 0 else 0.0,
        "night_store_cost_per_order": (fixed_store_cost / n) if n > 0 else 0.0,
        "delivery_fee_per_order": (delivery_fee / n) if n > 0 else 0.0,
        "net_revenue_per_order_a": (net_rev_a / n) if n > 0 else 0.0,
        "net_revenue_per_order_b": (net_rev_b / n) if n > 0 else 0.0,
        "store_nights": store_nights,
        "zero_order_store_nights": zero_order_store_nights,
    }


def compute_night_vs_day_profitability(
    orders: pd.DataFrame,
    stores: pd.DataFrame,
    cost_params: CostParameters,
    *,
    cities: list[str] | tuple[str, ...] | None = None,
    start_date: Any = None,
    end_date: Any = None,
) -> dict[str, Any]:
    """Q6: Full Night vs Day contribution margin & cost component decomposition."""
    spine = build_store_night_spine(
        orders, stores, cost_params, cities=cities, start_date=start_date, end_date=end_date
    )
    post = filter_orders(
        orders, post_launch_only=True, cities=cities, start_date=start_date, end_date=end_date
    )
    night_df = post.loc[post["is_night"]]
    day_df = post.loc[~post["is_night"]]

    night_fixed = float(spine["night_store_cost_inr"].sum())
    zero_sn = int((spine["order_count"] == 0).sum()) if not spine.empty else 0

    night_summary = _summarize_segment(
        "Night",
        night_df,
        night_fixed,
        cost_params.gross_margin_on_goods,
        store_nights=int(len(spine)),
        zero_order_store_nights=zero_sn,
    )
    day_summary = _summarize_segment(
        "Day",
        day_df,
        0.0,
        cost_params.gross_margin_on_goods,
    )

    breakeven_orders_per_store_night_a = (
        cost_params.night_store_cost_per_store_per_night_inr
        / night_summary["variable_cm_per_order_a"]
        if night_summary["variable_cm_per_order_a"] > 0
        else float("inf")
    )
    breakeven_orders_per_store_night_b = (
        cost_params.night_store_cost_per_store_per_night_inr
        / night_summary["variable_cm_per_order_b"]
        if night_summary["variable_cm_per_order_b"] > 0
        else float("inf")
    )
    actual_orders_per_store_night = (
        night_summary["delivered_orders"] / len(spine) if len(spine) > 0 else 0.0
    )

    return {
        "night": night_summary,
        "day": day_summary,
        "combined_contribution_margin_a": (
            night_summary["contribution_margin_method_a"]
            + day_summary["contribution_margin_method_a"]
        ),
        "combined_contribution_margin_b": (
            night_summary["contribution_margin_method_b"]
            + day_summary["contribution_margin_method_b"]
        ),
        "cm_per_order_gap_a": night_summary["cm_per_order_a"] - day_summary["cm_per_order_a"],
        "cm_per_order_gap_b": night_summary["cm_per_order_b"] - day_summary["cm_per_order_b"],
        "breakeven_orders_per_store_night_a": breakeven_orders_per_store_night_a,
        "breakeven_orders_per_store_night_b": breakeven_orders_per_store_night_b,
        "actual_orders_per_store_night": actual_orders_per_store_night,
    }


def compute_city_profitability(
    orders: pd.DataFrame,
    stores: pd.DataFrame,
    cost_params: CostParameters,
    *,
    daypart: str = "Night",
    start_date: Any = None,
    end_date: Any = None,
) -> pd.DataFrame:
    """Q7 & City Intelligence: City profitability ranking including zero-order store-nights."""
    df = filter_orders(
        orders, post_launch_only=True, daypart=daypart, start_date=start_date, end_date=end_date
    )
    cities = sorted(stores["city"].unique())
    rows: list[dict[str, Any]] = []

    if daypart == "Night":
        spine = build_store_night_spine(
            orders, stores, cost_params, start_date=start_date, end_date=end_date
        )
    else:
        spine = pd.DataFrame()

    for city in cities:
        cdf = df.loc[df["city"] == city]
        if daypart == "Night":
            cspine = spine.loc[spine["city"] == city]
            fixed = float(cspine["night_store_cost_inr"].sum())
            sn_count = int(len(cspine))
            zero_sn = int((cspine["order_count"] == 0).sum())
        else:
            fixed = 0.0
            sn_count = 0
            zero_sn = 0

        summary = _summarize_segment(
            city,
            cdf,
            fixed,
            cost_params.gross_margin_on_goods,
            store_nights=sn_count,
            zero_order_store_nights=zero_sn,
        )
        n = summary["delivered_orders"]
        summary["city"] = city
        summary["aov"] = (summary["gmv"] / n) if n > 0 else 0.0
        summary["on_time_pct"] = float(cdf["is_on_time"].mean() * 100.0) if n > 0 else 0.0
        summary["refund_rate_pct"] = (
            summary["refunded_gmv"] / summary["gmv"] * 100.0 if summary["gmv"] > 0 else 0.0
        )
        summary["orders_per_store_night"] = (n / sn_count) if sn_count > 0 else 0.0
        summary["breakeven_orders_per_store_night_a"] = (
            cost_params.night_store_cost_per_store_per_night_inr
            / summary["variable_cm_per_order_a"]
            if summary["variable_cm_per_order_a"] > 0
            else float("inf")
        )
        rows.append(summary)

    out = pd.DataFrame(rows).sort_values("cm_per_order_a", ascending=True).reset_index(drop=True)
    out["profitability_rank_worst_first"] = np.arange(1, len(out) + 1)
    return out


def compute_store_night_profitability(
    orders: pd.DataFrame,
    stores: pd.DataFrame,
    cost_params: CostParameters,
    *,
    cities: list[str] | tuple[str, ...] | None = None,
) -> pd.DataFrame:
    """Store-level night profitability across all 16 night-enabled stores."""
    spine = build_store_night_spine(orders, stores, cost_params, cities=cities)
    grouped = (
        spine.groupby(["store_id", "city"], as_index=False)
        .agg(
            store_nights=("night_date", "count"),
            zero_order_store_nights=("order_count", lambda s: int((s == 0).sum())),
            night_orders=("order_count", "sum"),
            gmv=("gmv", "sum"),
            refunded_gmv=("refunded_gmv", "sum"),
            net_gmv=("net_gmv", "sum"),
            discount=("discount", "sum"),
            delivery_fee=("delivery_fee", "sum"),
            net_revenue_a=("net_revenue_a", "sum"),
            net_revenue_b=("net_revenue_b", "sum"),
            rider_cost_inr=("rider_cost_inr", "sum"),
            packaging_cost_inr=("packaging_cost_inr", "sum"),
            night_store_cost_inr=("night_store_cost_inr", "sum"),
            cm_a=("cm_a", "sum"),
            cm_b=("cm_b", "sum"),
        )
        .sort_values("cm_a", ascending=True)
        .reset_index(drop=True)
    )
    grouped["orders_per_night"] = grouped["night_orders"] / grouped["store_nights"]
    grouped["aov"] = grouped["gmv"] / grouped["night_orders"].replace(0, np.nan)
    grouped["variable_cm_per_order_a"] = (
        grouped["net_revenue_a"] - grouped["rider_cost_inr"] - grouped["packaging_cost_inr"]
    ) / grouped["night_orders"].replace(0, np.nan)
    grouped["cm_per_order_a"] = grouped["cm_a"] / grouped["night_orders"].replace(0, np.nan)
    grouped["cm_per_order_b"] = grouped["cm_b"] / grouped["night_orders"].replace(0, np.nan)
    return grouped.sort_values("cm_per_order_a", ascending=True).reset_index(drop=True)


def compute_profitability_driver_bridge(
    profitability: dict[str, Any], cost_params: CostParameters
) -> pd.DataFrame:
    """Decompose the Night vs Day CM/order gap into exact additive ₹/order drivers."""
    night = profitability["night"]
    day = profitability["day"]
    gm = cost_params.gross_margin_on_goods

    n_aov = night["gmv"] / night["delivered_orders"]
    d_aov = day["gmv"] / day["delivered_orders"]
    n_disc_ord = night["discount"] / night["delivered_orders"]
    d_disc_ord = day["discount"] / day["delivered_orders"]
    n_ref_ord = night["refunded_gmv"] / night["delivered_orders"]
    d_ref_ord = day["refunded_gmv"] / day["delivered_orders"]

    drivers = [
        ("Day Baseline CM / Order", day["cm_per_order_a"], "Baseline"),
        (
            "Lower Night AOV (22% GM impact)",
            gm * (n_aov - d_aov),
            "Revenue Driver",
        ),
        (
            "Discount Difference (22% GM impact)",
            -gm * (n_disc_ord - d_disc_ord),
            "Pricing / Promo Driver",
        ),
        (
            "Higher Night Refunds (22% GM impact)",
            -gm * (n_ref_ord - d_ref_ord),
            "Quality / Refund Driver",
        ),
        (
            "Delivery Fee Difference (incl. ₹25 waiver drag)",
            night["delivery_fee_per_order"] - day["delivery_fee_per_order"],
            "Subsidy / Fee Driver",
        ),
        (
            "Higher Night Rider Cost (₹58 vs ₹34.81)",
            -(night["rider_cost_per_order"] - day["rider_cost_per_order"]),
            "Fulfillment Cost Driver",
        ),
        (
            "Packaging Cost Difference",
            -(night["packaging_cost_per_order"] - day["packaging_cost_per_order"]),
            "Fulfillment Cost Driver",
        ),
        (
            "Night Fixed Store Overhead (₹2,300/store-night)",
            -(night["night_store_cost_per_order"] - day["night_store_cost_per_order"]),
            "Fixed Cost Dilution Driver",
        ),
        ("Night Actual CM / Order", night["cm_per_order_a"], "Total"),
    ]
    return pd.DataFrame(drivers, columns=["driver", "impact_inr_per_order", "category"])
