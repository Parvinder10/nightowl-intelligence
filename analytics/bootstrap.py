"""Dataset bootstrapper so the app works identically locally and on clean cloud deploys."""

from __future__ import annotations

import logging
import zipfile
from pathlib import Path

import requests

from analytics.config import (
    AUTO_DOWNLOAD_DATASET,
    DEFAULT_DATASET_URL,
    RAW_UNPACKED_DIR,
    RAW_ZIP_PATH,
)

logger = logging.getLogger(__name__)

REQUIRED_RAW_FILES = (
    "orders.csv",
    "customers.csv",
    "stores.csv",
    "riders.csv",
    "experiment_assignment.csv",
    "cost_rider_by_hour.csv",
    "cost_sheet.json",
)


def raw_dataset_present(raw_dir: Path = RAW_UNPACKED_DIR) -> bool:
    """Return True if all expected raw competition files exist."""
    return all((raw_dir / fname).exists() for fname in REQUIRED_RAW_FILES)


def ensure_raw_dataset(
    raw_dir: Path = RAW_UNPACKED_DIR,
    zip_path: Path = RAW_ZIP_PATH,
    dataset_url: str = DEFAULT_DATASET_URL,
    allow_download: bool = AUTO_DOWNLOAD_DATASET,
) -> Path:
    """Ensure the competition dataset is available locally; download & extract if configured."""
    if raw_dataset_present(raw_dir):
        return raw_dir

    if zip_path.exists():
        logger.info("Extracting existing dataset archive %s -> %s", zip_path, raw_dir)
        raw_dir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(raw_dir)
        if raw_dataset_present(raw_dir):
            return raw_dir

    if not allow_download:
        raise FileNotFoundError(
            f"Raw competition dataset missing at {raw_dir} and AUTO_DOWNLOAD_DATASET is disabled."
        )

    logger.info("Downloading competition dataset from %s", dataset_url)
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    resp = requests.get(dataset_url, timeout=120)
    resp.raise_for_status()
    zip_path.write_bytes(resp.content)

    raw_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(raw_dir)

    if not raw_dataset_present(raw_dir):
        raise FileNotFoundError(
            f"Extracted archive at {raw_dir}, but required files are still missing."
        )
    return raw_dir
