from unittest.mock import MagicMock
import pytest

from config import SourceConfig
from loaders.base_loader import BaseLoader


class DummyLoader(BaseLoader):
    """Konkrétní testovací child třída - jen aby šla BaseLoader vůbec instanciovat."""
    def load_source_data(self):
        return MagicMock()


@pytest.fixture
def mock_spark():
    return MagicMock()


def test_cannot_instantiate_base_loader_directly(mock_spark):
    with pytest.raises(TypeError):
        BaseLoader(mock_spark)


def test_configure_empty_path_raises(mock_spark):
    loader = DummyLoader(mock_spark)
    with pytest.raises(ValueError):
        loader.configure(SourceConfig(source_name="a", path="", timezone="UTC"))


def test_run_before_configure_raises(mock_spark):
    loader = DummyLoader(mock_spark)
    with pytest.raises(RuntimeError):
        loader.run()


def test_validate_schema_raises_on_missing_columns(mock_spark):
    loader = DummyLoader(mock_spark)
    loader.configure(SourceConfig(source_name="a", path="/a", timezone="UTC", expected_columns=["id", "amount"]))
    df = MagicMock()
    df.columns = ["id"]  # missing 'amount'
    with pytest.raises(ValueError):
        loader.validate_schema(df)


def test_validate_schema_passes_when_columns_present(mock_spark):
    loader = DummyLoader(mock_spark)
    loader.configure(SourceConfig(source_name="a", path="/a", timezone="UTC", expected_columns=["id"]))
    df = MagicMock()
    df.columns = ["id", "amount"]
    result = loader.validate_schema(df)
    assert result is df


def test_normalize_timestamps_converts_to_utc(spark):
    from pyspark.sql import Row
    from pyspark.sql import functions as F

    loader = DummyLoader(spark)
    loader.configure(SourceConfig(source_name="a", path="/a", timezone="Europe/Prague"))

    df = spark.createDataFrame([Row(sale_time="2026-01-15 09:30:00")]).withColumn(
        "sale_time", F.to_timestamp("sale_time")
    )
    result = loader.normalize_timestamps(df, column="sale_time")
    row = result.collect()[0]
    assert str(row["sale_time"]) == "2026-01-15 08:30:00"
