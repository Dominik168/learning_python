"""Lekce 02b -- zaklady Sparku (CVICENI).

Dopis tela funkci tak, aby prosly testy::

    pytest tests/exercises/test_02b_spark_basics.py -v

Postupuj po jedne funkci. Teorie: ``theory/02b_spark_basics.html``.
Vyzkouset si veci muzes v ``hriste.py`` (python src/02b_spark_basics/hriste.py).
Do ``reseni.py`` se divej az kdyz jsi opravdu zaseknuta/zaseknuty.

Vsechny funkce dostavaji DataFrame (a nektere SparkSession) a vraci NOVY DataFrame --
puvodni se nikdy nemeni (DataFrame je nemenny).
"""

from __future__ import annotations

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F  # noqa: F401 - bude se hodit


def paid_orders(df: DataFrame) -> DataFrame:
    """Nechá jen objednavky se ``status == "paid"``.

    Parameters
    ----------
    df : DataFrame
        Sloupce (mimo jine): ``order_id``, ``status``.

    Returns
    -------
    DataFrame
        Jen zaplacene radky, vsechny sloupce zachovane.
    """
    # NAPOVEDA 1: df.filter(...) (alias: df.where(...)).
    # NAPOVEDA 2: podminka na sloupec: F.col("status") == "paid".
    raise NotImplementedError("paid_orders")


def with_total(df: DataFrame) -> DataFrame:
    """Prida sloupec ``total`` = ``qty * unit_price``.

    Returns
    -------
    DataFrame
        Puvodni sloupce + ``total``. Kdyz je ``qty`` NULL, je NULL i ``total``.
    """
    # NAPOVEDA 1: df.withColumn("nazev", vyraz) vrati NOVY DataFrame s pridanym sloupcem.
    # NAPOVEDA 2: sloupce se nasobi primo: F.col("a") * F.col("b").
    raise NotImplementedError("with_total")


def select_and_rename(df: DataFrame) -> DataFrame:
    """Vybere sloupce ``order_id``, ``store`` (prejmenovany na ``shop``) a ``product`` -- v tomto poradi.

    Returns
    -------
    DataFrame
        Presne sloupce ``["order_id", "shop", "product"]``.
    """
    # NAPOVEDA 1: df.select("sloupec", F.col("jiny").alias("novy_nazev")).
    raise NotImplementedError("select_and_rename")


def fill_missing_qty(df: DataFrame) -> DataFrame:
    """Nahradi chybejici (NULL) ``qty`` jednickou. Ostatni hodnoty nemeni.

    Returns
    -------
    DataFrame
        Stejne sloupce, ve ``qty`` uz zadne NULL.
    """
    # NAPOVEDA 1: df.fillna({"qty": 1}) -- nebo F.coalesce(F.col("qty"), F.lit(1)) v withColumn.
    # NAPOVEDA 2: F.lit(1) udela ze Python hodnoty "sloupec" konstanty.
    raise NotImplementedError("fill_missing_qty")


def count_nulls(df: DataFrame, column: str) -> int:
    """Spocita radky, kde je ``column`` NULL.

    Returns
    -------
    int
        Obycejne Python cislo (ne DataFrame!).
    """
    # NAPOVEDA 1: F.col(column).isNull() je podminka -> df.filter(...).
    # NAPOVEDA 2: .count() je AKCE: spusti vypocet a vrati int. (filter sam nic nepocita -- je "lenivy".)
    raise NotImplementedError("count_nulls")


def size_label(df: DataFrame) -> DataFrame:
    """Prida sloupec ``order_size``: ``"big"`` kdyz ``total >= 100``, jinak ``"small"``.

    Returns
    -------
    DataFrame
        Puvodni sloupce + ``order_size``. Kdyz je ``total`` NULL, je ``order_size`` ``"small"``.
    """
    # NAPOVEDA 1: F.when(podminka, hodnota).otherwise(jina_hodnota) je Sparkovy if/else.
    # NAPOVEDA 2: porovnani NULL vyjde NULL (ne True) -> spadne do otherwise.
    raise NotImplementedError("size_label")


def top_products(df: DataFrame, n: int) -> DataFrame:
    """Vrati ``n`` produktu s nejvetsi trzbou.

    Parameters
    ----------
    df : DataFrame
        Sloupce ``product`` a ``total`` (jeden radek = jedna objednavka).
    n : int
        Kolik produktu vratit.

    Returns
    -------
    DataFrame
        Sloupce ``product`` a ``revenue`` (soucet ``total``), sestupne podle ``revenue``, nejvyse ``n`` radku.
    """
    # NAPOVEDA 1: df.groupBy("product").agg(F.sum("total").alias("revenue")).
    # NAPOVEDA 2: razeni: .orderBy(F.col("revenue").desc()), omezeni: .limit(n).
    raise NotImplementedError("top_products")


def add_store_names(sales: DataFrame, stores: DataFrame) -> DataFrame:
    """K prodejum prida nazev prodejny.

    Parameters
    ----------
    sales : DataFrame
        Sloupec ``store`` (kod prodejny).
    stores : DataFrame
        Sloupce ``store`` (kod) a ``store_name``.

    Returns
    -------
    DataFrame
        Vsechny radky ``sales`` (i s neznamym kodem prodejny -- ty maji ``store_name`` NULL) + ``store_name``.
    """
    # NAPOVEDA 1: sales.join(stores, on="store", how="left").
    # NAPOVEDA 2: "left" = zachovej vsechny radky leve strany, i bez shody (jako LEFT JOIN v SQL).
    raise NotImplementedError("add_store_names")


def revenue_by_store_sql(spark: SparkSession, df: DataFrame) -> DataFrame:
    """Spocita trzbu na prodejnu pomoci SQL.

    Parameters
    ----------
    spark : SparkSession
        Aktivni session.
    df : DataFrame
        Sloupce ``store`` a ``total``.

    Returns
    -------
    DataFrame
        Sloupce ``store`` a ``revenue`` (soucet ``total``).
    """
    # NAPOVEDA 1: df.createOrReplaceTempView("sales") -- od ted jde na "sales" psat SQL.
    # NAPOVEDA 2: spark.sql("SELECT store, SUM(total) AS revenue FROM sales GROUP BY store").
    raise NotImplementedError("revenue_by_store_sql")
