"""Unit tests for Intention-to-Treat experiment denominators, lift math, and scenario engine."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from analytics.config import CostParameters
from analytics.experimentation import analyze_experiment
from analytics.scenarios import ScenarioInputs, simulate_scenario


def test_experiment_itt_uses_all_assigned_users_including_zero_order_users():
    # 4 control users (only 1 ordered, placed 2 night orders -> ctrl mean = 2/4 = 0.50)
    # 4 free_delivery users (2 ordered, 1 order each + 2 orders -> 3/4 = 0.75)
    # Naive buyer-only average would falsely give 2.0 vs 1.5 (-25% lift!), whereas ITT gives +50% lift!
    customers = pd.DataFrame(
        [
            {"customer_id": f"C{i}", "city": "Bengaluru", "signup_date": "2026-07-01"}
            for i in range(1, 9)
        ]
    )
    experiment = pd.DataFrame(
        [
            {"customer_id": f"C{i}", "experiment_group": "control" if i <= 4 else "free_delivery", "assigned_at": "2026-09-28"}
            for i in range(1, 9)
        ]
    )
    orders = pd.DataFrame(
        [
            # Control user C1 places 2 night orders
            {"order_id": "O1", "customer_id": "C1", "city": "Bengaluru", "is_post_launch": True, "is_night": True, "gmv": 500.0, "net_gmv": 500.0, "delivery_fee": 25.0, "discount": 0.0, "variable_cm_method_a": 70.0, "variable_cm_method_b": 70.0},
            {"order_id": "O2", "customer_id": "C1", "city": "Bengaluru", "is_post_launch": True, "is_night": True, "gmv": 500.0, "net_gmv": 500.0, "delivery_fee": 25.0, "discount": 0.0, "variable_cm_method_a": 70.0, "variable_cm_method_b": 70.0},
            # Treatment user C5 places 1 night order, C6 places 2 night orders
            {"order_id": "O3", "customer_id": "C5", "city": "Bengaluru", "is_post_launch": True, "is_night": True, "gmv": 500.0, "net_gmv": 500.0, "delivery_fee": 0.0, "discount": 0.0, "variable_cm_method_a": 45.0, "variable_cm_method_b": 45.0},
            {"order_id": "O4", "customer_id": "C6", "city": "Bengaluru", "is_post_launch": True, "is_night": True, "gmv": 500.0, "net_gmv": 500.0, "delivery_fee": 0.0, "discount": 0.0, "variable_cm_method_a": 45.0, "variable_cm_method_b": 45.0},
            {"order_id": "O5", "customer_id": "C6", "city": "Bengaluru", "is_post_launch": True, "is_night": True, "gmv": 500.0, "net_gmv": 500.0, "delivery_fee": 0.0, "discount": 0.0, "variable_cm_method_a": 45.0, "variable_cm_method_b": 45.0},
        ]
    )

    res = analyze_experiment(orders, customers, experiment)
    assert res["assigned_users_total"] == 8
    assert res["primary_itt"]["control_mean"] == pytest.approx(0.50)
    assert res["primary_itt"]["treatment_mean"] == pytest.approx(0.75)
    assert res["primary_itt"]["absolute_lift"] == pytest.approx(0.25)
    assert res["primary_itt"]["relative_lift_pct"] == pytest.approx(50.0)


def test_scenario_simulation_exact_sensitivity_math():
    cost_params = CostParameters(
        gross_margin_on_goods=0.22,
        packaging_cost_per_order=7.0,
        night_store_cost_per_store_per_night_inr=2300.0,
        notes="test",
    )
    stores = pd.DataFrame(
        [{"store_id": f"SBEN0{i}", "city": "Bengaluru", "night_enabled": True} for i in range(4)]
    )
    # 4 stores x 1 night = 4 store-nights, 100 orders (25/store-night), GMV=500, disc=0, refund=0, fee=25, rider=58
    orders = pd.DataFrame(
        [
            {
                "order_id": f"O{i}",
                "store_id": f"SBEN0{i % 4}",
                "city": "Bengaluru",
                "order_date_ist": pd.Timestamp("2026-09-28").date(),
                "is_post_launch": True,
                "is_night": True,
                "gmv": 500.0,
                "refunded_gmv": 0.0,
                "discount": 0.0,
                "delivery_fee": 25.0,
                "rider_cost_inr": 58.0,
                "packaging_cost_inr": 7.0,
            }
            for i in range(100)
        ]
    )
    # Baseline: NetRev/ord = 0.22*500 + 25 = 135; VarCM/ord = 135 - 58 - 7 = 70
    # Total VarCM = 7000; Store = 4*2300 = 9200; Baseline CM = 7000 - 9200 = -2200
    base_sim = simulate_scenario(orders, stores, cost_params, ScenarioInputs(cities=("Bengaluru",)))
    assert base_sim["projected_cm_8w"] == pytest.approx(-2200.0)
    assert base_sim["breakeven_orders_per_store_night"] == pytest.approx(2300.0 / 70.0)

    # Consolidate 4 -> 2 stores (store cost drops to 4600): CM = 7000 - 4600 = +2400!
    cons_sim = simulate_scenario(
        orders, stores, cost_params, ScenarioInputs(cities=("Bengaluru",), active_stores_per_city=2)
    )
    assert cons_sim["projected_cm_8w"] == pytest.approx(2400.0)
    assert cons_sim["cm_delta_vs_baseline_8w"] == pytest.approx(4600.0)
