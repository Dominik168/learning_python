import pytest

from config import SourceConfig
from pipeline import run_pipeline, aggregate_sales_by_product

EXPECTED_COLUMNS = ["transaction_id", "sale_time", "amount", "product"]


@pytest.fixture
def configs(data_dir):
    return [
        SourceConfig(
            source_name="store_prague",
            path=str(data_dir / "store_prague.csv"),
            timezone="Europe/Prague",
            expected_columns=EXPECTED_COLUMNS,
        ),
        SourceConfig(
            source_name="store_berlin",
            path=str(data_dir / "store_berlin.csv"),
            timezone="Europe/Berlin",
            expected_columns=EXPECTED_COLUMNS,
        ),
    ]


def test_run_pipeline_combines_sources(spark, configs):
    df = run_pipeline(spark, configs)

    # 4 platné z Prahy + 3 platné z Berlína = 7
    assert df.count() == 7
    assert "ingested_at" in df.columns

    ingested_values = [r["ingested_at"] for r in df.collect()]
    assert all(v is not None for v in ingested_values)


def test_aggregate_sales_by_product(spark, configs):
    df = run_pipeline(spark, configs)
    agg = aggregate_sales_by_product(df)

    totals = {r["product"]: (r["total_amount"], r["num_transactions"]) for r in agg.collect()}

    assert totals["Coffee"] == pytest.approx((275.49, 4), abs=0.01)
    assert totals["Croissant"] == pytest.approx((45.00, 1), abs=0.01)
    assert totals["Pretzel"] == pytest.approx((275.50, 2), abs=0.01)
    assert "Tea" not in totals  # jediný výskyt byl neplatný řádek, měl se zahodit
