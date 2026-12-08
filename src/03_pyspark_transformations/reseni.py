"""Lekce 03 -- PySpark transformace jako testovatelne, injektovatelne tridy (referencni reseni).

Notebookovy styl::

    spark = SparkSession.builder.getOrCreate()      # globalni stav
    df = spark.read.csv("/mnt/raw/sales.csv")        # natvrdo cesta
    df = df.withColumn("amount", F.col("amount").cast("decimal(12,2)"))
    display(df)

Produkcni styl (tato lekce):

* ``SparkSession`` se NEVYTVARI uvnitr -- predava se do konstruktoru (dependency injection).
  V testu tak muzeme predat lokalni session nebo ``MagicMock``.
* kazda transformace je mala trida s metodou ``transform(df) -> DataFrame``
  (stejny tvar jako funkce pro ``df.transform(...)``).
* nic netiskne a nic nezobrazuje -- vraci DataFrame, ktery jde otestovat.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from datetime import UTC, datetime
from typing import TYPE_CHECKING, ClassVar, Protocol

from pyspark.sql import functions as F
from pyspark.sql.types import DecimalType

if TYPE_CHECKING:
    # Importuje se JEN pro type checker (mypy/IDE), za behu se tento blok preskoci.
    # Diky `from __future__ import annotations` jsou anotace jen stringy, takze to staci.
    from pyspark.sql import DataFrame, SparkSession


class Transformation(Protocol):
    """Rozhrani transformace: cokoliv, co ma metodu ``transform(df) -> DataFrame``.

    ``Protocol`` = strukturalni typovani (duck typing s type hinty). Trida NEMUSI
    z ``Transformation`` dedit -- staci, ze ma spravnou metodu.
    """

    def transform(self, df: DataFrame) -> DataFrame: ...


class SalesReader:
    """Cte surova data o prodejich. SparkSession je injektovana.

    Parameters
    ----------
    spark : SparkSession
        Session, pres kterou se cte. V testech lokalni session nebo ``MagicMock``.
    options : dict[str, str] | None, optional
        Volby CSV readeru; prepisuji :attr:`DEFAULT_OPTIONS`.

    Examples
    --------
    >>> reader = SalesReader(spark, {"delimiter": ";"})   # doctest: +SKIP
    >>> df = reader.read_csv("/data/sales/")              # doctest: +SKIP
    """

    DEFAULT_OPTIONS: ClassVar[dict[str, str]] = {"header": "true"}

    def __init__(self, spark: SparkSession, options: dict[str, str] | None = None) -> None:
        self._spark = spark
        # {**a, **b} = novy slovnik, klice z b prepisuji a. Vstupy se nemeni.
        self._options = {**self.DEFAULT_OPTIONS, **(options or {})}

    @property
    def options(self) -> dict[str, str]:
        """Kopie aktualnich voleb (zmena vraceneho slovniku reader neovlivni)."""
        return dict(self._options)

    def read_csv(self, path: str | list[str]) -> DataFrame:
        """Nacte CSV: ``spark.read.options(**options).csv(path)``.

        Parameters
        ----------
        path : str | list[str]
            Soubor, adresar, nebo seznam souboru. (Lokalne na Windows bez ``winutils``
            Spark neumi vylistovat adresar -- predavej seznam souboru.)

        Returns
        -------
        DataFrame
            Vsechny sloupce jako string (schema se neinferuje).
        """
        return self._spark.read.options(**self._options).csv(path)


class CleanColumnNames:
    """Normalizuje nazvy sloupcu na ``snake_case`` (``"Amount (CZK)"`` -> ``"amount_czk"``)."""

    @staticmethod
    def normalize_name(name: str) -> str:
        """Prevede jeden nazev: mala pismena, ne-alfanumericke znaky -> ``_``, bez ``_`` na krajich.

        Examples
        --------
        >>> CleanColumnNames.normalize_name(" Transaction ID ")
        'transaction_id'
        """
        # Ciste Pythonova logika -> jde testovat bez Sparku (rychle).
        return re.sub(r"[^a-z0-9]+", "_", name.strip().lower()).strip("_")

    def transform(self, df: DataFrame) -> DataFrame:
        """Prejmenuje vsechny sloupce DataFrame najednou (``toDF``)."""
        return df.toDF(*[self.normalize_name(column) for column in df.columns])


class CastAmount:
    """Pretypuje textovou castku na ``decimal`` -- s desetinnou carkou a prazdnymi hodnotami.

    Neplatne hodnoty (``""``, ``"abc"``) se stanou ``NULL`` misto padu jobu
    (``try_cast``; v Spark 4 je ANSI mod zapnuty a obycejny ``cast`` by spadl).

    Parameters
    ----------
    column : str, optional
        Sloupec s castkou. Default ``"amount"``.
    precision : int, optional
        Celkovy pocet cislic. Default 12.
    scale : int, optional
        Pocet desetinnych mist. Default 2.
    """

    def __init__(self, column: str = "amount", precision: int = 12, scale: int = 2) -> None:
        self._column = column
        self._type = DecimalType(precision, scale)

    def transform(self, df: DataFrame) -> DataFrame:
        """Vrati DataFrame, kde je ``column`` typu ``decimal(precision, scale)``."""
        cleaned = F.trim(F.regexp_replace(F.col(self._column), ",", "."))
        return df.withColumn(self._column, cleaned.try_cast(self._type))


class DropIncompleteRows:
    """Zahodi radky, ktere maji ``NULL`` v nekterem z povinnych sloupcu.

    Parameters
    ----------
    required_columns : list[str]
        Povinne sloupce; nesmi byt prazdny seznam.

    Raises
    ------
    ValueError
        Pro prazdny ``required_columns``.
    """

    def __init__(self, required_columns: list[str]) -> None:
        if not required_columns:
            raise ValueError("required_columns must not be empty")
        self._required_columns = list(required_columns)

    def transform(self, df: DataFrame) -> DataFrame:
        """``df.dropna(how="any", subset=required_columns)``."""
        return df.dropna(how="any", subset=self._required_columns)


def _utc_now() -> datetime:
    return datetime.now(UTC)


class AddIngestionMetadata:
    """Prida technicke sloupce ``_source`` (string) a ``_ingested_at`` (timestamp).

    Cas se bere z INJEKTOVANYCH hodin ``clock`` -- v testu predame funkci, ktera
    vraci pevny cas, a vysledek je deterministicky (zadne ``datetime.now()`` natvrdo).

    Parameters
    ----------
    source_name : str
        Hodnota sloupce ``_source``.
    clock : Callable[[], datetime], optional
        Funkce vracejici aktualni (timezone-aware) cas. Default ``datetime.now(UTC)``.
    """

    def __init__(self, source_name: str, clock: Callable[[], datetime] = _utc_now) -> None:
        self._source_name = source_name
        self._clock = clock

    def transform(self, df: DataFrame) -> DataFrame:
        """Prida ``_source`` a ``_ingested_at``. Hodiny se zavolaji presne jednou."""
        ingested_at = self._clock()
        return df.withColumn("_source", F.lit(self._source_name)).withColumn(
            "_ingested_at", F.lit(ingested_at).cast("timestamp")
        )


class TransformationPipeline:
    """Aplikuje transformace postupne, v zadanem poradi.

    Parameters
    ----------
    steps : list[Transformation]
        Kroky; kazdy ma metodu ``transform(df) -> DataFrame``.
    """

    def __init__(self, steps: list[Transformation]) -> None:
        self._steps = list(steps)

    def run(self, df: DataFrame) -> DataFrame:
        """Vystup kroku N je vstupem kroku N+1. Prazdna pipeline vrati vstup beze zmeny."""
        for step in self._steps:
            df = step.transform(df)
        return df


def revenue_by_store(df: DataFrame) -> DataFrame:
    """Trzby po obchodech.

    Parameters
    ----------
    df : DataFrame
        Sloupce alespon ``store_id`` a ``amount`` (decimal).

    Returns
    -------
    DataFrame
        Sloupce ``store_id``, ``revenue`` (soucet ``amount``), ``transactions`` (pocet radku),
        serazeno podle ``store_id``.
    """
    return (
        df.groupBy("store_id")
        .agg(F.sum("amount").alias("revenue"), F.count(F.lit(1)).alias("transactions"))
        .orderBy("store_id")
    )
