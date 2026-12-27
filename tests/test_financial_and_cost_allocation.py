"""Unit tests with hand-computed fixtures for contribution margin & zero-order store-night allocation."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from analytics.cleaning import clean_and_enrich_dataset
from analytics.profitability import (
    build_store_night_spine,
    compute_city_profitability,
    compute_night_vs_day_profitability,
)


def test_zero_order_store_nights_and_method_a_vs_b_exact_math(tmp_path: Path):
    """Independent fixture with 2 night-enabled stores over 2 nights (4 store-nights total).

    Store SBEN00 has 1 night order on Sep 28 and 0 on Sep 29.
    Store SBEN01 has 0 night orders on Sep 28 and 1 on Sep 29.
    Plus 1 day order on Sep 29 (should NOT incur night store cost).
    """
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "cost_sheet.json").write_text(
        json.dumps(
            {
                "gross_margin_on_goods": 0.22,
                "packaging_cost_per_order": 7.0,
                "night_store_cost_per_store_per_night_inr": 2300.0,
            }
        )
    )
    pd.DataFrame(
        {"hour": list(range(24)), "rider_cost_per_order": [58.0 if h < 4 else 34.0 for h in range(24)]}
    ).to_csv(raw / "cost_rider_by_hour.csv", index=False)
    pd.DataFrame(
        [
            {"store_id": "SBEN00", "city": "Bengaluru", "night_enabled": True},
            {"store_id": "SBEN01", "city": "Bengaluru", "night_enabled": True},
            {"store_id": "SBEN04", "city": "Bengaluru", "night_enabled": False},
        ]
    ).to_csv(raw / "stores.csv", index=False)
    pd.DataFrame([{"rider_id": "RBEN000", "city": "Bengaluru"}]).to_csv(raw / "riders.csv", index=False)
    pd.DataFrame([{"customer_id": "C1", "city": "Bengaluru", "signup_date": "2026-07-01"}]).to_csv(
        raw / "customers.csv", index=False
    )
    pd.DataFrame(
        [{"customer_id": "C1", "experiment_group": "control", "assigned_at": "2026-09-28"}]
    ).to_csv(raw / "experiment_assignment.csv", index=False)

    orders = pd.DataFrame(
        [
            # Night order 1 on 2026-09-28: GMV=1000, disc=100, fee=25, refund=200
            ["O1", "C1", "SBEN00", "RBEN000", "Bengaluru", "2026-09-28 01:00:00", "app", "DELIVERED", 1000.0, 100.0, 25.0, "NIGHT15", 15, 10.0, False],
            ["O1-R", "C1", "SBEN00", "RBEN000", "Bengaluru", "2026-09-28 07:00:00", "app", "REFUNDED", -200.0, 0.0, 0.0, "", 15, None, False],
            # Night order 2 on 2026-09-29: GMV=500, disc=0, fee=0, refund=0
            ["O2", "C1", "SBEN01", "RBEN000", "Bengaluru", "2026-09-29 02:00:00", "app", "DELIVERED", 500.0, 0.0, 0.0, "", 15, 15.0, False],
            # Day order on 2026-09-29 on night-disabled store: GMV=1000, disc=0, fee=15, refund=0
            ["O3", "C1", "SBEN04", "RBEN000", "Bengaluru", "2026-09-29 14:00:00", "app", "DELIVERED", 1000.0, 0.0, 15.0, "", 10, 10.0, False],
        ],
        columns=["order_id", "customer_id", "store_id", "rider_id", "city", "created_at", "source_system", "status", "gmv", "discount", "delivery_fee", "promo_code", "promised_minutes", "delivered_minutes", "is_test"],
    )
    orders.to_csv(raw / "orders.csv", index=False)

    bundle = clean_and_enrich_dataset(raw_dir=raw, processed_dir=tmp_path / "proc", persist=False)
    spine = build_store_night_spine(bundle["orders"], bundle["stores"], bundle["cost_params"])

    # 2 night-enabled stores x 2 nights = 4 store-nights, with 2 zero-order store-nights!
    assert len(spine) == 4
    assert int((spine["order_count"] == 0).sum()) == 2
    assert float(spine["night_store_cost_inr"].sum()) == pytest.approx(4 * 2300.0)

    prof = compute_night_vs_day_profitability(bundle["orders"], bundle["stores"], bundle["cost_params"])
    # Hand calculation for Night:
    # O1 NetRev A = 0.22*(1000-200-100) + 25 = 154 + 25 = 179
    # O2 NetRev A = 0.22*(500-0-0) + 0 = 110
    # Total Night NetRev A = 289. Rider = 58*2 = 116. Pkg = 7*2 = 14. Store = 4*2300 = 9200.
    # Night CM A = 289 - 116 - 14 - 9200 = -9041.0 -> per order = -4520.5
    assert prof["night"]["net_revenue_method_a"] == pytest.approx(289.0)
    assert prof["night"]["contribution_margin_method_a"] == pytest.approx(-9041.0)
    assert prof["night"]["cm_per_order_a"] == pytest.approx(-4520.5)

    # Hand calculation for Method B (O1 NetRev B = 0.22*(1000-100)+25-200 = 198+25-200 = 23):
    # Total Night NetRev B = 23 + 110 = 133 -> CM B = 133 - 116 - 14 - 9200 = -9197.0
    assert prof["night"]["contribution_margin_method_b"] == pytest.approx(-9197.0)

    # Hand calculation for Day (O3):
    # NetRev = 0.22*1000 + 15 = 235. Rider = 34. Pkg = 7. Store = 0. CM = 194.0
    assert prof["day"]["contribution_margin_method_a"] == pytest.approx(194.0)

    city_prof = compute_city_profitability(bundle["orders"], bundle["stores"], bundle["cost_params"], daypart="Night")
    assert city_prof.iloc[0]["zero_order_store_nights"] == 2
    assert city_prof.iloc[0]["cm_per_order_a"] == pytest.approx(-4520.5)
