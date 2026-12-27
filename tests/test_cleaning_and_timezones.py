"""Unit tests for duplicate detection, timezone normalization, night/day splits, and refund linkage."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from analytics.cleaning import (
    clean_and_enrich_dataset,
    classify_and_deduplicate_orders,
    normalize_city_series,
    normalize_timestamps_to_ist,
)


def test_normalize_timestamps_handles_utc_and_ist_boundaries():
    created_at = pd.Series(
        [
            "2026-09-27T18:29:59Z",  # 2026-09-27 23:59:59 IST (Pre-launch Day)
            "2026-09-27T18:30:00Z",  # 2026-09-28 00:00:00 IST (Post-launch Night boundary!)
            "2026-09-27T22:29:59Z",  # 2026-09-28 03:59:59 IST (Post-launch Night!)
            "2026-09-27T22:30:00Z",  # 2026-09-28 04:00:00 IST (Post-launch Day boundary!)
            "2026-09-28 01:15:00",   # Already IST -> must NOT be shifted +5:30 again!
        ]
    )
    src = pd.Series(["legacy_pos", "legacy_pos", "legacy_pos", "legacy_pos", "app"])
    ist, is_utc = normalize_timestamps_to_ist(created_at, src)

    assert list(is_utc) == [True, True, True, True, False]
    assert ist.iloc[0] == pd.Timestamp("2026-09-27 23:59:59")
    assert ist.iloc[1] == pd.Timestamp("2026-09-28 00:00:00")
    assert ist.iloc[2] == pd.Timestamp("2026-09-28 03:59:59")
    assert ist.iloc[3] == pd.Timestamp("2026-09-28 04:00:00")
    assert ist.iloc[4] == pd.Timestamp("2026-09-28 01:15:00")


def test_city_normalization_maps_all_known_variants():
    s = pd.Series(["Bengaluru", "Bangalore", "BLR", "bengaluru ", "Bombay", "mumbai", "Gurgaon", "Hyd", "hyderabad "])
    norm = normalize_city_series(s).tolist()
    assert norm == ["Bengaluru", "Bengaluru", "Bengaluru", "Bengaluru", "Mumbai", "Mumbai", "Gurugram", "Hyderabad", "Hyderabad"]


def test_duplicate_detection_separates_normalized_equivalent_from_true_conflicts():
    # Exact + normalized equivalent duplicates -> allowed, removes 2 rows
    df_ok = pd.DataFrame(
        [
            ["O1", "C1", "S1", "R1", "Bangalore", "2026-10-01T19:00:00Z", "legacy_pos", "DELIVERED", 500.0, 0.0, 25.0, "", 15, 12.0, "False"],
            ["O1", "C1", "S1", "R1", "Bengaluru", "2026-10-02 00:30:00", "app", "DELIVERED", 500.0, 0.0, 25.0, "", 15, 12.0, "False"],
            ["O2", "C1", "S1", "R1", "Mumbai", "2026-10-02 12:00:00", "app", "DELIVERED", 300.0, 0.0, 15.0, "", 10, 9.0, "False"],
            ["O2", "C1", "S1", "R1", "Mumbai", "2026-10-02 12:00:00", "app", "DELIVERED", 300.0, 0.0, 15.0, "", 10, 9.0, "False"],
        ],
        columns=["order_id", "customer_id", "store_id", "rider_id", "city", "created_at", "source_system", "status", "gmv", "discount", "delivery_fee", "promo_code", "promised_minutes", "delivered_minutes", "is_test"],
    )
    dedup, stats = classify_and_deduplicate_orders(df_ok)
    assert len(dedup) == 2
    assert stats["duplicate_rows_removed"] == 2
    assert stats["exact_duplicate_rows"] == 1
    assert stats["normalized_equivalent_duplicate_rows"] == 1
    assert stats["true_conflicting_order_ids"] == 0

    # True conflict (different GMV for same order_id) -> must NEVER silently drop!
    df_bad = df_ok.iloc[:2].copy()
    df_bad.loc[1, "gmv"] = 650.0
    with pytest.raises(ValueError, match="true conflicting"):
        classify_and_deduplicate_orders(df_bad)


def test_refund_linkage_prevents_6h_timestamp_cross_daypart_error(tmp_path: Path):
    # Synthetic fixture: 1 evening order (20:00 IST) with +6h refund at 02:00 IST next day!
    # Plus 1 night order (01:00 IST) with +6h refund at 07:00 IST!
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
    pd.DataFrame({"hour": list(range(24)), "rider_cost_per_order": [58 if h < 4 else 34 for h in range(24)]}).to_csv(
        raw / "cost_rider_by_hour.csv", index=False
    )
    pd.DataFrame(
        [
            {"store_id": "SBEN00", "city": "Bengaluru", "night_enabled": True},
        ]
    ).to_csv(raw / "stores.csv", index=False)
    pd.DataFrame([{"rider_id": "RBEN000", "city": "Bengaluru"}]).to_csv(raw / "riders.csv", index=False)
    pd.DataFrame([{"customer_id": "C001", "city": "Bengaluru", "signup_date": "2026-07-01"}]).to_csv(
        raw / "customers.csv", index=False
    )
    pd.DataFrame(
        [{"customer_id": "C001", "experiment_group": "control", "assigned_at": "2026-09-28"}]
    ).to_csv(raw / "experiment_assignment.csv", index=False)

    orders = pd.DataFrame(
        [
            # Day order at 20:00 IST -> refund row is at 02:00 IST (+6h) -> MUST stay attributed to DAY!
            ["O1", "C001", "SBEN00", "RBEN000", "Bengaluru", "2026-09-28 20:00:00", "app", "DELIVERED", 1000.0, 0.0, 15.0, "", 10, 9.0, False],
            ["O1-R", "C001", "SBEN00", "RBEN000", "Bengaluru", "2026-09-29 02:00:00", "app", "REFUNDED", -200.0, 0.0, 0.0, "", 10, None, False],
            # Night order at 01:00 IST -> refund row is at 07:00 IST (+6h) -> MUST stay attributed to NIGHT!
            ["O2", "C001", "SBEN00", "RBEN000", "Bengaluru", "2026-09-29 01:00:00", "app", "DELIVERED", 500.0, 0.0, 25.0, "", 15, 14.0, False],
            ["O2-R", "C001", "SBEN00", "RBEN000", "Bengaluru", "2026-09-29 07:00:00", "app", "REFUNDED", -50.0, 0.0, 0.0, "", 15, None, False],
        ],
        columns=["order_id", "customer_id", "store_id", "rider_id", "city", "created_at", "source_system", "status", "gmv", "discount", "delivery_fee", "promo_code", "promised_minutes", "delivered_minutes", "is_test"],
    )
    orders.to_csv(raw / "orders.csv", index=False)

    bundle = clean_and_enrich_dataset(raw_dir=raw, processed_dir=tmp_path / "proc", persist=False)
    cleaned = bundle["orders"]
    assert len(cleaned) == 2
    o1 = cleaned.loc[cleaned["order_id"] == "O1"].iloc[0]
    o2 = cleaned.loc[cleaned["order_id"] == "O2"].iloc[0]
    assert o1["daypart"] == "Day" and o1["refunded_gmv"] == 200.0 and o1["net_gmv"] == 800.0
    assert o2["daypart"] == "Night" and o2["refunded_gmv"] == 50.0 and o2["net_gmv"] == 450.0
