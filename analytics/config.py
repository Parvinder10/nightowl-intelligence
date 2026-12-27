"""Centralized configuration, constants, and path resolution for NightOwl Intelligence."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env", override=False)

DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
RAW_ZIP_PATH = RAW_DIR / "zippto_night_owl_v1.1.zip"
RAW_UNPACKED_DIR = RAW_DIR / "unpacked"
PROCESSED_DIR = DATA_DIR / "processed"
EXPORTS_DIR = DATA_DIR / "exports"
SQL_DIR = PROJECT_ROOT / "sql"
DOCS_DIR = PROJECT_ROOT / "docs"
REPORTS_DIR = PROJECT_ROOT / "reports"

DEFAULT_DATASET_URL = os.getenv(
    "DATASET_URL",
    "https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip",
)
AUTO_DOWNLOAD_DATASET = os.getenv("AUTO_DOWNLOAD_DATASET", "true").lower() in {
    "1",
    "true",
    "yes",
}

LAUNCH_TIMESTAMP_IST_STR = "2026-09-28 00:00:00"
LAUNCH_TIMESTAMP_IST = datetime(2026, 9, 28, 0, 0, 0)
DATASET_START_DATE_STR = "2026-08-03"
DATASET_END_DATE_STR = "2026-11-22"

NIGHT_START_HOUR = 0
NIGHT_END_HOUR_EXCLUSIVE = 4  # 00:00 to 03:59:59 IST

CITY_NORMALIZATION_MAP: dict[str, str] = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad",
}

CANONICAL_CITIES: tuple[str, ...] = ("Bengaluru", "Mumbai", "Gurugram", "Hyderabad")


@dataclass(frozen=True)
class CostParameters:
    """Cost assumptions loaded dynamically from cost_sheet.json."""

    gross_margin_on_goods: float
    packaging_cost_per_order: float
    night_store_cost_per_store_per_night_inr: float
    notes: str


def load_cost_parameters(raw_dir: Path = RAW_UNPACKED_DIR) -> CostParameters:
    """Load cost parameters from cost_sheet.json without hardcoding values."""
    cost_path = raw_dir / "cost_sheet.json"
    if not cost_path.exists():
        raise FileNotFoundError(f"Missing cost_sheet.json at {cost_path}")
    payload = json.loads(cost_path.read_text(encoding="utf-8"))
    return CostParameters(
        gross_margin_on_goods=float(payload["gross_margin_on_goods"]),
        packaging_cost_per_order=float(payload["packaging_cost_per_order"]),
        night_store_cost_per_store_per_night_inr=float(
            payload["night_store_cost_per_store_per_night_inr"]
        ),
        notes=str(payload.get("notes", "")),
    )
