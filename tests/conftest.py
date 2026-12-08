"""Sdilene pytest fixtures pro vsechny testy (unit, exercises, integration)."""

from __future__ import annotations

import os
import sys
from collections.abc import Callable, Iterator, Sequence
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from pyspark.sql import DataFrame, SparkSession

    DataFrameFactory = Callable[[Sequence[tuple], str | list[str]], DataFrame]


@pytest.fixture(scope="session")
def spark() -> Iterator[SparkSession]:
    """Jedna lokalni SparkSession pro celou testovaci session.

    ``scope="session"`` = vytvori se jednou (start JVM trva nekolik sekund)
    a sdili ji vsechny testy, ktere si o fixture ``spark`` reknou.

    ``local[1,4]`` = 1 vlakno a az 4 pokusy na task (lokalni rezim jinak neopakuje nic).
    Arrow bez fallbacku: ``make_df`` pak nikdy potichu nespadne zpet na Python workery.
    """
    os.environ.setdefault("PYSPARK_PYTHON", sys.executable)
    os.environ.setdefault("PYSPARK_DRIVER_PYTHON", sys.executable)
    from pyspark.sql import SparkSession

    session = (
        SparkSession.builder.master("local[1,4]")
        .appName("learning_vigre_tests")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.sql.shuffle.partitions", "1")
        .config("spark.sql.execution.arrow.pyspark.enabled", "true")
        .config("spark.sql.execution.arrow.pyspark.fallback.enabled", "false")
        .config("spark.ui.enabled", "false")
        .config("spark.driver.bindAddress", "127.0.0.1")
        .config("spark.driver.host", "127.0.0.1")
        .getOrCreate()
    )
    session.sparkContext.setLogLevel("ERROR")
    yield session
    session.stop()


@pytest.fixture(scope="session")
def make_df(spark: SparkSession) -> DataFrameFactory:
    """Tovarna na male testovaci DataFrame: ``make_df(rows, "id string, qty int")``.

    Druhy argument je DDL schema, nebo jen seznam nazvu sloupcu (typy pak odvodi Arrow).

    Proc ne primo ``spark.createDataFrame(rows, schema)``: na Windows Spark pro data
    z Python listu spousti pro kazdy task novy ``python.exe`` (sekundy na kazdou akci
    a obcas "Python worker failed to connect back"). Cesta pandas -> Arrow -> JVM
    zadny Python worker nepotrebuje. Na Databricks/Linuxu je to jedno.
    """
    import pandas as pd
    from pyspark.sql.types import StructType

    def _make(rows: Sequence[tuple], schema: str | list[str]) -> DataFrame:
        if isinstance(schema, str):
            struct = StructType.fromDDL(schema)
            pdf = pd.DataFrame(list(rows), columns=struct.fieldNames(), dtype=object)
            return spark.createDataFrame(pdf, struct)
        return spark.createDataFrame(pd.DataFrame(list(rows), columns=schema, dtype=object))

    return _make
