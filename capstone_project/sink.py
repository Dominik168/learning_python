"""
sink.py — zápis a čtení tabulky v PostgreSQL přes Spark JDBC.

TVŮJ ÚKOL
---------
Doplň `write_table()` a `read_table()`.

Testy: `pytest tests/test_sink.py -v` (potřebují běžící PostgreSQL, viz README, sekce Databáze;
bez proměnných PG_* se přeskočí).

Proč: CSV je jen vstup. Reálná pipeline výsledek ukládá do databáze (nebo Delta tabulky),
odkud ho čte reporting. Princip je stejný jako `df.write.saveAsTable(...)` ve Sparku.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from config import JdbcConfig

if TYPE_CHECKING:  # pragma: no cover
    from pyspark.sql import DataFrame, SparkSession

PG_DRIVER = "org.postgresql.Driver"
# Spark si JDBC driver stáhne při startu session: .config("spark.jars.packages", PG_DRIVER_PACKAGE)
PG_DRIVER_PACKAGE = "org.postgresql:postgresql:42.7.4"


def write_table(df: "DataFrame", jdbc: JdbcConfig, table: str, mode: str = "append") -> None:
    """Zapíše DataFrame do tabulky v PostgreSQL.

    Parameters
    ----------
    df : DataFrame
        Data k zápisu.
    jdbc : JdbcConfig
        Připojení k databázi.
    table : str
        Název cílové tabulky (vytvoří se, pokud neexistuje).
    mode : str
        Spark save mode: "append" (přidá řádky), "overwrite" (nahradí obsah), "error", "ignore".

    Nápověda
    --------
    `df.write.format("jdbc")` + `.options(url=..., dbtable=..., user=..., password=..., driver=PG_DRIVER)`
    + `.mode(mode)` + `.save()`. URL, uživatele a heslo bereš z `jdbc`.
    """
    # TODO: doplň implementaci
    raise NotImplementedError


def read_table(spark: "SparkSession", jdbc: JdbcConfig, table: str) -> "DataFrame":
    """Načte tabulku z PostgreSQL jako DataFrame.

    Nápověda
    --------
    Stejné options jako při zápisu, ale `spark.read.format("jdbc")....load()`.
    """
    # TODO: doplň implementaci
    raise NotImplementedError
