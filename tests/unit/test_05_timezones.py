"""Testy lekce 05 -- casove zony a DST.

DST v Praze 2026: 29. 3. 02:00 -> 03:00 (dira), 25. 10. 03:00 -> 02:00 (dvojznacna hodina).
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime, timedelta, timezone
from types import ModuleType
from zoneinfo import ZoneInfo

import pytest
from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from tests._loader import load_module

PRAGUE = "Europe/Prague"


@pytest.fixture(scope="module")
def m() -> ModuleType:
    return load_module("05_timezones", "reseni")


# --- is_aware / make_aware --------------------------------------------------


@pytest.mark.parametrize(
    ("dt", "expected"),
    [
        (datetime(2026, 1, 1, 12, 0), False),
        (datetime(2026, 1, 1, 12, 0, tzinfo=UTC), True),
        (datetime(2026, 1, 1, 12, 0, tzinfo=ZoneInfo(PRAGUE)), True),
        (datetime(2026, 1, 1, 12, 0, tzinfo=timezone(timedelta(hours=-5))), True),
    ],
)
def test_is_aware(m: ModuleType, dt: datetime, expected: bool) -> None:
    assert m.is_aware(dt) is expected


def test_make_aware_keeps_wall_clock(m: ModuleType) -> None:
    result = m.make_aware(datetime(2026, 7, 1, 12, 0), PRAGUE)
    assert (result.hour, result.minute) == (12, 0)
    assert result.utcoffset() == timedelta(hours=2)  # letni cas


def test_make_aware_winter_offset(m: ModuleType) -> None:
    assert m.make_aware(datetime(2026, 1, 15, 12, 0), PRAGUE).utcoffset() == timedelta(hours=1)


def test_make_aware_rejects_aware_input(m: ModuleType) -> None:
    with pytest.raises(ValueError):
        m.make_aware(datetime(2026, 1, 1, tzinfo=UTC), PRAGUE)


# --- to_utc -----------------------------------------------------------------


def test_to_utc_naive_defaults_to_utc(m: ModuleType) -> None:
    assert m.to_utc(datetime(2026, 1, 1, 8, 0)) == datetime(2026, 1, 1, 8, 0, tzinfo=UTC)


def test_to_utc_naive_with_assumed_zone(m: ModuleType) -> None:
    result = m.to_utc(datetime(2026, 7, 1, 12, 0), assume_tz=PRAGUE)
    assert result == datetime(2026, 7, 1, 10, 0, tzinfo=UTC)
    assert result.tzinfo == UTC


def test_to_utc_aware_ignores_assumed_zone(m: ModuleType) -> None:
    ny = datetime(2026, 1, 1, 7, 0, tzinfo=ZoneInfo("America/New_York"))
    assert m.to_utc(ny, assume_tz=PRAGUE) == datetime(2026, 1, 1, 12, 0, tzinfo=UTC)


# --- parse_local_timestamp --------------------------------------------------


@pytest.mark.parametrize(
    ("local", "expected_utc"),
    [
        ("2026-01-15 12:00:00", datetime(2026, 1, 15, 11, 0, tzinfo=UTC)),  # zima +01:00
        ("2026-07-01 12:00:00", datetime(2026, 7, 1, 10, 0, tzinfo=UTC)),  # leto +02:00
        ("2026-03-29 01:30:00", datetime(2026, 3, 29, 0, 30, tzinfo=UTC)),  # tesne pred dirou
        ("2026-03-29 03:30:00", datetime(2026, 3, 29, 1, 30, tzinfo=UTC)),  # tesne po dire
        ("2026-03-29 02:30:00", datetime(2026, 3, 29, 1, 30, tzinfo=UTC)),  # V DIRE -> posun dopredu
        ("2026-10-25 02:30:00", datetime(2026, 10, 25, 0, 30, tzinfo=UTC)),  # dvojznacne -> 1. vyskyt
    ],
)
def test_parse_local_timestamp_prague(m: ModuleType, local: str, expected_utc: datetime) -> None:
    assert m.parse_local_timestamp(local, PRAGUE) == expected_utc


def test_parse_local_timestamp_custom_format(m: ModuleType) -> None:
    assert m.parse_local_timestamp("01.07.2026 12:00", PRAGUE, fmt="%d.%m.%Y %H:%M") == datetime(
        2026, 7, 1, 10, 0, tzinfo=UTC
    )


def test_parse_local_timestamp_returns_aware(m: ModuleType) -> None:
    assert m.parse_local_timestamp("2026-07-01 12:00:00", PRAGUE).utcoffset() == timedelta(0)


# --- elapsed_hours (DST zrada) ----------------------------------------------


def test_wall_clock_subtraction_trap() -> None:
    """Ukazka zrady (netestuje modul, jen Python): stejny tzinfo -> DST se ignoruje."""
    zone = ZoneInfo(PRAGUE)
    naive_diff = datetime(2026, 3, 30, tzinfo=zone) - datetime(2026, 3, 29, tzinfo=zone)
    assert naive_diff == timedelta(hours=24)  # spatne! realne uplynulo 23 h


@pytest.mark.parametrize(
    ("start", "end", "expected"),
    [
        ("2026-03-29 00:00:00", "2026-03-30 00:00:00", 23.0),  # jarni posun
        ("2026-10-25 00:00:00", "2026-10-26 00:00:00", 25.0),  # podzimni posun
        ("2026-07-01 00:00:00", "2026-07-02 00:00:00", 24.0),
        ("2026-03-29 01:00:00", "2026-03-29 04:00:00", 2.0),
    ],
)
def test_elapsed_hours(m: ModuleType, start: str, end: str, expected: float) -> None:
    assert m.elapsed_hours(start, end, PRAGUE) == pytest.approx(expected)


# --- DST dira a dvojznacnost ------------------------------------------------


@pytest.mark.parametrize(
    ("local", "nonexistent", "ambiguous"),
    [
        (datetime(2026, 3, 29, 2, 30), True, False),
        (datetime(2026, 3, 29, 1, 59), False, False),
        (datetime(2026, 3, 29, 3, 0), False, False),
        (datetime(2026, 10, 25, 2, 30), False, True),
        (datetime(2026, 10, 25, 1, 59), False, False),
        (datetime(2026, 10, 25, 3, 0), False, False),
        (datetime(2026, 7, 1, 12, 0), False, False),
    ],
)
def test_dst_edge_detection(m: ModuleType, local: datetime, nonexistent: bool, ambiguous: bool) -> None:
    assert m.is_nonexistent_local_time(local, PRAGUE) is nonexistent
    assert m.is_ambiguous_local_time(local, PRAGUE) is ambiguous


def test_utc_has_no_dst_edges(m: ModuleType) -> None:
    assert not m.is_nonexistent_local_time(datetime(2026, 3, 29, 2, 30), "UTC")
    assert not m.is_ambiguous_local_time(datetime(2026, 10, 25, 2, 30), "UTC")


# --- Spark: local_to_utc_column ---------------------------------------------


@pytest.mark.spark
def test_local_to_utc_column(m: ModuleType, make_df: Callable[..., DataFrame]) -> None:
    df = make_df(
        [
            ("A", "2026-01-15 12:00:00"),
            ("B", "2026-07-01 12:00:00"),
            ("C", "2026-03-29 02:30:00"),  # dira
            ("D", "2026-10-25 02:30:00"),  # dvojznacne
        ],
        "id string, sold_at string",
    )

    result = m.local_to_utc_column(df, "sold_at", PRAGUE)

    assert result.columns == ["id", "sold_at", "sold_at_utc"]
    assert result.schema["sold_at_utc"].dataType.simpleString() == "timestamp"
    # collect() by vratil datetime v lokalni zone POCITACE -> porovnavame text formatovany v UTC session
    rows = result.select("id", F.date_format("sold_at_utc", "yyyy-MM-dd HH:mm:ss").alias("utc")).collect()
    assert {row.id: row.utc for row in rows} == {
        "A": "2026-01-15 11:00:00",
        "B": "2026-07-01 10:00:00",
        "C": "2026-03-29 01:30:00",
        "D": "2026-10-25 00:30:00",
    }


@pytest.mark.spark
def test_local_to_utc_column_custom_output(m: ModuleType, make_df: Callable[..., DataFrame]) -> None:
    df = make_df([("2026-07-01 12:00:00",)], "ts string")
    result = m.local_to_utc_column(df, "ts", "America/New_York", output_column="ts_utc_custom")
    value = result.select(F.date_format("ts_utc_custom", "HH:mm").alias("t")).first().t
    assert value == "16:00"
