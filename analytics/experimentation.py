"""Intention-to-Treat (ITT) analysis for the randomized night free-delivery experiment (Q12)."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats


def holm_bonferroni(p_values: list[float]) -> list[float]:
    """Adjust p-values for multiple comparisons using Holm-Bonferroni step-down."""
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate(p_values), key=lambda x: x[1])
    adjusted = [0.0] * m
    running_max = 0.0
    for rank, (orig_idx, p) in enumerate(indexed):
        adj = min(1.0, (m - rank) * p)
        running_max = max(running_max, adj)
        adjusted[orig_idx] = running_max
    return adjusted


def _build_user_experiment_frame(
    orders: pd.DataFrame,
    customers: pd.DataFrame,
    experiment: pd.DataFrame,
) -> pd.DataFrame:
    """Build user-level ITT matrix containing all assigned users (including zero-order users)."""
    post_night = orders.loc[orders["is_post_launch"] & orders["is_night"]]
    post_day = orders.loc[orders["is_post_launch"] & (~orders["is_night"])]
    pre_orders = orders.loc[~orders["is_post_launch"]]

    pn_agg = post_night.groupby("customer_id", as_index=False).agg(
        night_orders=("order_id", "count"),
        night_gmv=("gmv", "sum"),
        night_net_gmv=("net_gmv", "sum"),
        night_delivery_fee=("delivery_fee", "sum"),
        night_discount=("discount", "sum"),
        night_variable_cm_a=("variable_cm_method_a", "sum"),
        night_variable_cm_b=("variable_cm_method_b", "sum"),
    )
    pd_agg = post_day.groupby("customer_id", as_index=False).agg(
        post_day_orders=("order_id", "count"),
        post_day_gmv=("gmv", "sum"),
    )
    pre_agg = pre_orders.groupby("customer_id", as_index=False).agg(
        pre_launch_orders=("order_id", "count"),
        pre_launch_gmv=("gmv", "sum"),
    )

    users = (
        experiment.merge(customers, on="customer_id", how="left")
        .merge(pre_agg, on="customer_id", how="left")
        .merge(pn_agg, on="customer_id", how="left")
        .merge(pd_agg, on="customer_id", how="left")
    )

    fill_zero_cols = [
        "pre_launch_orders",
        "pre_launch_gmv",
        "night_orders",
        "night_gmv",
        "night_net_gmv",
        "night_delivery_fee",
        "night_discount",
        "night_variable_cm_a",
        "night_variable_cm_b",
        "post_day_orders",
        "post_day_gmv",
    ]
    for col in fill_zero_cols:
        users[col] = users[col].fillna(0.0)
    for col in ["pre_launch_orders", "night_orders", "post_day_orders"]:
        users[col] = users[col].astype(int)

    users["converted_night"] = (users["night_orders"] > 0).astype(int)
    users["pre_activity_tier"] = pd.cut(
        users["pre_launch_orders"],
        bins=[-1, 0, 2, 5, 1000],
        labels=["0 Pre-Orders", "1-2 Pre-Orders", "3-5 Pre-Orders", "6+ Pre-Orders"],
    )
    return users


def _two_group_inference(
    treat_vals: np.ndarray, ctrl_vals: np.ndarray, seed: int = 42, n_boot: int = 2000
) -> dict[str, float]:
    """Welch t-test, bootstrap percentile CI, Mann-Whitney U, and Cohen's d."""
    n_t, n_c = len(treat_vals), len(ctrl_vals)
    mean_t = float(treat_vals.mean())
    mean_c = float(ctrl_vals.mean())
    abs_lift = mean_t - mean_c
    rel_lift_pct = ((mean_t / mean_c) - 1.0) * 100.0 if mean_c > 0 else 0.0

    se = math.sqrt(
        float(treat_vals.var(ddof=1)) / n_t + float(ctrl_vals.var(ddof=1)) / n_c
    )
    ci_low_norm = abs_lift - 1.96 * se
    ci_high_norm = abs_lift + 1.96 * se

    t_stat, p_welch = stats.ttest_ind(treat_vals, ctrl_vals, equal_var=False)
    u_stat, p_mwu = stats.mannwhitneyu(treat_vals, ctrl_vals, alternative="two-sided")

    pooled_sd = math.sqrt(
        ((n_t - 1) * float(treat_vals.var(ddof=1)) + (n_c - 1) * float(ctrl_vals.var(ddof=1)))
        / (n_t + n_c - 2)
    )
    cohens_d = abs_lift / pooled_sd if pooled_sd > 0 else 0.0

    rng = np.random.default_rng(seed)
    boot_diffs = np.empty(n_boot, dtype=float)
    for i in range(n_boot):
        bt = rng.choice(treat_vals, size=n_t, replace=True).mean()
        bc = rng.choice(ctrl_vals, size=n_c, replace=True).mean()
        boot_diffs[i] = bt - bc
    ci_low_boot, ci_high_boot = np.percentile(boot_diffs, [2.5, 97.5])

    return {
        "treatment_mean": mean_t,
        "control_mean": mean_c,
        "absolute_lift": abs_lift,
        "relative_lift_pct": rel_lift_pct,
        "se_diff": se,
        "ci_95_low": ci_low_norm,
        "ci_95_high": ci_high_norm,
        "boot_ci_95_low": float(ci_low_boot),
        "boot_ci_95_high": float(ci_high_boot),
        "welch_t": float(t_stat),
        "p_value_welch": float(p_welch),
        "mann_whitney_u": float(u_stat),
        "p_value_mwu": float(p_mwu),
        "cohens_d": float(cohens_d),
    }


def analyze_experiment(
    orders: pd.DataFrame,
    customers: pd.DataFrame,
    experiment: pd.DataFrame,
    *,
    cities: list[str] | tuple[str, ...] | None = None,
) -> dict[str, Any]:
    """Run complete ITT experiment analysis, balance checks, spillover, and segment heterogeneity."""
    users = _build_user_experiment_frame(orders, customers, experiment)
    if cities:
        users = users.loc[users["city"].isin(cities)].copy()

    treat = users.loc[users["experiment_group"] == "free_delivery"]
    ctrl = users.loc[users["experiment_group"] == "control"]

    # Primary ITT outcome: Night orders per assigned user
    primary = _two_group_inference(
        treat["night_orders"].to_numpy(dtype=float),
        ctrl["night_orders"].to_numpy(dtype=float),
    )

    # Secondary ITT outcomes: conversion rate, variable CM/user, day order spillover
    conv_res = _two_group_inference(
        treat["converted_night"].to_numpy(dtype=float),
        ctrl["converted_night"].to_numpy(dtype=float),
        n_boot=1000,
    )
    var_cm_a_res = _two_group_inference(
        treat["night_variable_cm_a"].to_numpy(dtype=float),
        ctrl["night_variable_cm_a"].to_numpy(dtype=float),
        n_boot=1000,
    )
    day_spillover = _two_group_inference(
        treat["post_day_orders"].to_numpy(dtype=float),
        ctrl["post_day_orders"].to_numpy(dtype=float),
        n_boot=1000,
    )

    # Conditional on night buyers (descriptive decomposition, NOT primary causal denominator!)
    treat_buyers = treat.loc[treat["night_orders"] > 0]
    ctrl_buyers = ctrl.loc[ctrl["night_orders"] > 0]

    # Balance checks: split ratio, city distribution chi-square, pre-launch order balance
    total_assigned = len(users)
    split_chi2, split_p = stats.chisquare([len(treat), len(ctrl)])
    city_ct = pd.crosstab(users["city"], users["experiment_group"])
    city_chi2, city_p, _, _ = stats.chi2_contingency(city_ct)
    pre_balance = _two_group_inference(
        treat["pre_launch_orders"].to_numpy(dtype=float),
        ctrl["pre_launch_orders"].to_numpy(dtype=float),
        n_boot=500,
    )

    # City-level heterogeneity with Holm-Bonferroni correction
    city_rows: list[dict[str, Any]] = []
    for city in sorted(users["city"].unique()):
        ct = treat.loc[treat["city"] == city]
        cc = ctrl.loc[ctrl["city"] == city]
        inf = _two_group_inference(
            ct["night_orders"].to_numpy(dtype=float),
            cc["night_orders"].to_numpy(dtype=float),
            n_boot=800,
        )
        city_rows.append(
            {
                "segment_type": "City",
                "segment": city,
                "control_users": int(len(cc)),
                "free_delivery_users": int(len(ct)),
                "control_night_orders": int(cc["night_orders"].sum()),
                "free_delivery_night_orders": int(ct["night_orders"].sum()),
                "control_orders_per_user": inf["control_mean"],
                "free_delivery_orders_per_user": inf["treatment_mean"],
                "absolute_lift": inf["absolute_lift"],
                "relative_lift_pct": inf["relative_lift_pct"],
                "ci_95_low": inf["ci_95_low"],
                "ci_95_high": inf["ci_95_high"],
                "p_value": inf["p_value_welch"],
                "var_cm_a_per_user_ctrl": float(cc["night_variable_cm_a"].mean()),
                "var_cm_a_per_user_free": float(ct["night_variable_cm_a"].mean()),
            }
        )
    city_df = pd.DataFrame(city_rows)
    if not city_df.empty:
        city_df["p_value_holm"] = holm_bonferroni(city_df["p_value"].tolist())

    # Pre-activity tier heterogeneity
    tier_rows: list[dict[str, Any]] = []
    for tier in ["0 Pre-Orders", "1-2 Pre-Orders", "3-5 Pre-Orders", "6+ Pre-Orders"]:
        tt = treat.loc[treat["pre_activity_tier"] == tier]
        tc = ctrl.loc[ctrl["pre_activity_tier"] == tier]
        if len(tt) < 10 or len(tc) < 10:
            continue
        inf = _two_group_inference(
            tt["night_orders"].to_numpy(dtype=float),
            tc["night_orders"].to_numpy(dtype=float),
            n_boot=600,
        )
        tier_rows.append(
            {
                "segment_type": "Pre-Launch Activity",
                "segment": tier,
                "control_users": int(len(tc)),
                "free_delivery_users": int(len(tt)),
                "control_orders_per_user": inf["control_mean"],
                "free_delivery_orders_per_user": inf["treatment_mean"],
                "absolute_lift": inf["absolute_lift"],
                "relative_lift_pct": inf["relative_lift_pct"],
                "ci_95_low": inf["ci_95_low"],
                "ci_95_high": inf["ci_95_high"],
                "p_value": inf["p_value_welch"],
            }
        )
    tier_df = pd.DataFrame(tier_rows)
    if not tier_df.empty:
        tier_df["p_value_holm"] = holm_bonferroni(tier_df["p_value"].tolist())

    # Financial impact of free-delivery subsidy
    treat_orders = int(treat["night_orders"].sum())
    ctrl_orders = int(ctrl["night_orders"].sum())
    treat_var_cm_a = float(treat["night_variable_cm_a"].sum())
    ctrl_var_cm_a = float(ctrl["night_variable_cm_a"].sum())
    waived_fee_value = treat_orders * 25.0  # control fee = 25 INR/order

    return {
        "assigned_users_total": total_assigned,
        "unique_assigned_users": int(users["customer_id"].nunique()),
        "control_users": int(len(ctrl)),
        "free_delivery_users": int(len(treat)),
        "control_night_orders": ctrl_orders,
        "free_delivery_night_orders": treat_orders,
        "primary_itt": primary,
        "conversion_itt": {
            "control_conversion_pct": conv_res["control_mean"] * 100.0,
            "free_delivery_conversion_pct": conv_res["treatment_mean"] * 100.0,
            "lift_pp": conv_res["absolute_lift"] * 100.0,
            "p_value": conv_res["p_value_welch"],
        },
        "intensity_among_buyers": {
            "control_orders_per_buyer": float(ctrl_buyers["night_orders"].mean()) if len(ctrl_buyers) else 0.0,
            "free_delivery_orders_per_buyer": float(treat_buyers["night_orders"].mean()) if len(treat_buyers) else 0.0,
            "control_buyers": int(len(ctrl_buyers)),
            "free_delivery_buyers": int(len(treat_buyers)),
        },
        "day_spillover_itt": day_spillover,
        "unit_economics_itt": {
            "control_total_var_cm_a": ctrl_var_cm_a,
            "free_delivery_total_var_cm_a": treat_var_cm_a,
            "control_var_cm_per_order_a": ctrl_var_cm_a / ctrl_orders if ctrl_orders else 0.0,
            "free_delivery_var_cm_per_order_a": treat_var_cm_a / treat_orders if treat_orders else 0.0,
            "control_var_cm_per_user_a": var_cm_a_res["control_mean"],
            "free_delivery_var_cm_per_user_a": var_cm_a_res["treatment_mean"],
            "var_cm_per_user_diff_a": var_cm_a_res["absolute_lift"],
            "var_cm_per_user_p_value": var_cm_a_res["p_value_welch"],
            "waived_delivery_fees_inr": waived_fee_value,
        },
        "balance_checks": {
            "split_ratio_free_pct": len(treat) / total_assigned * 100.0 if total_assigned else 0.0,
            "split_chi2": float(split_chi2),
            "split_p_value": float(split_p),
            "city_chi2": float(city_chi2),
            "city_p_value": float(city_p),
            "pre_launch_orders_ctrl": pre_balance["control_mean"],
            "pre_launch_orders_free": pre_balance["treatment_mean"],
            "pre_launch_orders_p_value": pre_balance["p_value_welch"],
        },
        "city_segments": city_df,
        "activity_tier_segments": tier_df,
    }
