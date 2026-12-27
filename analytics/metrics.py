"""Core KPI computation module (Q1-Q5, Q8-Q11) and temporal/operational analytics."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


def filter_orders(
    orders: pd.DataFrame,
    *,
    post_launch_only: bool = True,
    cities: list[str] | tuple[str, ...] | None = None,
    daypart: str | None = None,
    start_date: Any = None,
    end_date: Any = None,
) -> pd.DataFrame:
    """Apply consistent analytical filters across dashboard, AI tools, and reports."""
    df = orders
    mask = pd.Series(True, index=df.index)
    if post_launch_only:
        mask &= df["is_post_launch"]
    if cities:
        mask &= df["city"].isin(cities)
    if daypart in {"Night", "Day"}:
        if "daypart" in df.columns:
            mask &= df["daypart"] == daypart
        elif "is_night" in df.columns:
            mask &= df["is_night"] if daypart == "Night" else ~df["is_night"]
    if start_date is not None:
        mask &= pd.to_datetime(df["order_date_ist"]) >= pd.Timestamp(start_date)
    if end_date is not None:
        mask &= pd.to_datetime(df["order_date_ist"]) <= pd.Timestamp(end_date)
    return df.loc[mask]


def compute_core_kpis(
    orders: pd.DataFrame,
    cancelled: pd.DataFrame | None = None,
    *,
    post_launch_only: bool = True,
    cities: list[str] | tuple[str, ...] | None = None,
    start_date: Any = None,
    end_date: Any = None,
) -> dict[str, Any]:
    """Compute core business KPIs on cleaned delivered orders."""
    df = filter_orders(
        orders,
        post_launch_only=post_launch_only,
        cities=cities,
        start_date=start_date,
        end_date=end_date,
    )
    night = df.loc[df["is_night"]]
    day = df.loc[~df["is_night"]]

    total_orders = int(len(df))
    night_orders = int(len(night))
    day_orders = int(len(day))

    total_gmv = float(df["gmv"].sum())
    total_refund = float(df["refunded_gmv"].sum())
    total_net_gmv = float(df["net_gmv"].sum())

    night_gmv = float(night["gmv"].sum())
    night_refund = float(night["refunded_gmv"].sum())
    day_gmv = float(day["gmv"].sum())
    day_refund = float(day["refunded_gmv"].sum())

    night_ontime = float(night["is_on_time"].mean() * 100.0) if night_orders > 0 else 0.0
    day_ontime = float(day["is_on_time"].mean() * 100.0) if day_orders > 0 else 0.0

    night_cust_counts = night.groupby("customer_id").size()
    night_customers_ge1 = int(len(night_cust_counts))
    night_customers_ge2 = int((night_cust_counts >= 2).sum())
    night_repeat_rate = (
        (night_customers_ge2 / night_customers_ge1) * 100.0 if night_customers_ge1 > 0 else 0.0
    )

    canc_night = 0
    canc_day = 0
    if cancelled is not None and not cancelled.empty:
        cdf = cancelled
        cmask = pd.Series(True, index=cdf.index)
        if post_launch_only:
            cmask &= cdf["is_post_launch"]
        if cities:
            cmask &= cdf["city"].isin(cities)
        if start_date is not None:
            cmask &= pd.to_datetime(cdf["created_at_ist"]).dt.normalize() >= pd.Timestamp(
                start_date
            )
        if end_date is not None:
            cmask &= pd.to_datetime(cdf["created_at_ist"]).dt.normalize() <= pd.Timestamp(end_date)
        csub = cdf.loc[cmask]
        canc_night = int(csub["is_night"].sum())
        canc_day = int((~csub["is_night"]).sum())

    return {
        "delivered_orders_all_16w": int(len(orders)),
        "delivered_orders_filtered": total_orders,
        "night_delivered_orders": night_orders,
        "day_delivered_orders": day_orders,
        "night_order_share_pct": (night_orders / total_orders * 100.0) if total_orders > 0 else 0.0,
        "gross_gmv": total_gmv,
        "refunded_gmv": total_refund,
        "net_gmv": total_net_gmv,
        "night_gross_gmv": night_gmv,
        "day_gross_gmv": day_gmv,
        "night_refunded_gmv": night_refund,
        "day_refunded_gmv": day_refund,
        "overall_aov": (total_gmv / total_orders) if total_orders > 0 else 0.0,
        "night_aov": (night_gmv / night_orders) if night_orders > 0 else 0.0,
        "day_aov": (day_gmv / day_orders) if day_orders > 0 else 0.0,
        "aov_gap_night_minus_day": (
            (night_gmv / night_orders if night_orders > 0 else 0.0)
            - (day_gmv / day_orders if day_orders > 0 else 0.0)
        ),
        "night_on_time_pct": night_ontime,
        "day_on_time_pct": day_ontime,
        "on_time_diff_pp": night_ontime - day_ontime,
        "overall_on_time_pct": float(df["is_on_time"].mean() * 100.0) if total_orders > 0 else 0.0,
        "night_avg_delivery_min": float(night["delivered_minutes"].mean()) if night_orders > 0 else 0.0,
        "day_avg_delivery_min": float(day["delivered_minutes"].mean()) if day_orders > 0 else 0.0,
        "night_customers_ge1": night_customers_ge1,
        "night_customers_ge2": night_customers_ge2,
        "night_repeat_rate_pct": night_repeat_rate,
        "overall_refund_rate_pct": (total_refund / total_gmv * 100.0) if total_gmv > 0 else 0.0,
        "night_refund_rate_pct": (night_refund / night_gmv * 100.0) if night_gmv > 0 else 0.0,
        "day_refund_rate_pct": (day_refund / day_gmv * 100.0) if day_gmv > 0 else 0.0,
        "night_cancelled_orders": canc_night,
        "day_cancelled_orders": canc_day,
        "night_cancellation_rate_pct": (
            canc_night / (night_orders + canc_night) * 100.0
            if (night_orders + canc_night) > 0
            else 0.0
        ),
        "day_cancellation_rate_pct": (
            canc_day / (day_orders + canc_day) * 100.0 if (day_orders + canc_day) > 0 else 0.0
        ),
    }


def compute_city_net_gmv_ranking(
    orders: pd.DataFrame, *, post_launch_only: bool = True
) -> pd.DataFrame:
    """Q2: Rank cities by Net GMV = GMV - refunded GMV."""
    df = filter_orders(orders, post_launch_only=post_launch_only)
    grouped = (
        df.groupby("city", as_index=False)
        .agg(
            delivered_orders=("order_id", "count"),
            night_orders=("is_night", "sum"),
            day_orders=("is_night", lambda s: int((~s).sum())),
            gross_gmv=("gmv", "sum"),
            refunded_gmv=("refunded_gmv", "sum"),
            net_gmv=("net_gmv", "sum"),
            discounts=("discount", "sum"),
            delivery_fees=("delivery_fee", "sum"),
            on_time_pct=("is_on_time", lambda s: float(s.mean() * 100.0)),
        )
        .sort_values("net_gmv", ascending=False)
        .reset_index(drop=True)
    )
    grouped["city_rank_net_gmv"] = np.arange(1, len(grouped) + 1)
    grouped["night_share_pct"] = grouped["night_orders"] / grouped["delivered_orders"] * 100.0
    grouped["aov"] = grouped["gross_gmv"] / grouped["delivered_orders"]
    grouped["refund_rate_pct"] = grouped["refunded_gmv"] / grouped["gross_gmv"] * 100.0
    return grouped


def compute_weekly_trends(orders: pd.DataFrame) -> pd.DataFrame:
    """Weekly Day vs Night volume, GMV, AOV, On-time %, and Refund % across Weeks 1-16."""
    grouped = (
        orders.groupby(["week_number", "daypart"], as_index=False)
        .agg(
            week_start_date=("order_date_ist", "min"),
            delivered_orders=("order_id", "count"),
            gross_gmv=("gmv", "sum"),
            refunded_gmv=("refunded_gmv", "sum"),
            net_gmv=("net_gmv", "sum"),
            discount=("discount", "sum"),
            delivery_fee=("delivery_fee", "sum"),
            on_time_pct=("is_on_time", lambda s: float(s.mean() * 100.0)),
            variable_cm_a=("variable_cm_method_a", "sum"),
        )
        .sort_values(["week_number", "daypart"])
        .reset_index(drop=True)
    )
    grouped["aov"] = grouped["gross_gmv"] / grouped["delivered_orders"]
    grouped["refund_rate_pct"] = grouped["refunded_gmv"] / grouped["gross_gmv"] * 100.0
    grouped["period"] = np.where(grouped["week_number"] >= 9, "Post-Launch (W9-W16)", "Pre-Launch (W1-W8)")
    return grouped


def compute_hourly_profile(
    orders: pd.DataFrame, *, post_launch_only: bool = True, cities: list[str] | None = None
) -> pd.DataFrame:
    """Hourly order volume, AOV, rider cost, SLA, and variable margin across 24 IST hours."""
    df = filter_orders(orders, post_launch_only=post_launch_only, cities=cities)
    hourly = (
        df.groupby("order_hour_ist", as_index=False)
        .agg(
            delivered_orders=("order_id", "count"),
            gross_gmv=("gmv", "sum"),
            refunded_gmv=("refunded_gmv", "sum"),
            discount=("discount", "sum"),
            delivery_fee=("delivery_fee", "sum"),
            rider_cost_inr=("rider_cost_inr", "sum"),
            packaging_cost_inr=("packaging_cost_inr", "sum"),
            net_revenue_a=("net_revenue_method_a", "sum"),
            variable_cm_a=("variable_cm_method_a", "sum"),
            on_time_pct=("is_on_time", lambda s: float(s.mean() * 100.0)),
            avg_delivered_min=("delivered_minutes", "mean"),
        )
        .sort_values("order_hour_ist")
        .reset_index(drop=True)
    )
    hourly["daypart"] = np.where(hourly["order_hour_ist"] < 4, "Night", "Day")
    hourly["order_share_pct"] = hourly["delivered_orders"] / hourly["delivered_orders"].sum() * 100.0
    hourly["aov"] = hourly["gross_gmv"] / hourly["delivered_orders"]
    hourly["variable_cm_per_order_a"] = hourly["variable_cm_a"] / hourly["delivered_orders"]
    hourly["rider_cost_per_order"] = hourly["rider_cost_inr"] / hourly["delivered_orders"]
    return hourly


def compute_day_of_week_profile(
    orders: pd.DataFrame, *, post_launch_only: bool = True
) -> pd.DataFrame:
    """Weekday vs weekend operational comparison for Night and Day."""
    df = filter_orders(orders, post_launch_only=post_launch_only)
    dow = (
        df.groupby(["day_of_week_num", "day_of_week", "daypart"], as_index=False)
        .agg(
            delivered_orders=("order_id", "count"),
            gross_gmv=("gmv", "sum"),
            on_time_pct=("is_on_time", lambda s: float(s.mean() * 100.0)),
            variable_cm_a=("variable_cm_method_a", "sum"),
        )
        .sort_values(["day_of_week_num", "daypart"])
        .reset_index(drop=True)
    )
    dow["is_weekend"] = dow["day_of_week_num"].isin([4, 5, 6])  # Fri/Sat/Sun or Sat/Sun
    dow["aov"] = dow["gross_gmv"] / dow["delivered_orders"]
    dow["variable_cm_per_order_a"] = dow["variable_cm_a"] / dow["delivered_orders"]
    return dow
