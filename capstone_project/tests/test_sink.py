import os
import uuid

import pytest

from config import JdbcConfig
from sink import PG_DRIVER_PACKAGE, read_table, write_table

pytestmark = pytest.mark.postgres


@pytest.fixture(scope="module")
def jdbc():
    if not os.getenv("PG_HOST"):
        pytest.skip("PostgreSQL není nakonfigurovaný (nastav PG_HOST, PG_DATABASE, PG_USER, PG_PASSWORD)")
    return JdbcConfig.from_env()


@pytest.fixture(scope="module")
def spark_jdbc(jdbc):
    pytest.importorskip("pyspark")
    from pyspark.sql import SparkSession

    session = (
        SparkSession.builder.master("local[1]")
        .appName("capstone_sink_tests")
        .config("spark.ui.enabled", "false")
        .config("spark.jars.packages", PG_DRIVER_PACKAGE)
        .getOrCreate()
    )
    yield session
    session.stop()


@pytest.fixture
def table(spark_jdbc, jdbc):
    name = f"test_sink_{uuid.uuid4().hex[:8]}"
    yield name
    jvm = spark_jdbc._sc._gateway.jvm
    conn = jvm.java.sql.DriverManager.getConnection(jdbc.url, jdbc.user, jdbc.password)
    conn.createStatement().execute(f'DROP TABLE IF EXISTS "{name}"')
    conn.close()


@pytest.fixture
def sample_df(spark_jdbc):
    return spark_jdbc.createDataFrame([("Coffee", 10.5, 2), ("Tea", 3.0, 1)], ["product", "total_amount", "num_transactions"])


def test_write_then_read_roundtrip(spark_jdbc, jdbc, table, sample_df):
    write_table(sample_df, jdbc, table)

    result = read_table(spark_jdbc, jdbc, table)

    assert sorted(r["product"] for r in result.collect()) == ["Coffee", "Tea"]
    assert result.count() == 2


def test_append_mode_adds_rows(spark_jdbc, jdbc, table, sample_df):
    write_table(sample_df, jdbc, table)
    write_table(sample_df, jdbc, table, mode="append")

    assert read_table(spark_jdbc, jdbc, table).count() == 4


def test_overwrite_mode_replaces_rows(spark_jdbc, jdbc, table, sample_df):
    write_table(sample_df, jdbc, table)
    write_table(sample_df, jdbc, table, mode="overwrite")

    assert read_table(spark_jdbc, jdbc, table).count() == 2
