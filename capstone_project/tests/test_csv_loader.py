import pytest

from config import SourceConfig
from loaders.csv_loader import CsvLoader

EXPECTED_COLUMNS = ["transaction_id", "sale_time", "amount", "product"]


def test_load_prague_drops_invalid_row_and_converts_utc(spark, data_dir, caplog):
    import logging

    loader = CsvLoader(spark)
    loader.configure(
        SourceConfig(
            source_name="store_prague",
            path=str(data_dir / "store_prague.csv"),
            timezone="Europe/Prague",
            expected_columns=EXPECTED_COLUMNS,
        )
    )

    with caplog.at_level(logging.WARNING):
        df = loader.run()

    rows = {r["transaction_id"]: r for r in df.collect()}

    # 5 řádků ve zdroji, 1 má chybějící 'amount' -> musí zůstat 4 platné
    assert len(rows) == 4
    assert 4 not in rows  # transaction_id=4 mělo prázdné amount, muselo se zahodit

    # transaction_id=1 je zimní datum (2026-01-15 09:30 lokálně, Praha je UTC+1)
    assert str(rows[1]["sale_time"]) == "2026-01-15 08:30:00"

    # transaction_id=3 je letní datum (2026-07-15 14:00 lokálně, Praha je UTC+2)
    assert str(rows[3]["sale_time"]) == "2026-07-15 12:00:00"

    # warning o zahozeném řádku musí být v logu
    assert any("dropped" in r.message for r in caplog.records)


def test_load_berlin_all_rows_valid(spark, data_dir):
    loader = CsvLoader(spark)
    loader.configure(
        SourceConfig(
            source_name="store_berlin",
            path=str(data_dir / "store_berlin.csv"),
            timezone="Europe/Berlin",
            expected_columns=EXPECTED_COLUMNS,
        )
    )
    df = loader.run()
    assert df.count() == 3
