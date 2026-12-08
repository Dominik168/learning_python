"""Testy lekce 03 -- PySpark transformace jako tridy.

Dva druhy testu:

* s ``MagicMock`` misto SparkSession -- overuji, JAK kod se session mluvi (rychle, bez JVM),
* s realnou lokalni Spark session (fixture ``make_df`` z conftest.py) -- overuji, CO transformace s daty udela.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime
from decimal import Decimal
from types import ModuleType
from unittest.mock import MagicMock, call

import pytest
from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from tests._loader import load_module


@pytest.fixture(scope="module")
def m() -> ModuleType:
    return load_module("03_pyspark_transformations", "reseni")


# --- SalesReader (MagicMock misto SparkSession) -----------------------------


def test_sales_reader_merges_default_options(m: ModuleType) -> None:
    reader = m.SalesReader(MagicMock(), {"delimiter": ";"})
    assert reader.options == {"header": "true", "delimiter": ";"}


def test_sales_reader_user_options_override_defaults(m: ModuleType) -> None:
    reader = m.SalesReader(MagicMock(), {"header": "false"})
    assert reader.options == {"header": "false"}


def test_sales_reader_without_options(m: ModuleType) -> None:
    assert m.SalesReader(MagicMock()).options == {"header": "true"}


def test_sales_reader_options_property_returns_copy(m: ModuleType) -> None:
    reader = m.SalesReader(MagicMock())
    reader.options["header"] = "false"
    assert reader.options == {"header": "true"}


def test_sales_reader_does_not_mutate_class_defaults(m: ModuleType) -> None:
    m.SalesReader(MagicMock(), {"delimiter": ";"})
    assert m.SalesReader.DEFAULT_OPTIONS == {"header": "true"}


def test_sales_reader_uses_injected_session(m: ModuleType) -> None:
    spark = MagicMock()
    reader = m.SalesReader(spark, {"delimiter": ";"})

    result = reader.read_csv("/data/sales/")

    spark.read.options.assert_called_once_with(header="true", delimiter=";")
    spark.read.options.return_value.csv.assert_called_once_with("/data/sales/")
    assert result is spark.read.options.return_value.csv.return_value


def test_sales_reader_does_not_touch_session_in_init(m: ModuleType) -> None:
    spark = MagicMock()
    m.SalesReader(spark)
    assert spark.mock_calls == []  # konstruktor jen uklada, necte


# --- CleanColumnNames -------------------------------------------------------


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (" Transaction ID ", "transaction_id"),
        ("Amount (CZK)", "amount_czk"),
        ("sold-at", "sold_at"),
        ("already_ok", "already_ok"),
        ("__Weird__Name__", "weird_name"),
    ],
)
def test_normalize_name(m: ModuleType, raw: str, expected: str) -> None:
    assert m.CleanColumnNames.normalize_name(raw) == expected


@pytest.mark.spark
def test_clean_column_names_transform(m: ModuleType, make_df: Callable[..., DataFrame]) -> None:
    df = make_df([("T1", "10")], ["Transaction ID", "Amount (CZK)"])
    result = m.CleanColumnNames().transform(df)
    assert result.columns == ["transaction_id", "amount_czk"]
    assert result.collect()[0]["transaction_id"] == "T1"


# --- CastAmount -------------------------------------------------------------


@pytest.mark.spark
def test_cast_amount(m: ModuleType, make_df: Callable[..., DataFrame]) -> None:
    df = make_df([("12.50",), (" 3,5 ",), ("",), (None,), ("abc",)], "amount string")
    result = m.CastAmount().transform(df)
    assert result.schema["amount"].dataType.simpleString() == "decimal(12,2)"
    assert [row.amount for row in result.collect()] == [Decimal("12.50"), Decimal("3.50"), None, None, None]


@pytest.mark.spark
def test_cast_amount_custom_column_and_type(m: ModuleType, make_df: Callable[..., DataFrame]) -> None:
    df = make_df([("1.239", "x")], "price string, other string")
    result = m.CastAmount(column="price", precision=10, scale=3).transform(df)
    assert result.schema["price"].dataType.simpleString() == "decimal(10,3)"
    assert result.schema["other"].dataType.simpleString() == "string"
    assert result.collect()[0].price == Decimal("1.239")


# --- DropIncompleteRows -----------------------------------------------------


def test_drop_incomplete_rows_requires_columns(m: ModuleType) -> None:
    with pytest.raises(ValueError):
        m.DropIncompleteRows([])


def test_drop_incomplete_rows_copies_input_list(m: ModuleType) -> None:
    required = ["a"]
    step = m.DropIncompleteRows(required)
    required.append("b")
    df = MagicMock()
    step.transform(df)
    df.dropna.assert_called_once_with(how="any", subset=["a"])


@pytest.mark.spark
def test_drop_incomplete_rows(m: ModuleType, make_df: Callable[..., DataFrame]) -> None:
    df = make_df(
        [("T1", "A", 1), ("T2", None, 2), (None, "B", 3), ("T4", "C", None)],
        "id string, store string, qty int",
    )
    result = m.DropIncompleteRows(["id", "store"]).transform(df)
    assert sorted(row.id for row in result.collect()) == ["T1", "T4"]


# --- AddIngestionMetadata ---------------------------------------------------


@pytest.mark.spark
def test_add_ingestion_metadata_uses_injected_clock(m: ModuleType, make_df: Callable[..., DataFrame]) -> None:
    fixed = datetime(2026, 12, 7, 10, 0, 0, tzinfo=UTC)
    clock = MagicMock(return_value=fixed)
    df = make_df([("T1",), ("T2",)], "id string")

    result = m.AddIngestionMetadata("prague", clock=clock).transform(df)

    clock.assert_called_once_with()
    assert result.columns == ["id", "_source", "_ingested_at"]
    assert result.schema["_ingested_at"].dataType.simpleString() == "timestamp"
    rows = result.select("_source", F.date_format("_ingested_at", "yyyy-MM-dd HH:mm:ss").alias("ts")).collect()
    assert {(row._source, row.ts) for row in rows} == {("prague", "2026-12-07 10:00:00")}


def test_add_ingestion_metadata_default_clock_is_aware_utc(m: ModuleType) -> None:
    now = m._utc_now()
    assert now.tzinfo is not None
    assert now.utcoffset().total_seconds() == 0


# --- TransformationPipeline (MagicMock kroky) -------------------------------


def test_pipeline_runs_steps_in_order_and_chains_outputs(m: ModuleType) -> None:
    manager = MagicMock()  # rodic -> zaznamenava poradi volani vsech "deti"
    first, second, third = manager.first, manager.second, manager.third
    df0 = MagicMock(name="df0")

    result = m.TransformationPipeline([first, second, third]).run(df0)

    assert manager.mock_calls == [
        call.first.transform(df0),
        call.second.transform(first.transform.return_value),
        call.third.transform(second.transform.return_value),
    ]
    assert result is third.transform.return_value


def test_empty_pipeline_returns_input(m: ModuleType) -> None:
    df = MagicMock()
    assert m.TransformationPipeline([]).run(df) is df


def test_pipeline_copies_steps(m: ModuleType) -> None:
    steps = [MagicMock()]
    pipeline = m.TransformationPipeline(steps)
    steps.append(MagicMock())
    df = MagicMock()
    pipeline.run(df)
    steps[1].transform.assert_not_called()


# --- revenue_by_store -------------------------------------------------------


@pytest.mark.spark
def test_revenue_by_store(m: ModuleType, make_df: Callable[..., DataFrame]) -> None:
    df = make_df(
        [("PRG", Decimal("10.00")), ("BRN", Decimal("5.50")), ("PRG", Decimal("2.25"))],
        "store_id string, amount decimal(12,2)",
    )
    result = m.revenue_by_store(df)
    assert result.columns == ["store_id", "revenue", "transactions"]
    assert [tuple(row) for row in result.collect()] == [
        ("BRN", Decimal("5.50"), 1),
        ("PRG", Decimal("12.25"), 2),
    ]
