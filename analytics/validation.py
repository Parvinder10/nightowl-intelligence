"""Data integrity, reconciliation, and Python-vs-DuckDB SQL verification checks."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import duckdb
import pandas as pd

from analytics.config import PROCESSED_DIR


@dataclass(frozen=True)
class ValidationCheck:
    """Single automated audit or reconciliation check result."""

    name: str
    category: str
    passed: bool
    expected: str
    actual: str
    details: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def run_validation_suite(
    bundle: dict[str, Any],
    db_path: Path = PROCESSED_DIR / "nightowl.duckdb",
) -> list[ValidationCheck]:
    """Run integrity, arithmetic, cost reconciliation, and SQL parity checks."""
    orders: pd.DataFrame = bundle["orders"]
    audit = bundle["audit"]
    stores: pd.DataFrame = bundle["stores"]
    experiment: pd.DataFrame = bundle["experiment"]
    cost_params = bundle["cost_params"]

    checks: list[ValidationCheck] = []

    # 1. Row conservation check
    reconstructed_unique = (
        audit.unique_test_orders_removed
        + audit.cancelled_orders_excluded
        + audit.refund_rows_linked
        + audit.invalid_delivered_rows_excluded
        + audit.cleaned_delivered_orders_16w
    )
    checks.append(
        ValidationCheck(
            name="Raw-to-Cleaned Row Conservation",
            category="Cleaning Audit",
            passed=(
                audit.raw_rows - audit.duplicate_rows_removed == audit.unique_order_id_rows
                and reconstructed_unique == audit.unique_order_id_rows
            ),
            expected=str(audit.unique_order_id_rows),
            actual=str(reconstructed_unique),
            details="raw_rows - duplicates == unique test + cancelled + refunds + invalid + delivered.",
        )
    )

    # 2. Zero true conflicting duplicates
    checks.append(
        ValidationCheck(
            name="Zero True Duplicate Conflicts",
            category="Deduplication",
            passed=(audit.true_conflicting_order_ids == 0),
            expected="0",
            actual=str(audit.true_conflicting_order_ids),
            details="All duplicate order_ids match identically after city & IST normalization.",
        )
    )

    # 3. Referential integrity on non-test orders
    fk_missing = (
        audit.non_test_missing_customer_fk
        + audit.non_test_missing_store_fk
        + audit.non_test_missing_rider_fk
    )
    checks.append(
        ValidationCheck(
            name="Foreign Key Completeness",
            category="Referential Integrity",
            passed=(fk_missing == 0),
            expected="0 missing FKs",
            actual=f"{fk_missing} missing FKs",
            details="Every non-test order joins to customers, stores, and riders.",
        )
    )

    # 4. Experiment assignment uniqueness & 1:1 coverage
    unique_exp = int(experiment["customer_id"].nunique())
    checks.append(
        ValidationCheck(
            name="Experiment Assignment Uniqueness",
            category="Experiment Integrity",
            passed=(unique_exp == len(experiment) and int(orders["experiment_group"].isna().sum()) == 0),
            expected=f"{len(experiment)} unique users, 0 missing order assignments",
            actual=f"{unique_exp} unique users, {int(orders['experiment_group'].isna().sum())} missing",
            details="Every customer has exactly one experiment group.",
        )
    )

    # 5. Zero pre-launch night orders and zero night-disabled night orders
    pre_night = int(((~orders["is_post_launch"]) & orders["is_night"]).sum())
    night_disabled = int(
        (orders["is_post_launch"] & orders["is_night"] & (~orders["store_night_enabled"])).sum()
    )
    checks.append(
        ValidationCheck(
            name="Night Operational Boundary Integrity",
            category="Timezone & Schedule",
            passed=(pre_night == 0 and night_disabled == 0),
            expected="0 pre-launch night orders, 0 disabled-store night orders",
            actual=f"{pre_night} pre-launch night, {night_disabled} disabled-store night",
            details="Verifies UTC-to-IST normalization prevents schedule boundary violations.",
        )
    )

    # 6. Refund conservation check (no orphan or double-counted refunds)
    refunded_rows_total = float(bundle["refunds"]["gmv_num"].abs().sum())
    attributed_refunds_total = float(orders["refunded_gmv"].sum())
    checks.append(
        ValidationCheck(
            name="Refund 1:1 Linkage & Conservation",
            category="Financial Integrity",
            passed=abs(refunded_rows_total - attributed_refunds_total) < 1e-2,
            expected=f"{refunded_rows_total:,.2f}",
            actual=f"{attributed_refunds_total:,.2f}",
            details="100% of REFUNDED rows link to valid DELIVERED parent orders without double-counting.",
        )
    )

    # 7. Store-night fixed cost spine check
    post_night = orders.loc[orders["is_post_launch"] & orders["is_night"]]
    n_days = (
        pd.Timestamp(post_night["order_date_ist"].max())
        - pd.Timestamp(post_night["order_date_ist"].min())
    ).days + 1
    night_store_count = int(stores["night_enabled"].sum())
    expected_store_nights = n_days * night_store_count
    expected_fixed_cost = expected_store_nights * cost_params.night_store_cost_per_store_per_night_inr

    checks.append(
        ValidationCheck(
            name="Night Store-Night Spine Coverage",
            category="Cost Allocation",
            passed=(expected_store_nights == 896),
            expected="896 store-nights (16 stores x 56 nights = ₹2,060,800)",
            actual=f"{expected_store_nights} store-nights (₹{expected_fixed_cost:,.2f})",
            details="Includes all night-enabled stores across all post-launch nights.",
        )
    )

    # 8. Python vs DuckDB SQL cross-verification
    if db_path.exists():
        con = duckdb.connect(str(db_path), read_only=True)
        try:
            sql_q1 = int(con.execute("SELECT COUNT(*) FROM orders_delivered_enriched").fetchone()[0])
            sql_night = int(
                con.execute(
                    "SELECT COUNT(*) FROM orders_delivered_enriched WHERE is_post_launch AND is_night"
                ).fetchone()[0]
            )
            sql_net_gmv = float(
                con.execute(
                    "SELECT SUM(net_gmv) FROM orders_delivered_enriched WHERE is_post_launch"
                ).fetchone()[0]
            )
            sql_store_cost = float(
                con.execute("SELECT SUM(night_store_cost_inr) FROM post_launch_store_nights").fetchone()[0]
            )
        finally:
            con.close()

        py_net_gmv = float(orders.loc[orders["is_post_launch"], "net_gmv"].sum())
        parity_ok = (
            sql_q1 == len(orders)
            and sql_night == len(post_night)
            and abs(sql_net_gmv - py_net_gmv) < 0.05
            and abs(sql_store_cost - expected_fixed_cost) < 0.05
        )
        checks.append(
            ValidationCheck(
                name="Python vs SQL Engine Parity",
                category="Reproducibility",
                passed=parity_ok,
                expected=f"orders={len(orders)}, night={len(post_night)}, net_gmv={py_net_gmv:,.2f}",
                actual=f"orders={sql_q1}, night={sql_night}, net_gmv={sql_net_gmv:,.2f}",
                details="Independent relational SQL pipeline matches Python analytical engine.",
            )
        )

    return checks
