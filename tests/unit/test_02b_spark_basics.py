"""Testy lekce 02b -- zaklady Sparku.

Vsechny testy pouzivaji male DataFrame z fixture ``make_df`` (lokalni Spark, viz ``conftest.py``).
Stejne testy bezi i proti ``cviceni.py`` (``tests/exercises/test_02b_spark_basics.py``).
"""

from __future__ import annotations

from collections.abc import Callable
from decimal import Decimal
from types import ModuleType

import pytest
from pyspark.sql import DataFrame

from tests._loader import load_module

pytestmark = pytest.mark.spark

SALES_SCHEMA = "order_id string, store string, product string, qty int, unit_price decimal(10,2), status string"


@pytest.fixture(scope="module")
def m() -> ModuleType:
    return load_module("02b_spark_basics", "reseni")


@pytest.fixture
def sales(make_df: Callable[..., DataFrame]) -> DataFrame:
    rows = [
        ("o1", "PRG", "Coffee", 2, Decimal("3.50"), "paid"),
        ("o2", "PRG", "Tea", 1, Decimal("2.00"), "cancelled"),
        ("o3", "BRN", "Coffee", None, Decimal("3.50"), "paid"),
        ("o4", "BRN", "Cake", 4, Decimal("30.00"), "paid"),
    ]
    return make_df(rows, SALES_SCHEMA)


# --- paid_orders ------------------------------------------------------------


def test_paid_orders_keeps_only_paid(m: ModuleType, sales: DataFrame) -> None:
    result = m.paid_orders(sales)

    assert sorted(r["order_id"] for r in result.collect()) == ["o1", "o3", "o4"]


def test_paid_orders_keeps_all_columns(m: ModuleType, sales: DataFrame) -> None:
    assert m.paid_orders(sales).columns == sales.columns


# --- with_total -------------------------------------------------------------


def test_with_total_multiplies_qty_and_price(m: ModuleType, sales: DataFrame) -> None:
    totals = {r["order_id"]: r["total"] for r in m.with_total(sales).collect()}

    assert totals["o1"] == Decimal("7.00")
    assert totals["o4"] == Decimal("120.00")


def test_with_total_is_null_when_qty_is_null(m: ModuleType, sales: DataFrame) -> None:
    totals = {r["order_id"]: r["total"] for r in m.with_total(sales).collect()}

    assert totals["o3"] is None


def test_with_total_does_not_change_input(m: ModuleType, sales: DataFrame) -> None:
    m.with_total(sales)

    assert "total" not in sales.columns


# --- select_and_rename ------------------------------------------------------


def test_select_and_rename_returns_expected_columns(m: ModuleType, sales: DataFrame) -> None:
    assert m.select_and_rename(sales).columns == ["order_id", "shop", "product"]


def test_select_and_rename_keeps_values(m: ModuleType, sales: DataFrame) -> None:
    row = m.select_and_rename(sales).filter("order_id = 'o1'").collect()[0]

    assert (row["shop"], row["product"]) == ("PRG", "Coffee")


# --- fill_missing_qty -------------------------------------------------------


def test_fill_missing_qty_replaces_null_with_one(m: ModuleType, sales: DataFrame) -> None:
    qty = {r["order_id"]: r["qty"] for r in m.fill_missing_qty(sales).collect()}

    assert qty == {"o1": 2, "o2": 1, "o3": 1, "o4": 4}


# --- count_nulls ------------------------------------------------------------


def test_count_nulls_counts_null_rows(m: ModuleType, sales: DataFrame) -> None:
    assert m.count_nulls(sales, "qty") == 1
    assert m.count_nulls(sales, "store") == 0


def test_count_nulls_returns_plain_int(m: ModuleType, sales: DataFrame) -> None:
    assert isinstance(m.count_nulls(sales, "qty"), int)


# --- size_label -------------------------------------------------------------


def test_size_label_splits_at_100(m: ModuleType, make_df: Callable[..., DataFrame]) -> None:
    df = make_df(
        [("a", Decimal("120.00")), ("b", Decimal("7.00")), ("c", Decimal("100.00")), ("d", None)],
        "order_id string, total decimal(12,2)",
    )

    labels = {r["order_id"]: r["order_size"] for r in m.size_label(df).collect()}

    assert labels == {"a": "big", "b": "small", "c": "big", "d": "small"}


# --- top_products -----------------------------------------------------------


@pytest.fixture
def product_totals(make_df: Callable[..., DataFrame]) -> DataFrame:
    rows = [
        ("Coffee", Decimal("7.00")),
        ("Coffee", Decimal("10.50")),
        ("Cake", Decimal("120.00")),
        ("Tea", Decimal("2.00")),
    ]
    return make_df(rows, "product string, total decimal(12,2)")


def test_top_products_returns_n_best_sorted(m: ModuleType, product_totals: DataFrame) -> None:
    result = m.top_products(product_totals, 2)

    assert result.columns == ["product", "revenue"]
    assert [(r["product"], r["revenue"]) for r in result.collect()] == [
        ("Cake", Decimal("120.00")),
        ("Coffee", Decimal("17.50")),
    ]


def test_top_products_with_large_n_returns_all(m: ModuleType, product_totals: DataFrame) -> None:
    assert m.top_products(product_totals, 10).count() == 3


# --- add_store_names --------------------------------------------------------


def test_add_store_names_keeps_unmatched_rows(m: ModuleType, make_df: Callable[..., DataFrame]) -> None:
    sales = make_df([("o1", "PRG"), ("o2", "BRN"), ("o3", "XXX")], "order_id string, store string")
    stores = make_df([("PRG", "Praha"), ("BRN", "Brno")], "store string, store_name string")

    result = m.add_store_names(sales, stores)

    names = {r["order_id"]: r["store_name"] for r in result.collect()}
    assert names == {"o1": "Praha", "o2": "Brno", "o3": None}


# --- revenue_by_store_sql ---------------------------------------------------


def test_revenue_by_store_sql_sums_per_store(m: ModuleType, spark, make_df: Callable[..., DataFrame]) -> None:
    df = make_df(
        [("PRG", Decimal("7.00")), ("PRG", Decimal("3.00")), ("BRN", Decimal("120.00"))],
        "store string, total decimal(12,2)",
    )

    result = m.revenue_by_store_sql(spark, df)

    assert {r["store"]: r["revenue"] for r in result.collect()} == {"PRG": Decimal("10.00"), "BRN": Decimal("120.00")}
