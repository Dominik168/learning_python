"""Hriste ke Sparku: spust a koukej, co se deje (lekce 02b).

Spusteni::

    python src/02b_spark_basics/hriste.py          # vypise ukazky
    python -i src/02b_spark_basics/hriste.py       # po vypisu zustane otevreny Python, ve kterem si hraj
                                                   # (promenne: spark, sales)

Pozor: ``spark.createDataFrame(seznam)`` na Windows obcas pada ("Python worker failed to connect back").
Proto tu DataFrame stavime pres pandas (Arrow) -- viz ``make_sales``.
"""

from __future__ import annotations

import os
import sys
from decimal import Decimal

import pandas as pd
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql.types import StructType

SALES_SCHEMA = "order_id string, store string, product string, qty int, unit_price decimal(10,2), status string"


def get_spark() -> SparkSession:
    """Lokalni SparkSession (bezi jen na tvem pocitaci, zadny cluster)."""
    os.environ.setdefault("PYSPARK_PYTHON", sys.executable)
    os.environ.setdefault("PYSPARK_DRIVER_PYTHON", sys.executable)
    spark = (
        SparkSession.builder.master("local[1]")
        .appName("hriste")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.sql.execution.arrow.pyspark.enabled", "true")
        .config("spark.driver.bindAddress", "127.0.0.1")
        .config("spark.driver.host", "127.0.0.1")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def make_sales(spark: SparkSession) -> DataFrame:
    """Malinka tabulka prodeju (4 radky) -- stejna, jakou pouzivaji testy."""
    rows = [
        ("o1", "PRG", "Coffee", 2, Decimal("3.50"), "paid"),
        ("o2", "PRG", "Tea", 1, Decimal("2.00"), "cancelled"),
        ("o3", "BRN", "Coffee", None, Decimal("3.50"), "paid"),
        ("o4", "BRN", "Cake", 4, Decimal("30.00"), "paid"),
    ]
    struct = StructType.fromDDL(SALES_SCHEMA)
    pdf = pd.DataFrame(rows, columns=struct.fieldNames(), dtype=object)
    return spark.createDataFrame(pdf, struct)


if __name__ == "__main__":
    spark = get_spark()
    sales = make_sales(spark)

    print("--- show(): tabulka")
    sales.show()

    print("--- printSchema(): sloupce a typy")
    sales.printSchema()

    print("--- filter + select: jen zaplacene, jen nektere sloupce")
    sales.filter(sales.status == "paid").select("order_id", "product").show()

    print("--- count(): akce, vrati cislo:", sales.count())
