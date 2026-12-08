"""Lekce 05 -- casove zony: naive vs aware datetime, DST (referencni reseni).

Klicove pojmy
-------------
* **naive** ``datetime`` = bez ``tzinfo``. "2026-03-29 02:30" -- ale KDE? Nevime.
* **aware** ``datetime`` = s ``tzinfo`` (napr. ``ZoneInfo("Europe/Prague")``) -> jednoznacny okamzik.
* **DST** (letni cas) v Evrope 2026:
  - 29. 3. 2026 v 02:00 se hodiny posunou na 03:00 -> 02:30 lokalne NEEXISTUJE (gap),
  - 25. 10. 2026 v 03:00 se vrati na 02:00 -> 02:30 lokalne nastane DVAKRAT (fold).
* Pravidlo z produkce: ukladej v UTC, prevadej na lokalni cas az pri zobrazeni.

Spark: ``to_utc_timestamp(ts, "Europe/Prague")`` bere lokalni cas a vrati UTC.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING
from zoneinfo import ZoneInfo

from pyspark.sql import functions as F

if TYPE_CHECKING:
    from pyspark.sql import DataFrame

DEFAULT_FORMAT = "%Y-%m-%d %H:%M:%S"
SPARK_FORMAT = "yyyy-MM-dd HH:mm:ss"  # Spark pouziva Java datetime patterny, ne Python %-kody


def is_aware(dt: datetime) -> bool:
    """Vrati ``True``, kdyz ``dt`` nese informaci o casove zone (``utcoffset()`` neni ``None``)."""
    # Samotne `dt.tzinfo is not None` nestaci -- tzinfo muze existovat a vracet None offset.
    return dt.tzinfo is not None and dt.utcoffset() is not None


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
    if is_aware(dt):
        raise ValueError("datetime is already timezone-aware")
    return dt.replace(tzinfo=ZoneInfo(tz_name))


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
    if not is_aware(dt):
        dt = make_aware(dt, assume_tz)
    return dt.astimezone(UTC)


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
    naive = datetime.strptime(value, fmt)
    return to_utc(naive, assume_tz=tz_name)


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
    start = parse_local_timestamp(start_local, tz_name)
    end = parse_local_timestamp(end_local, tz_name)
    return (end - start).total_seconds() / 3600


def is_nonexistent_local_time(local: datetime, tz_name: str) -> bool:
    """Je naive lokalni cas v DST "dire" (napr. 2026-03-29 02:30 v Praze)?

    Trik: prevedeme na UTC a zpet. Neexistujici cas se "vrati" jako jiny cas.
    """
    zone = ZoneInfo(tz_name)
    round_trip = local.replace(tzinfo=zone).astimezone(UTC).astimezone(zone)
    return round_trip.replace(tzinfo=None) != local


def is_ambiguous_local_time(local: datetime, tz_name: str) -> bool:
    """Nastava naive lokalni cas dvakrat (napr. 2026-10-25 02:30 v Praze)?

    ``fold=0`` = prvni vyskyt, ``fold=1`` = druhy. Kdyz maji ruzny UTC offset, je cas dvojznacny.
    """
    zone = ZoneInfo(tz_name)
    first = local.replace(tzinfo=zone, fold=0)
    second = local.replace(tzinfo=zone, fold=1)
    return first.utcoffset() != second.utcoffset() and not is_nonexistent_local_time(local, tz_name)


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
    target = output_column or f"{column}_utc"
    local_ts = F.to_timestamp(F.col(column), SPARK_FORMAT)
    return df.withColumn(target, F.to_utc_timestamp(local_ts, tz_name))
