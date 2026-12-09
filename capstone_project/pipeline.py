"""
pipeline.py — orchestrace: spusť víc loaderů, spoj výsledky, agreguj.

TVŮJ ÚKOL
---------
Doplň `run_pipeline()` a `aggregate_sales_by_product()`.

Testy: `pytest tests/test_pipeline.py -v`

Tohle je poslední krok — spojuje `CsvLoader` (co jsi napsal/a v
`loaders/csv_loader.py`) do jedné funkce, co zpracuje VŠECHNY nakonfigurované
zdroje najednou a vrátí jeden kombinovaný DataFrame. Je to obdoba
`ingestion.py` / `run_ingestion()` z hlavního finance projektu — config-driven,
projde seznam zdrojů, sesbírá výsledky.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from config import SourceConfig
from loaders.csv_loader import CsvLoader

if TYPE_CHECKING:  # pragma: no cover
    from pyspark.sql import DataFrame, SparkSession


def run_pipeline(spark: "SparkSession", configs: list[SourceConfig]) -> "DataFrame":
    """Spustí CsvLoader pro každý config, spojí výsledky do jednoho DataFrame.

    Parameters
    ----------
    spark : SparkSession
        Aktivní Spark session.
    configs : list[SourceConfig]
        Seznam konfigurací zdrojů ke zpracování.

    Returns
    -------
    DataFrame
        Všechny zdroje spojené dohromady (`unionByName`), plus nový sloupec
        `ingested_at` s aktuálním časem zpracování.

    Nápověda — krok za krokem
    --------------------------
    1. Pro KAŽDÝ `cfg` v `configs`: vytvoř `CsvLoader(spark)`, zavolej
       `.configure(cfg)`, pak `.run()` — výsledný DataFrame si ulož do
       seznamu (`dfs.append(...)`).
    2. Spoj všechny DataFrame ze seznamu dohromady přes `.unionByName(...)`
       (postupně, jeden na druhý — `combined = combined.unionByName(next_df)`).
       Proč `unionByName`, ne obyčejné `.union()`: `unionByName` spojuje
       podle JMEN sloupců, ne podle POZICE — bezpečnější, kdyby se sloupce
       někdy prohodily pořadím.
    3. Přidej sloupec `ingested_at`: `combined.withColumn("ingested_at", F.current_timestamp())`
       (import `from pyspark.sql import functions as F`).
    4. Vrať výsledek.
    """
    # TODO: doplň implementaci podle kroků výše
    raise NotImplementedError


def aggregate_sales_by_product(df: "DataFrame") -> "DataFrame":
    """Sečte `amount` a spočítá počet transakcí za každý `product`.

    Parameters
    ----------
    df : DataFrame
        Kombinovaný DataFrame (výstup `run_pipeline`).

    Returns
    -------
    DataFrame
        Sloupce: `product`, `total_amount`, `num_transactions`.

    Nápověda
    --------
    Stejný vzor jako `aggregate_quantity_by_status()` v
    `03_pyspark_transformations` — `groupBy("product").agg(...)`
    s `F.sum("amount").alias("total_amount")` a `F.count("*").alias("num_transactions")`.
    """
    # TODO: doplň implementaci
    raise NotImplementedError
