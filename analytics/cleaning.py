"""Data cleaning, timezone normalization, deduplication, and DuckDB materialization."""

from __future__ import annotations

import gc
import json
import logging
import shutil
from dataclasses import asdict, dataclass
from datetime import timedelta
from pathlib import Path
from typing import Any

import duckdb
import numpy as np
import pandas as pd

from analytics.config import (
    CITY_NORMALIZATION_MAP,
    DATASET_START_DATE_STR,
    LAUNCH_TIMESTAMP_IST,
    NIGHT_END_HOUR_EXCLUSIVE,
    NIGHT_START_HOUR,
    PROCESSED_DIR,
    RAW_UNPACKED_DIR,
    SQL_DIR,
    load_cost_parameters,
)

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class CleaningAudit:
    """Comprehensive audit trail of raw data, anomalies, and cleaning transformations."""

    raw_rows: int
    unique_order_id_rows: int
    duplicate_rows_removed: int
    exact_duplicate_rows: int
    normalized_equivalent_duplicate_rows: int
    true_conflicting_order_ids: int
    duplicate_non_test_rows: int
    duplicate_test_rows: int
    duplicate_delivered_rows: int
    duplicate_refunded_rows: int
    duplicate_cancelled_rows: int
    raw_utc_rows: int
    raw_ist_rows: int
    unique_test_orders_removed: int
    unique_non_test_rows: int
    cancelled_orders_excluded: int
    refund_rows_linked: int
    invalid_delivered_rows_excluded: int
    cleaned_delivered_orders_16w: int
    cleaned_delivered_orders_post_launch: int
    cleaned_delivered_orders_pre_launch: int
    post_launch_night_orders: int
    post_launch_day_orders: int
    missing_delivered_minutes_raw: int
    missing_promo_code_raw: int
    non_test_missing_customer_fk: int
    non_test_missing_store_fk: int
    non_test_missing_rider_fk: int
    city_variants_normalized: dict[str, int]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def normalize_city_series(series: pd.Series) -> pd.Series:
    """Canonicalize city spelling variants without inventing values."""
    cleaned = series.astype(str).str.strip()
    mapped = cleaned.str.lower().map(CITY_NORMALIZATION_MAP)
    return mapped.fillna(cleaned)


def normalize_timestamps_to_ist(
    created_at: pd.Series, source_system: pd.Series | None = None
) -> tuple[pd.Series, pd.Series]:
    """Convert mixed UTC ('...Z') and local IST timestamps cleanly to naive IST datetimes.

    Returns (created_at_ist, is_raw_utc).
    Never double-converts already-local IST rows.
    """
    ts_str = created_at.astype(str).str.strip()
    is_utc = ts_str.str.endswith("Z")

    parsed = pd.Series(pd.NaT, index=created_at.index, dtype="datetime64[ns]")
    if is_utc.any():
        utc_dt = pd.to_datetime(ts_str[is_utc].str.rstrip("Z"), format="mixed", errors="coerce")
        parsed.loc[is_utc] = utc_dt + timedelta(hours=5, minutes=30)
    if (~is_utc).any():
        ist_dt = pd.to_datetime(ts_str[~is_utc], format="mixed", errors="coerce")
        parsed.loc[~is_utc] = ist_dt

    if source_system is not None:
        mismatch = (is_utc & (source_system == "app")).sum()
        if mismatch > 0:
            logger.warning("Found %d rows with 'Z' timestamp but source_system='app'", int(mismatch))

    return parsed, is_utc


def classify_and_deduplicate_orders(raw_orders: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Inspect duplicate order_ids, verify normalized equivalence, and remove duplicates safely.

    Distinguishes exact duplicates, formatting/city-equivalent duplicates, and true conflicts.
    Raises ValueError if true conflicting records share an order_id after normalization.
    """
    df = raw_orders.copy()
    df["city_norm"] = normalize_city_series(df["city"])
    df["created_at_ist"], df["is_raw_utc"] = normalize_timestamps_to_ist(
        df["created_at"], df.get("source_system")
    )
    df["status_norm"] = df["status"].astype(str).str.strip().str.upper()
    df["gmv_num"] = pd.to_numeric(df["gmv"], errors="coerce")
    df["discount_num"] = pd.to_numeric(df["discount"], errors="coerce")
    df["delivery_fee_num"] = pd.to_numeric(df["delivery_fee"], errors="coerce")
    df["promised_num"] = pd.to_numeric(df["promised_minutes"], errors="coerce")
    df["delivered_num"] = pd.to_numeric(df["delivered_minutes"], errors="coerce")
    df["promo_norm"] = df["promo_code"].fillna("").astype(str).str.strip()
    df["is_test_bool"] = df["is_test"].astype(str).str.strip().str.lower() == "true"

    exact_dups = int(df.duplicated(subset=list(raw_orders.columns), keep="first").sum())

    dup_mask = df.duplicated(subset=["order_id"], keep=False)
    dup_df = df.loc[dup_mask]

    compare_cols = [
        "customer_id",
        "store_id",
        "rider_id",
        "city_norm",
        "created_at_ist",
        "status_norm",
        "gmv_num",
        "discount_num",
        "delivery_fee_num",
        "promo_norm",
        "promised_num",
        "delivered_num",
        "is_test_bool",
    ]

    true_conflicts = 0
    if not dup_df.empty:
        # Fill NaN for delivered_num safely during equality grouping
        check_df = dup_df[["order_id"] + compare_cols].copy()
        check_df["delivered_num"] = check_df["delivered_num"].fillna(-999999.0)
        nunique_per_oid = check_df.groupby("order_id")[compare_cols].nunique(dropna=False)
        conflicting_mask = (nunique_per_oid > 1).any(axis=1)
        true_conflicts = int(conflicting_mask.sum())
        if true_conflicts > 0:
            conflict_ids = nunique_per_oid.index[conflicting_mask].tolist()[:5]
            raise ValueError(
                f"Detected {true_conflicts} true conflicting duplicate order_ids after normalization: {conflict_ids}"
            )

    # Deterministic keep order: prefer app row first if present, then earliest timestamp
    df["_src_prio"] = np.where(df["source_system"] == "app", 0, 1)
    df_sorted = df.sort_values(
        by=["order_id", "_src_prio", "created_at_ist", "city_norm"],
        kind="mergesort",
    )
    removed_mask = df_sorted.duplicated(subset=["order_id"], keep="first")
    removed_df = df_sorted.loc[removed_mask]
    dedup_df = df_sorted.loc[~removed_mask].drop(columns=["_src_prio"]).copy()

    stats = {
        "raw_rows": int(len(df)),
        "unique_order_id_rows": int(len(dedup_df)),
        "duplicate_rows_removed": int(removed_mask.sum()),
        "exact_duplicate_rows": exact_dups,
        "normalized_equivalent_duplicate_rows": int(removed_mask.sum()) - exact_dups,
        "true_conflicting_order_ids": true_conflicts,
        "duplicate_non_test_rows": int((~removed_df["is_test_bool"]).sum()),
        "duplicate_test_rows": int(removed_df["is_test_bool"].sum()),
        "duplicate_delivered_rows": int((removed_df["status_norm"] == "DELIVERED").sum()),
        "duplicate_refunded_rows": int((removed_df["status_norm"] == "REFUNDED").sum()),
        "duplicate_cancelled_rows": int((removed_df["status_norm"] == "CANCELLED").sum()),
    }
    return dedup_df, stats


def clean_and_enrich_dataset(
    raw_dir: Path = RAW_UNPACKED_DIR,
    processed_dir: Path = PROCESSED_DIR,
    persist: bool = True,
) -> dict[str, Any]:
    """Run complete cleaning pipeline, return cleaned DataFrames + CleaningAudit + dimensions."""
    raw_orders = pd.read_csv(raw_dir / "orders.csv", dtype={"promo_code": "string"})
    customers = pd.read_csv(raw_dir / "customers.csv")
    stores = pd.read_csv(raw_dir / "stores.csv")
    riders = pd.read_csv(raw_dir / "riders.csv")
    experiment = pd.read_csv(raw_dir / "experiment_assignment.csv")
    rider_cost_df = pd.read_csv(raw_dir / "cost_rider_by_hour.csv")
    cost_params = load_cost_parameters(raw_dir)

    stores["night_enabled"] = stores["night_enabled"].astype(bool)
    city_variants_raw = raw_orders["city"].fillna("NULL").value_counts().to_dict()

    missing_delivered_minutes_raw = int(raw_orders["delivered_minutes"].isna().sum())
    missing_promo_code_raw = int(raw_orders["promo_code"].isna().sum())
    raw_utc_rows = int(raw_orders["created_at"].astype(str).str.endswith("Z").sum())
    raw_ist_rows = int(len(raw_orders)) - raw_utc_rows

    dedup_df, dup_stats = classify_and_deduplicate_orders(raw_orders)

    non_test_df = dedup_df.loc[~dedup_df["is_test_bool"]].copy()
    unique_test_orders_removed = int(dedup_df["is_test_bool"].sum())

    # Referential integrity checks on non-test rows
    non_test_missing_cust = int((~non_test_df["customer_id"].isin(customers["customer_id"])).sum())
    non_test_missing_store = int((~non_test_df["store_id"].isin(stores["store_id"])).sum())
    non_test_missing_rider = int((~non_test_df["rider_id"].isin(riders["rider_id"])).sum())

    cancelled_df = non_test_df.loc[non_test_df["status_norm"] == "CANCELLED"].copy()
    refund_df = non_test_df.loc[non_test_df["status_norm"] == "REFUNDED"].copy()
    delivered_candidates = non_test_df.loc[non_test_df["status_norm"] == "DELIVERED"].copy()

    valid_mask = (
        delivered_candidates["gmv_num"].notna()
        & (delivered_candidates["gmv_num"] > 0)
        & delivered_candidates["delivered_num"].notna()
        & (delivered_candidates["delivered_num"] > 0)
        & delivered_candidates["created_at_ist"].notna()
        & (delivered_candidates["discount_num"] >= 0)
        & (delivered_candidates["delivery_fee_num"] >= 0)
    )
    invalid_delivered_rows = int((~valid_mask).sum())
    orders = delivered_candidates.loc[valid_mask].copy()

    # Link refund rows (-R) back to parent order_id
    refund_df["parent_order_id"] = refund_df["order_id"].str.replace(r"-R$", "", regex=True)
    refund_agg = refund_df.groupby("parent_order_id", as_index=False).agg(
        refunded_gmv=("gmv_num", lambda s: float(np.abs(s).sum())),
        refund_created_at_ist=("created_at_ist", "min"),
        refund_row_count=("order_id", "count"),
    )

    orders = orders.merge(refund_agg, how="left", left_on="order_id", right_on="parent_order_id")
    orders["refunded_gmv"] = orders["refunded_gmv"].fillna(0.0)
    orders["is_refunded"] = orders["refunded_gmv"] > 0
    orders["refund_row_count"] = orders["refund_row_count"].fillna(0).astype(int)
    orders.drop(columns=["parent_order_id"], inplace=True)

    # Standardize column names cleanly
    orders = orders.rename(
        columns={
            "city_norm": "city",
            "gmv_num": "gmv",
            "discount_num": "discount",
            "delivery_fee_num": "delivery_fee",
            "promised_num": "promised_minutes",
            "delivered_num": "delivered_minutes",
            "promo_norm": "promo_code_clean",
        },
        errors="ignore",
    )
    # Remove old unnormalized raw columns if duplicated names
    keep_cols = [
        "order_id",
        "customer_id",
        "store_id",
        "rider_id",
        "city",
        "raw_created_at" if "raw_created_at" in orders.columns else "created_at",
        "created_at_ist",
        "is_raw_utc",
        "source_system",
        "gmv",
        "discount",
        "delivery_fee",
        "promo_code_clean",
        "promised_minutes",
        "delivered_minutes",
        "refunded_gmv",
        "is_refunded",
        "refund_created_at_ist",
        "refund_row_count",
    ]
    # Handle column conflict when renaming city_norm -> city while raw city exists
    orders = orders.loc[:, ~orders.columns.duplicated(keep="last")]

    # Actually let's be explicit to avoid any ambiguity between raw 'city' and 'city_norm':
    orders_clean = pd.DataFrame(
        {
            "order_id": delivered_candidates.loc[valid_mask, "order_id"].values,
            "customer_id": delivered_candidates.loc[valid_mask, "customer_id"].values,
            "store_id": delivered_candidates.loc[valid_mask, "store_id"].values,
            "rider_id": delivered_candidates.loc[valid_mask, "rider_id"].values,
            "city": delivered_candidates.loc[valid_mask, "city_norm"].values,
            "raw_created_at": delivered_candidates.loc[valid_mask, "created_at"].values,
            "created_at_ist": delivered_candidates.loc[valid_mask, "created_at_ist"].values,
            "is_raw_utc": delivered_candidates.loc[valid_mask, "is_raw_utc"].values,
            "source_system": delivered_candidates.loc[valid_mask, "source_system"].values,
            "gmv": delivered_candidates.loc[valid_mask, "gmv_num"].astype(float).values,
            "discount": delivered_candidates.loc[valid_mask, "discount_num"].astype(float).values,
            "delivery_fee": delivered_candidates.loc[valid_mask, "delivery_fee_num"]
            .astype(float)
            .values,
            "promo_code": delivered_candidates.loc[valid_mask, "promo_norm"].values,
            "promised_minutes": delivered_candidates.loc[valid_mask, "promised_num"]
            .astype(int)
            .values,
            "delivered_minutes": delivered_candidates.loc[valid_mask, "delivered_num"]
            .astype(float)
            .values,
        }
    )
    orders_clean = orders_clean.merge(
        refund_agg, how="left", left_on="order_id", right_on="parent_order_id"
    ).drop(columns=["parent_order_id"])
    orders_clean["refunded_gmv"] = orders_clean["refunded_gmv"].fillna(0.0)
    orders_clean["is_refunded"] = orders_clean["refunded_gmv"] > 0
    orders_clean["refund_row_count"] = orders_clean["refund_row_count"].fillna(0).astype(int)
    orders_clean["net_gmv"] = orders_clean["gmv"] - orders_clean["refunded_gmv"]

    # Derive temporal & operational indicators
    dt_idx = pd.to_datetime(orders_clean["created_at_ist"])
    orders_clean["order_date_ist"] = dt_idx.dt.date
    orders_clean["order_hour_ist"] = dt_idx.dt.hour.astype(int)
    orders_clean["day_of_week_num"] = dt_idx.dt.dayofweek.astype(int)
    orders_clean["day_of_week"] = dt_idx.dt.strftime("%a")
    start_date = pd.Timestamp(DATASET_START_DATE_STR)
    orders_clean["week_number"] = (((dt_idx.dt.normalize() - start_date).dt.days // 7) + 1).astype(
        int
    )
    orders_clean["is_night"] = (orders_clean["order_hour_ist"] >= NIGHT_START_HOUR) & (
        orders_clean["order_hour_ist"] < NIGHT_END_HOUR_EXCLUSIVE
    )
    orders_clean["daypart"] = np.where(orders_clean["is_night"], "Night", "Day")
    orders_clean["is_post_launch"] = dt_idx >= pd.Timestamp(LAUNCH_TIMESTAMP_IST)
    orders_clean["is_on_time"] = (
        orders_clean["delivered_minutes"] <= orders_clean["promised_minutes"]
    )
    orders_clean["delivery_delay_minutes"] = (
        orders_clean["delivered_minutes"] - orders_clean["promised_minutes"]
    )

    # Enrich with dimensions & costs
    orders_clean = orders_clean.merge(
        stores[["store_id", "night_enabled"]].rename(columns={"night_enabled": "store_night_enabled"}),
        on="store_id",
        how="left",
    )
    orders_clean = orders_clean.merge(
        customers[["customer_id", "signup_date"]].rename(
            columns={"signup_date": "customer_signup_date"}
        ),
        on="customer_id",
        how="left",
    )
    orders_clean = orders_clean.merge(
        experiment[["customer_id", "experiment_group"]],
        on="customer_id",
        how="left",
    )
    orders_clean = orders_clean.merge(
        rider_cost_df.rename(
            columns={"hour": "order_hour_ist", "rider_cost_per_order": "rider_cost_inr"}
        ),
        on="order_hour_ist",
        how="left",
    )
    orders_clean["packaging_cost_inr"] = cost_params.packaging_cost_per_order
    gm = cost_params.gross_margin_on_goods
    orders_clean["net_revenue_method_a"] = (
        gm * (orders_clean["net_gmv"] - orders_clean["discount"]) + orders_clean["delivery_fee"]
    )
    orders_clean["net_revenue_method_b"] = (
        gm * (orders_clean["gmv"] - orders_clean["discount"])
        + orders_clean["delivery_fee"]
        - orders_clean["refunded_gmv"]
    )
    orders_clean["variable_cm_method_a"] = (
        orders_clean["net_revenue_method_a"]
        - orders_clean["rider_cost_inr"]
        - orders_clean["packaging_cost_inr"]
    )
    orders_clean["variable_cm_method_b"] = (
        orders_clean["net_revenue_method_b"]
        - orders_clean["rider_cost_inr"]
        - orders_clean["packaging_cost_inr"]
    )

    # Also keep cleaned cancelled orders enriched with IST timestamps & city for operational diagnostics
    cancelled_clean = pd.DataFrame(
        {
            "order_id": cancelled_df["order_id"].values,
            "customer_id": cancelled_df["customer_id"].values,
            "store_id": cancelled_df["store_id"].values,
            "rider_id": cancelled_df["rider_id"].values,
            "city": cancelled_df["city_norm"].values,
            "created_at_ist": cancelled_df["created_at_ist"].values,
            "order_hour_ist": pd.to_datetime(cancelled_df["created_at_ist"]).dt.hour.astype(int).values,
            "is_night": (
                (pd.to_datetime(cancelled_df["created_at_ist"]).dt.hour >= NIGHT_START_HOUR)
                & (
                    pd.to_datetime(cancelled_df["created_at_ist"]).dt.hour
                    < NIGHT_END_HOUR_EXCLUSIVE
                )
            ).values,
            "is_post_launch": (
                pd.to_datetime(cancelled_df["created_at_ist"]) >= pd.Timestamp(LAUNCH_TIMESTAMP_IST)
            ).values,
            "gmv": cancelled_df["gmv_num"].astype(float).values,
            "discount": cancelled_df["discount_num"].astype(float).values,
            "delivery_fee": cancelled_df["delivery_fee_num"].astype(float).values,
            "promo_code": cancelled_df["promo_norm"].values,
        }
    )

    post_mask = orders_clean["is_post_launch"]
    audit = CleaningAudit(
        raw_rows=dup_stats["raw_rows"],
        unique_order_id_rows=dup_stats["unique_order_id_rows"],
        duplicate_rows_removed=dup_stats["duplicate_rows_removed"],
        exact_duplicate_rows=dup_stats["exact_duplicate_rows"],
        normalized_equivalent_duplicate_rows=dup_stats["normalized_equivalent_duplicate_rows"],
        true_conflicting_order_ids=dup_stats["true_conflicting_order_ids"],
        duplicate_non_test_rows=dup_stats["duplicate_non_test_rows"],
        duplicate_test_rows=dup_stats["duplicate_test_rows"],
        duplicate_delivered_rows=dup_stats["duplicate_delivered_rows"],
        duplicate_refunded_rows=dup_stats["duplicate_refunded_rows"],
        duplicate_cancelled_rows=dup_stats["duplicate_cancelled_rows"],
        raw_utc_rows=raw_utc_rows,
        raw_ist_rows=raw_ist_rows,
        unique_test_orders_removed=unique_test_orders_removed,
        unique_non_test_rows=int(len(non_test_df)),
        cancelled_orders_excluded=int(len(cancelled_clean)),
        refund_rows_linked=int(len(refund_df)),
        invalid_delivered_rows_excluded=invalid_delivered_rows,
        cleaned_delivered_orders_16w=int(len(orders_clean)),
        cleaned_delivered_orders_post_launch=int(post_mask.sum()),
        cleaned_delivered_orders_pre_launch=int((~post_mask).sum()),
        post_launch_night_orders=int((post_mask & orders_clean["is_night"]).sum()),
        post_launch_day_orders=int((post_mask & (~orders_clean["is_night"])).sum()),
        missing_delivered_minutes_raw=missing_delivered_minutes_raw,
        missing_promo_code_raw=missing_promo_code_raw,
        non_test_missing_customer_fk=non_test_missing_cust,
        non_test_missing_store_fk=non_test_missing_store,
        non_test_missing_rider_fk=non_test_missing_rider,
        city_variants_normalized={str(k): int(v) for k, v in city_variants_raw.items()},
    )

    if persist:
        processed_dir.mkdir(parents=True, exist_ok=True)
        orders_clean.to_parquet(processed_dir / "orders_cleaned.parquet", index=False)
        cancelled_clean.to_parquet(processed_dir / "orders_cancelled.parquet", index=False)
        customers.to_parquet(processed_dir / "customers.parquet", index=False)
        stores.to_parquet(processed_dir / "stores.parquet", index=False)
        riders.to_parquet(processed_dir / "riders.parquet", index=False)
        experiment.to_parquet(processed_dir / "experiment.parquet", index=False)
        rider_cost_df.to_parquet(processed_dir / "cost_rider_by_hour.parquet", index=False)
        refund_df[["order_id", "gmv_num", "created_at_ist"]].to_parquet(
            processed_dir / "refunds.parquet", index=False
        )
        (processed_dir / "cost_sheet.json").write_text(
            (raw_dir / "cost_sheet.json").read_text(encoding="utf-8"), encoding="utf-8"
        )
        (processed_dir / "cleaning_audit.json").write_text(
            json.dumps(audit.to_dict(), indent=2), encoding="utf-8"
        )
        materialize_duckdb(raw_dir=raw_dir, db_path=processed_dir / "nightowl.duckdb")

    return {
        "orders": orders_clean,
        "cancelled": cancelled_clean,
        "refunds": refund_df,
        "customers": customers,
        "stores": stores,
        "riders": riders,
        "experiment": experiment,
        "rider_cost": rider_cost_df,
        "cost_params": cost_params,
        "audit": audit,
    }


def materialize_duckdb(
    raw_dir: Path = RAW_UNPACKED_DIR,
    db_path: Path = PROCESSED_DIR / "nightowl.duckdb",
) -> Path:
    """Create and populate the analytical DuckDB database using the repo SQL files."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    gc.collect()

    tmp_db = db_path.with_name(f"{db_path.name}.tmp")
    tmp_wal = tmp_db.with_name(f"{tmp_db.name}.wal")
    db_wal = db_path.with_name(f"{db_path.name}.wal")
    tmp_dir = db_path.parent / ".duckdb_tmp"

    for stale in (tmp_db, tmp_wal):
        if stale.exists():
            stale.unlink()
    shutil.rmtree(tmp_dir, ignore_errors=True)
    tmp_dir.mkdir(parents=True, exist_ok=True)

    try:
        con = duckdb.connect(str(tmp_db))
        try:
            # Constrain pool size and spill temp files to db_path's volume rather than OS tmp.
            con.execute(f"SET temp_directory='{tmp_dir.as_posix()}';")
            con.execute("SET memory_limit='256MB';")
            con.execute("SET threads=1;")
            con.execute("SET preserve_insertion_order=false;")

            con.execute(
                f"CREATE OR REPLACE TABLE raw_orders AS SELECT * FROM read_csv_auto('{raw_dir.as_posix()}/orders.csv', header=true, all_varchar=true);"
            )
            con.execute(
                f"CREATE OR REPLACE TABLE raw_customers AS SELECT * FROM read_csv_auto('{raw_dir.as_posix()}/customers.csv', header=true);"
            )
            con.execute(
                f"CREATE OR REPLACE TABLE raw_stores AS SELECT * FROM read_csv_auto('{raw_dir.as_posix()}/stores.csv', header=true);"
            )
            con.execute(
                f"CREATE OR REPLACE TABLE raw_riders AS SELECT * FROM read_csv_auto('{raw_dir.as_posix()}/riders.csv', header=true);"
            )
            con.execute(
                f"CREATE OR REPLACE TABLE raw_experiment_assignment AS SELECT * FROM read_csv_auto('{raw_dir.as_posix()}/experiment_assignment.csv', header=true);"
            )
            con.execute(
                f"CREATE OR REPLACE TABLE raw_cost_rider_by_hour AS SELECT * FROM read_csv_auto('{raw_dir.as_posix()}/cost_rider_by_hour.csv', header=true);"
            )
            con.execute(
                f"CREATE OR REPLACE TABLE raw_cost_sheet AS SELECT * FROM read_json_auto('{raw_dir.as_posix()}/cost_sheet.json');"
            )
            con.execute("CHECKPOINT;")

            for sql_file in ("cleaning.sql", "profitability.sql", "experiment.sql"):
                sql_text = (SQL_DIR / sql_file).read_text(encoding="utf-8")
                con.execute(sql_text)
                con.execute("CHECKPOINT;")
        finally:
            con.close()
            gc.collect()

        if db_wal.exists():
            db_wal.unlink()
        tmp_db.replace(db_path)
    finally:
        for leftover in (tmp_db, tmp_wal):
            if leftover.exists():
                leftover.unlink()
        shutil.rmtree(tmp_dir, ignore_errors=True)

    return db_path
