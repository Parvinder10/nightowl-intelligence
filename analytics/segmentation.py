"""Customer segmentation, night repeat dynamics, and short-window cohort retention."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


def analyze_customer_behavior(
    orders: pd.DataFrame,
    customers: pd.DataFrame,
    *,
    cities: list[str] | tuple[str, ...] | None = None,
) -> dict[str, Any]:
    """Analyze night buyer frequency, Pareto concentration, cohorts, and pre-vs-post patterns."""
    df = orders if not cities else orders.loc[orders["city"].isin(cities)]
    cust_base = customers if not cities else customers.loc[customers["city"].isin(cities)]

    post = df.loc[df["is_post_launch"]]
    post_night = post.loc[post["is_night"]]
    post_day = post.loc[~post["is_night"]]
    pre = df.loc[~df["is_post_launch"]]

    # Night frequency distribution
    night_by_cust = (
        post_night.groupby("customer_id", as_index=False)
        .agg(
            night_orders=("order_id", "count"),
            night_gmv=("gmv", "sum"),
            night_net_gmv=("net_gmv", "sum"),
            first_night_week=("week_number", "min"),
            last_night_week=("week_number", "max"),
            city=("city", "first"),
            experiment_group=("experiment_group", "first"),
        )
    )
    total_customers = int(len(cust_base))
    night_buyers = int(len(night_by_cust))
    repeat_buyers = int((night_by_cust["night_orders"] >= 2).sum())
    one_time_buyers = night_buyers - repeat_buyers

    freq_dist = (
        night_by_cust["night_orders"]
        .value_counts()
        .sort_index()
        .rename_axis("night_orders_placed")
        .reset_index(name="customer_count")
    )
    freq_dist["customer_share_pct"] = freq_dist["customer_count"] / night_buyers * 100.0 if night_buyers else 0.0
    freq_dist["order_volume"] = freq_dist["night_orders_placed"] * freq_dist["customer_count"]
    freq_dist["order_share_pct"] = (
        freq_dist["order_volume"] / freq_dist["order_volume"].sum() * 100.0
        if len(freq_dist)
        else 0.0
    )

    # Segments
    night_by_cust["segment"] = pd.cut(
        night_by_cust["night_orders"],
        bins=[0, 1, 3, 5, 1000],
        labels=["One-Time (1)", "Occasional (2-3)", "Regular (4-5)", "Power Owls (6+)"],
    )
    seg_summary = (
        night_by_cust.groupby("segment", observed=False, as_index=False)
        .agg(
            customers=("customer_id", "count"),
            night_orders=("night_orders", "sum"),
            night_gmv=("night_gmv", "sum"),
        )
    )
    seg_summary["customer_share_pct"] = seg_summary["customers"] / night_buyers * 100.0 if night_buyers else 0.0
    seg_summary["order_share_pct"] = seg_summary["night_orders"] / seg_summary["night_orders"].sum() * 100.0 if len(seg_summary) else 0.0
    seg_summary["avg_orders_per_customer"] = seg_summary["night_orders"] / seg_summary["customers"].replace(0, np.nan)
    seg_summary["avg_spend_per_customer"] = seg_summary["night_gmv"] / seg_summary["customers"].replace(0, np.nan)

    # Concentration (top 20% of night buyers)
    sorted_buyers = night_by_cust.sort_values("night_gmv", ascending=False)
    top_20_n = max(1, int(round(0.20 * len(sorted_buyers))))
    top_20_gmv_share = (
        float(sorted_buyers.head(top_20_n)["night_gmv"].sum())
        / float(sorted_buyers["night_gmv"].sum())
        * 100.0
        if len(sorted_buyers)
        else 0.0
    )
    top_20_order_share = (
        float(sorted_buyers.head(top_20_n)["night_orders"].sum())
        / float(sorted_buyers["night_orders"].sum())
        * 100.0
        if len(sorted_buyers)
        else 0.0
    )

    # Weekly cohort retention (Weeks 9-16)
    first_wk = post_night.groupby("customer_id")["week_number"].min().rename("cohort_week")
    pn_cohort = post_night.merge(first_wk, on="customer_id")
    pn_cohort["weeks_since_first"] = pn_cohort["week_number"] - pn_cohort["cohort_week"]
    cohort_counts = (
        pn_cohort.groupby(["cohort_week", "weeks_since_first"])["customer_id"]
        .nunique()
        .unstack(fill_value=0)
    )
    cohort_sizes = cohort_counts[0] if 0 in cohort_counts.columns else pd.Series(dtype=int)
    cohort_retention_pct = (cohort_counts.div(cohort_sizes, axis=0) * 100.0).round(2)

    # Observational comparison: Night buyers vs Non-night buyers on pre/post daytime activity
    night_buyer_ids = set(night_by_cust["customer_id"])
    pre_counts = pre.groupby("customer_id").size()
    post_day_counts = post_day.groupby("customer_id").size()

    all_cids = cust_base["customer_id"].tolist()
    obs_df = pd.DataFrame({"customer_id": all_cids})
    obs_df["is_night_buyer"] = obs_df["customer_id"].isin(night_buyer_ids)
    obs_df["pre_orders"] = obs_df["customer_id"].map(pre_counts).fillna(0).astype(int)
    obs_df["post_day_orders"] = obs_df["customer_id"].map(post_day_counts).fillna(0).astype(int)

    obs_summary = (
        obs_df.groupby("is_night_buyer", as_index=False)
        .agg(
            customers=("customer_id", "count"),
            avg_pre_orders=("pre_orders", "mean"),
            avg_post_day_orders=("post_day_orders", "mean"),
        )
    )
    obs_summary["cohort_label"] = np.where(
        obs_summary["is_night_buyer"], "Night Buyers (>=1 Night Order)", "Day-Only Customers"
    )

    return {
        "total_customers": total_customers,
        "night_buyers": night_buyers,
        "night_penetration_pct": (night_buyers / total_customers * 100.0) if total_customers else 0.0,
        "one_time_night_buyers": one_time_buyers,
        "repeat_night_buyers": repeat_buyers,
        "night_repeat_rate_pct": (repeat_buyers / night_buyers * 100.0) if night_buyers else 0.0,
        "top_20_pct_gmv_share": top_20_gmv_share,
        "top_20_pct_order_share": top_20_order_share,
        "frequency_distribution": freq_dist,
        "segment_summary": seg_summary,
        "cohort_counts": cohort_counts,
        "cohort_retention_pct": cohort_retention_pct,
        "observational_day_comparison": obs_summary,
    }
