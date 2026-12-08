"""Lekce 03 -- PySpark transformace jako testovatelne, injektovatelne tridy (CVICENI).

Dopis tela tak, aby prosly testy::

    pytest tests/exercises/test_03_pyspark_transformations.py -v

Doporucene poradi: SalesReader -> CleanColumnNames -> CastAmount -> DropIncompleteRows
-> AddIngestionMetadata -> TransformationPipeline -> revenue_by_store.
Teorie: ``theory/03_pyspark_transformations.html``.
"""

from __future__ import annotations

import re  # noqa: F401
from collections.abc import Callable
from datetime import UTC, datetime
from typing import TYPE_CHECKING, ClassVar, Protocol

from pyspark.sql import functions as F  # noqa: F401
from pyspark.sql.types import DecimalType  # noqa: F401

if TYPE_CHECKING:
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
        # NAPOVEDA 1: spark si jen ULOZ (self._spark). Nevolej SparkSession.builder!
        # NAPOVEDA 2: options = DEFAULT_OPTIONS prepsane uzivatelskymi -> {**a, **b}. Pozor na None.
        raise NotImplementedError("SalesReader.__init__")

    @property
    def options(self) -> dict[str, str]:
        """Kopie aktualnich voleb (zmena vraceneho slovniku reader neovlivni)."""
        raise NotImplementedError("SalesReader.options")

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
        # NAPOVEDA: jeden radek, presne podle docstringu (test to overuje MagicMockem).
        raise NotImplementedError("SalesReader.read_csv")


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
        # NAPOVEDA 1: strip() + lower()
        # NAPOVEDA 2: re.sub(r"[^a-z0-9]+", "_", text) nahradi kazdy "shluk" nepovolenych znaku
        # NAPOVEDA 3: str.strip("_") odstrani podtrzitka na krajich
        raise NotImplementedError("CleanColumnNames.normalize_name")

    def transform(self, df: DataFrame) -> DataFrame:
        """Prejmenuje vsechny sloupce DataFrame najednou (``toDF``)."""
        # NAPOVEDA: df.columns je list[str]; df.toDF(*nove_nazvy)
        raise NotImplementedError("CleanColumnNames.transform")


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
        # NAPOVEDA: uloz nazev sloupce a cilovy typ DecimalType(precision, scale)
        raise NotImplementedError("CastAmount.__init__")

    def transform(self, df: DataFrame) -> DataFrame:
        """Vrati DataFrame, kde je ``column`` typu ``decimal(precision, scale)``."""
        # NAPOVEDA 1: F.regexp_replace(col, ",", ".") a F.trim(...)
        # NAPOVEDA 2: Column.try_cast(typ) ; df.withColumn(nazev, vyraz)
        raise NotImplementedError("CastAmount.transform")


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
        # NAPOVEDA: validuj, a uloz si KOPII seznamu (list(...)) -- proc kopii?
        raise NotImplementedError("DropIncompleteRows.__init__")

    def transform(self, df: DataFrame) -> DataFrame:
        """``df.dropna(how="any", subset=required_columns)``."""
        raise NotImplementedError("DropIncompleteRows.transform")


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
        raise NotImplementedError("AddIngestionMetadata.__init__")

    def transform(self, df: DataFrame) -> DataFrame:
        """Prida ``_source`` a ``_ingested_at``. Hodiny se zavolaji presne jednou."""
        # NAPOVEDA 1: F.lit(hodnota) vytvori konstantni sloupec.
        # NAPOVEDA 2: F.lit(datetime).cast("timestamp")
        # NAPOVEDA 3: self._clock() zavolej jednou PRED withColumn (test pocita volani).
        raise NotImplementedError("AddIngestionMetadata.transform")


class TransformationPipeline:
    """Aplikuje transformace postupne, v zadanem poradi.

    Parameters
    ----------
    steps : list[Transformation]
        Kroky; kazdy ma metodu ``transform(df) -> DataFrame``.
    """

    def __init__(self, steps: list[Transformation]) -> None:
        raise NotImplementedError("TransformationPipeline.__init__")

    def run(self, df: DataFrame) -> DataFrame:
        """Vystup kroku N je vstupem kroku N+1. Prazdna pipeline vrati vstup beze zmeny."""
        # NAPOVEDA: obycejny for cyklus, ktery prepisuje promennou df.
        raise NotImplementedError("TransformationPipeline.run")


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
    # NAPOVEDA: groupBy(...).agg(F.sum(...).alias(...), F.count(...).alias(...)).orderBy(...)
    raise NotImplementedError("revenue_by_store")
