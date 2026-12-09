"""Spustí celou pipeline a uloží agregaci do PostgreSQL (HOTOVO; volá to i plánovaný GitHub workflow).

Použití (z adresáře capstone_project, s nastavenými PG_* proměnnými)::

    python run_pipeline.py
"""

from __future__ import annotations

import logging
from pathlib import Path

from pyspark.sql import SparkSession

from config import JdbcConfig, SourceConfig
from pipeline import aggregate_sales_by_product, run_pipeline
from sink import PG_DRIVER_PACKAGE, write_table

DATA_DIR = Path(__file__).resolve().parent / "data"
EXPECTED_COLUMNS = ["transaction_id", "sale_time", "amount", "product"]
TARGET_TABLE = "sales_by_product"

logger = logging.getLogger(__name__)


def build_configs() -> list[SourceConfig]:
    """Konfigurace obou prodejen."""
    return [
        SourceConfig("store_prague", str(DATA_DIR / "store_prague.csv"), "Europe/Prague", EXPECTED_COLUMNS),
        SourceConfig("store_berlin", str(DATA_DIR / "store_berlin.csv"), "Europe/Berlin", EXPECTED_COLUMNS),
    ]


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    spark = (
        SparkSession.builder.master("local[1]")
        .appName("capstone_run_pipeline")
        .config("spark.ui.enabled", "false")
        .config("spark.jars.packages", PG_DRIVER_PACKAGE)
        .getOrCreate()
    )
    try:
        combined = run_pipeline(spark, build_configs())
        aggregated = aggregate_sales_by_product(combined)
        write_table(aggregated, JdbcConfig.from_env(), TARGET_TABLE, mode="overwrite")
        logger.info("Zapsáno %d produktů do tabulky %s", aggregated.count(), TARGET_TABLE)
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
