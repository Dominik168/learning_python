"""Lekce 02b -- zaklady Sparku (REFERENCNI RESENI). Dival/a ses nejdriv do ``cviceni.py``?"""

from __future__ import annotations

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F


def paid_orders(df: DataFrame) -> DataFrame:
    """Necha jen objednavky se ``status == "paid"``."""
    return df.filter(F.col("status") == "paid")


def with_total(df: DataFrame) -> DataFrame:
    """Prida sloupec ``total`` = ``qty * unit_price`` (NULL qty -> NULL total)."""
    return df.withColumn("total", F.col("qty") * F.col("unit_price"))


def select_and_rename(df: DataFrame) -> DataFrame:
    """Vybere ``order_id``, ``store`` jako ``shop`` a ``product``."""
    return df.select("order_id", F.col("store").alias("shop"), "product")


def fill_missing_qty(df: DataFrame) -> DataFrame:
    """Nahradi NULL ve ``qty`` jednickou."""
    return df.fillna({"qty": 1})


def count_nulls(df: DataFrame, column: str) -> int:
    """Spocita radky, kde je ``column`` NULL (akce -> obycejny int)."""
    return df.filter(F.col(column).isNull()).count()


def size_label(df: DataFrame) -> DataFrame:
    """Prida ``order_size``: ``"big"`` pro ``total >= 100``, jinak ``"small"``."""
    return df.withColumn("order_size", F.when(F.col("total") >= 100, "big").otherwise("small"))


def top_products(df: DataFrame, n: int) -> DataFrame:
    """Vrati ``n`` produktu s nejvetsi trzbou (``product``, ``revenue``)."""
    return df.groupBy("product").agg(F.sum("total").alias("revenue")).orderBy(F.col("revenue").desc()).limit(n)


def add_store_names(sales: DataFrame, stores: DataFrame) -> DataFrame:
    """LEFT JOIN na ``store`` -- prida ``store_name``."""
    return sales.join(stores, on="store", how="left")


def revenue_by_store_sql(spark: SparkSession, df: DataFrame) -> DataFrame:
    """Trzba na prodejnu pomoci SQL nad docasnym pohledem."""
    df.createOrReplaceTempView("sales")
    return spark.sql("SELECT store, SUM(total) AS revenue FROM sales GROUP BY store")
