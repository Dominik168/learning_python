"""End-to-end test: CSV soubory na disku -> realna SparkSession -> transformace -> agregace.

Spojuje referencni reseni lekci 03 (transformace), 05 (casove zony) a 06 (logging).
Na rozdil od unit testu tu nic nemockujeme: skutecne soubory, skutecny Spark.
"""

from __future__ import annotations

import io
import logging
import uuid
from collections.abc import Callable
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from types import ModuleType

import pytest
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

from tests._loader import load_module

pytestmark = [pytest.mark.integration, pytest.mark.spark]

# Hlavicky jsou schvalne "spinave" -- CleanColumnNames z nich udela snake_case.
PRAGUE_CSV = """Transaction ID,Store ID, Amount ,Sold At
T1,PRG,100.00,2026-03-29 01:30:00
T2,PRG,"50,50",2026-03-29 02:30:00
T3,PRG,,2026-03-29 03:30:00
"""

BRNO_CSV = """Transaction ID,Store ID, Amount ,Sold At
T10,BRN,20.00,2026-10-25 02:30:00
T11,BRN,abc,2026-10-25 03:30:00
T12,,5.00,2026-10-25 04:00:00
T13,BRN,30.25,2026-07-01 12:00:00
"""


@pytest.fixture(scope="module")
def transforms() -> ModuleType:
    return load_module("03_pyspark_transformations", "reseni")


@pytest.fixture(scope="module")
def timezones() -> ModuleType:
    return load_module("05_timezones", "reseni")


@pytest.fixture(scope="module")
def logs() -> ModuleType:
    return load_module("06_logging", "reseni")


@pytest.fixture
def landing_files(tmp_path: Path) -> list[str]:
    """Simuluje "landing zone" se soubory od dvou obchodu.

    Vracime seznam souboru, ne adresar: Spark na Windows bez ``winutils`` adresar nevylistuje.
    """
    prague = tmp_path / "prague.csv"
    brno = tmp_path / "brno.csv"
    prague.write_text(PRAGUE_CSV, encoding="utf-8")
    brno.write_text(BRNO_CSV, encoding="utf-8")
    return [str(prague), str(brno)]


@pytest.fixture
def log_stream() -> io.StringIO:
    return io.StringIO()


@pytest.fixture
def run_job(
    spark: SparkSession, transforms: ModuleType, timezones: ModuleType, logs: ModuleType, log_stream: io.StringIO
) -> Callable[[list[str]], DataFrame]:
    """Slozi "job" z injektovanych dilu -- tak, jak by to delal entrypoint v produkci."""
    logger = logs.configure_logger(
        logging.getLogger(f"job.{uuid.uuid4().hex}"), log_stream, fmt="%(levelname)s %(message)s"
    )
    reader = transforms.SalesReader(spark)
    pipeline = transforms.TransformationPipeline(
        [
            transforms.CleanColumnNames(),
            transforms.CastAmount(),
            transforms.DropIncompleteRows(["transaction_id", "store_id", "amount"]),
            transforms.AddIngestionMetadata("landing", clock=lambda: datetime(2026, 12, 7, 8, 0, tzinfo=UTC)),
        ]
    )

    @logs.log_execution(logger)
    def job(paths: list[str]) -> DataFrame:
        raw = reader.read_csv(paths)
        clean = pipeline.run(raw)
        return timezones.local_to_utc_column(clean, "sold_at", "Europe/Prague")

    return job


def test_end_to_end_schema(run_job: Callable[[list[str]], DataFrame], landing_files: list[str]) -> None:
    result = run_job(landing_files)
    assert result.columns == [
        "transaction_id",
        "store_id",
        "amount",
        "sold_at",
        "_source",
        "_ingested_at",
        "sold_at_utc",
    ]
    types = {field.name: field.dataType.simpleString() for field in result.schema.fields}
    assert types["amount"] == "decimal(12,2)"
    assert types["sold_at_utc"] == "timestamp"


def test_end_to_end_clean_rows_and_dst(run_job: Callable[[list[str]], DataFrame], landing_files: list[str]) -> None:
    result = run_job(landing_files)
    rows = {
        row.transaction_id: row
        for row in result.select(
            "transaction_id",
            "amount",
            "_source",
            F.date_format("sold_at_utc", "yyyy-MM-dd HH:mm:ss").alias("utc"),
        ).collect()
    }
    # T3 (prazdna castka), T11 (neplatna castka), T12 (chybi store) jsou pryc
    assert sorted(rows) == ["T1", "T10", "T13", "T2"]
    assert rows["T2"].amount == Decimal("50.50")  # desetinna carka
    assert rows["T2"].utc == "2026-03-29 01:30:00"  # DST dira -> posun dopredu
    assert rows["T10"].utc == "2026-10-25 00:30:00"  # dvojznacna hodina -> 1. vyskyt
    assert rows["T13"].utc == "2026-07-01 10:00:00"
    assert {row._source for row in rows.values()} == {"landing"}


def test_end_to_end_logging(
    run_job: Callable[[list[str]], DataFrame], landing_files: list[str], log_stream: io.StringIO
) -> None:
    run_job(landing_files)
    lines = log_stream.getvalue().splitlines()
    assert lines[0] == "INFO Starting job"
    assert lines[-1].startswith("INFO Finished job in ")


def test_end_to_end_revenue(
    transforms: ModuleType, run_job: Callable[[list[str]], DataFrame], landing_files: list[str]
) -> None:
    revenue = transforms.revenue_by_store(run_job(landing_files))
    assert [tuple(row) for row in revenue.collect()] == [
        ("BRN", Decimal("50.25"), 2),
        ("PRG", Decimal("150.50"), 2),
    ]
