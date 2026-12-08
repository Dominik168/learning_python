"""Lekce 05 -- casove zony: naive vs aware datetime, DST (CVICENI).

Dopis tela tak, aby prosly testy::

    pytest tests/exercises/test_05_timezones.py -v

Teorie (prectete si ji PRED zacatkem -- je tu hodne zrad): ``theory/05_timezones.html``.
"""

from __future__ import annotations

from datetime import UTC, datetime  # noqa: F401
from typing import TYPE_CHECKING
from zoneinfo import ZoneInfo  # noqa: F401

from pyspark.sql import functions as F  # noqa: F401

if TYPE_CHECKING:
    from pyspark.sql import DataFrame

DEFAULT_FORMAT = "%Y-%m-%d %H:%M:%S"
SPARK_FORMAT = "yyyy-MM-dd HH:mm:ss"


def is_aware(dt: datetime) -> bool:
    """Vrati ``True``, kdyz ``dt`` nese informaci o casove zone (``utcoffset()`` neni ``None``)."""
    # NAPOVEDA: dt.tzinfo a dt.utcoffset()
    raise NotImplementedError("is_aware")


def make_aware(dt: datetime, tz_name: str) -> datetime:
    """Prida k NAIVE datetime casovou zonu (nemeni hodiny, jen rika "tohle je cas v tz_name").

    Parameters
    ----------
    dt : datetime
        Naive datetime.
    tz_name : str
        IANA nazev zony, napr. ``"Europe/Prague"``.

    Returns
    -------
    datetime
        Aware datetime se stejnymi "hodinami na zdi".

    Raises
    ------
    ValueError
        Kdyz uz ``dt`` aware je (slo by o tichou chybu -- chteli jsme spis ``astimezone``).
    """
    # NAPOVEDA: dt.replace(tzinfo=ZoneInfo(...)) vs dt.astimezone(...) -- jaky je rozdil?
    raise NotImplementedError("make_aware")


def to_utc(dt: datetime, assume_tz: str = "UTC") -> datetime:
    """Prevede datetime na aware UTC.

    Parameters
    ----------
    dt : datetime
        Naive (bere se jako cas v ``assume_tz``) nebo aware (jen se prevede).
    assume_tz : str, optional
        Zona pro naive vstup. Default ``"UTC"``.

    Returns
    -------
    datetime
        Aware datetime s ``tzinfo=UTC``.
    """
    # NAPOVEDA: znovupouzij is_aware a make_aware; pak .astimezone(UTC)
    raise NotImplementedError("to_utc")


def parse_local_timestamp(value: str, tz_name: str, fmt: str = DEFAULT_FORMAT) -> datetime:
    """Naparsuje lokalni cas z textu (typicky z CSV) a vrati ho v UTC.

    Parameters
    ----------
    value : str
        Napr. ``"2026-07-01 12:00:00"``.
    tz_name : str
        Zona, ve ktere je cas zapsan.
    fmt : str, optional
        ``strptime`` format. Default ``"%Y-%m-%d %H:%M:%S"``.

    Returns
    -------
    datetime
        Aware datetime v UTC.

    Examples
    --------
    >>> parse_local_timestamp("2026-07-01 12:00:00", "Europe/Prague")
    datetime.datetime(2026, 7, 1, 10, 0, tzinfo=datetime.timezone.utc)
    """
    # NAPOVEDA: datetime.strptime(value, fmt) vrati NAIVE datetime.
    raise NotImplementedError("parse_local_timestamp")


def elapsed_hours(start_local: str, end_local: str, tz_name: str) -> float:
    """Skutecny pocet hodin mezi dvema lokalnimi casy (respektuje DST).

    Notes
    -----
    ZRADA: odecteni dvou aware datetime se STEJNYM tzinfo objektem pocita
    "hodiny na zdi" a DST ignoruje (vysledek by byl 24 h i pres zmenu casu).
    Spravne je nejdriv prevest oba casy na UTC.

    Examples
    --------
    >>> elapsed_hours("2026-03-29 00:00:00", "2026-03-30 00:00:00", "Europe/Prague")
    23.0
    """
    # NAPOVEDA: rozdil dvou datetime je timedelta -> .total_seconds()
    raise NotImplementedError("elapsed_hours")


def is_nonexistent_local_time(local: datetime, tz_name: str) -> bool:
    """Je naive lokalni cas v DST "dire" (napr. 2026-03-29 02:30 v Praze)?

    Trik: prevedeme na UTC a zpet. Neexistujici cas se "vrati" jako jiny cas.
    """
    # NAPOVEDA: local.replace(tzinfo=zone).astimezone(UTC).astimezone(zone) a porovnej (bez tzinfo) s local
    raise NotImplementedError("is_nonexistent_local_time")


def is_ambiguous_local_time(local: datetime, tz_name: str) -> bool:
    """Nastava naive lokalni cas dvakrat (napr. 2026-10-25 02:30 v Praze)?

    ``fold=0`` = prvni vyskyt, ``fold=1`` = druhy. Kdyz maji ruzny UTC offset, je cas dvojznacny.
    """
    # NAPOVEDA 1: local.replace(tzinfo=zone, fold=0) vs fold=1 -> porovnej .utcoffset()
    # NAPOVEDA 2: pozor, v DST dire se offsety lisi TAKY -> casy v dire vyloucit.
    raise NotImplementedError("is_ambiguous_local_time")


def local_to_utc_column(df: DataFrame, column: str, tz_name: str, output_column: str | None = None) -> DataFrame:
    """Spark verze: textovy lokalni cas -> ``timestamp`` v UTC.

    Parameters
    ----------
    df : DataFrame
        Vstup se sloupcem ``column`` ve formatu ``yyyy-MM-dd HH:mm:ss``.
    column : str
        Zdrojovy sloupec (string).
    tz_name : str
        Zona zdrojovych dat.
    output_column : str | None, optional
        Nazev vystupniho sloupce. Default ``f"{column}_utc"``.

    Returns
    -------
    DataFrame
        Puvodni sloupce + novy ``timestamp`` sloupec (UTC okamzik).

    Notes
    -----
    ``to_timestamp`` vyklada text v *session* zone; aby byl vysledek nezavisly na
    nastaveni clusteru, pocita se s ``spark.sql.session.timeZone = UTC``.
    """
    # NAPOVEDA: F.to_timestamp(F.col(column), SPARK_FORMAT) a pak F.to_utc_timestamp(..., tz_name)
    raise NotImplementedError("local_to_utc_column")
