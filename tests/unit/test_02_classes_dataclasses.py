"""Testy lekce 02 -- tridy, @property, @staticmethod/@classmethod, @dataclass."""

from __future__ import annotations

import dataclasses
from types import ModuleType

import pytest

from tests._loader import load_module


@pytest.fixture(scope="module")
def m() -> ModuleType:
    return load_module("02_classes_dataclasses", "reseni")


# --- TableName --------------------------------------------------------------


def test_table_name_full_name(m: ModuleType) -> None:
    table = m.TableName("main", "sales", "orders")
    assert table.full_name == "main.sales.orders"
    assert (table.catalog, table.schema, table.table) == ("main", "sales", "orders")


def test_table_name_stores_private_attributes(m: ModuleType) -> None:
    table = m.TableName("main", "sales", "orders")
    assert table._catalog == "main"
    assert table._schema == "sales"
    assert table._table == "orders"


@pytest.mark.parametrize("bad", ["Main", "1abc", "has-dash", "", "with space"])
def test_table_name_rejects_invalid_identifiers(m: ModuleType, bad: str) -> None:
    with pytest.raises(ValueError):
        m.TableName("main", bad, "orders")


@pytest.mark.parametrize(
    ("name", "expected"),
    [("orders", True), ("_tmp", True), ("t2", True), ("2t", False), ("Orders", False), ("a.b", False)],
)
def test_is_valid_identifier_is_static(m: ModuleType, name: str, expected: bool) -> None:
    # volame na TRIDE, bez instance
    assert m.TableName.is_valid_identifier(name) is expected


def test_full_name_is_read_only(m: ModuleType) -> None:
    table = m.TableName("main", "sales", "orders")
    with pytest.raises(AttributeError):
        table.full_name = "x.y.z"


def test_catalog_is_read_only(m: ModuleType) -> None:
    table = m.TableName("main", "sales", "orders")
    with pytest.raises(AttributeError):
        table.catalog = "dev"


def test_table_setter_validates(m: ModuleType) -> None:
    table = m.TableName("main", "sales", "orders")
    table.table = "orders_v2"
    assert table.full_name == "main.sales.orders_v2"
    with pytest.raises(ValueError):
        table.table = "Bad-Name"
    assert table.table == "orders_v2"


def test_full_name_is_computed_on_each_access(m: ModuleType) -> None:
    table = m.TableName("main", "sales", "orders")
    assert "full_name" not in vars(table)  # neni ulozeny v instanci
    table.table = "refunds"
    assert table.full_name == "main.sales.refunds"


def test_from_full_name(m: ModuleType) -> None:
    table = m.TableName.from_full_name("dev.bronze.raw_sales")
    assert isinstance(table, m.TableName)
    assert table.full_name == "dev.bronze.raw_sales"


@pytest.mark.parametrize("bad", ["only.two", "a.b.c.d", "noparts"])
def test_from_full_name_requires_three_parts(m: ModuleType, bad: str) -> None:
    with pytest.raises(ValueError):
        m.TableName.from_full_name(bad)


def test_from_full_name_respects_subclass(m: ModuleType) -> None:
    class BronzeTable(m.TableName):
        pass

    assert type(BronzeTable.from_full_name("dev.bronze.raw")) is BronzeTable


def test_table_name_repr(m: ModuleType) -> None:
    assert repr(m.TableName("main", "sales", "orders")) == "TableName('main.sales.orders')"


# --- ColumnSpec -------------------------------------------------------------


def test_column_spec_is_dataclass_with_defaults(m: ModuleType) -> None:
    column = m.ColumnSpec("id", "string")
    assert dataclasses.is_dataclass(column)
    assert column.nullable is True
    assert column == m.ColumnSpec(name="id", data_type="string", nullable=True)


@pytest.mark.parametrize(
    ("spec_args", "expected"),
    [
        (("id", "string", False), "id STRING NOT NULL"),
        (("amount", "decimal(12,2)", True), "amount DECIMAL(12,2)"),
    ],
)
def test_column_spec_to_ddl(m: ModuleType, spec_args: tuple[str, str, bool], expected: str) -> None:
    assert m.ColumnSpec(*spec_args).to_ddl() == expected


def test_column_spec_is_frozen_and_hashable(m: ModuleType) -> None:
    column = m.ColumnSpec("id", "string")
    with pytest.raises(dataclasses.FrozenInstanceError):
        column.name = "other"
    assert len({m.ColumnSpec("id", "string"), m.ColumnSpec("id", "string")}) == 1


# --- SourceConfig -----------------------------------------------------------


def test_source_config_defaults(m: ModuleType) -> None:
    config = m.SourceConfig(name="prague", path="/data/prague.csv")
    assert config.file_format == "csv"
    assert config.options == {}
    assert config.columns == []


def test_source_config_field_order(m: ModuleType) -> None:
    names = [f.name for f in dataclasses.fields(m.SourceConfig)]
    assert names == ["name", "path", "file_format", "options", "columns"]


def test_source_config_mutable_defaults_are_not_shared(m: ModuleType) -> None:
    first = m.SourceConfig(name="a", path="/a")
    second = m.SourceConfig(name="b", path="/b")
    first.options["header"] = "true"
    first.columns.append(m.ColumnSpec("id", "string"))
    assert second.options == {}
    assert second.columns == []


def test_source_config_normalizes_format(m: ModuleType) -> None:
    assert m.SourceConfig(name="a", path="/a", file_format="PARQUET").file_format == "parquet"


@pytest.mark.parametrize("kwargs", [{"name": "  "}, {"name": "a", "file_format": "xlsx"}])
def test_source_config_post_init_validation(m: ModuleType, kwargs: dict[str, str]) -> None:
    with pytest.raises(ValueError):
        m.SourceConfig(path="/a", **kwargs)


def test_source_config_generated_repr_and_eq(m: ModuleType) -> None:
    a = m.SourceConfig(name="a", path="/a")
    b = m.SourceConfig(name="a", path="/a")
    assert a == b
    assert a is not b
    assert repr(a).startswith("SourceConfig(name='a', path='/a', file_format='csv'")


def test_source_config_column_names(m: ModuleType) -> None:
    config = m.SourceConfig(
        name="a",
        path="/a",
        columns=[m.ColumnSpec("id", "string"), m.ColumnSpec("amount", "decimal(12,2)")],
    )
    assert config.column_names == ["id", "amount"]


def test_source_config_with_option_returns_new_instance(m: ModuleType) -> None:
    original = m.SourceConfig(name="a", path="/a", options={"header": "true"})
    updated = original.with_option("delimiter", ";")
    assert updated is not original
    assert updated.options == {"header": "true", "delimiter": ";"}
    assert original.options == {"header": "true"}


def test_source_config_from_dict(m: ModuleType) -> None:
    raw = {
        "name": "brno",
        "path": "/data/brno.json",
        "file_format": "JSON",
        "columns": [{"name": "id", "data_type": "string", "nullable": False}],
    }
    config = m.SourceConfig.from_dict(raw)
    assert config.file_format == "json"
    assert config.columns == [m.ColumnSpec("id", "string", False)]
    assert "columns" in raw  # vstup se nezmenil


def test_source_config_from_dict_unknown_key(m: ModuleType) -> None:
    with pytest.raises(TypeError):
        m.SourceConfig.from_dict({"name": "a", "path": "/a", "unknown": 1})
