"""Testy lekce 04 -- dedicnost, ABC, Template Method + ukazky mockovani."""

from __future__ import annotations

import inspect
from pathlib import Path
from types import ModuleType
from unittest.mock import MagicMock, call, patch

import pytest

from tests._loader import load_module


@pytest.fixture(scope="module")
def m() -> ModuleType:
    return load_module("04_inheritance_abc", "reseni")


@pytest.fixture
def records() -> list[dict[str, object]]:
    return [
        {"transaction_id": "T1", "amount": "10.00"},
        {"transaction_id": "T2", "amount": ""},  # prazdna castka -> vyradit
        {"transaction_id": None, "amount": "5.00"},  # chybi id -> vyradit
        {"transaction_id": "T4", "amount": "   "},  # jen mezery -> vyradit
        {"amount": "1.00"},  # chybi klic -> vyradit
        {"transaction_id": "T6", "amount": "7.50"},
    ]


# --- ABC / abstractmethod ---------------------------------------------------


def test_base_extractor_cannot_be_instantiated(m: ModuleType) -> None:
    with pytest.raises(TypeError):
        m.BaseExtractor("x")


def test_extract_is_abstract(m: ModuleType) -> None:
    assert inspect.isabstract(m.BaseExtractor)
    assert m.BaseExtractor.__abstractmethods__ == frozenset({"extract"})


def test_subclass_without_extract_cannot_be_instantiated(m: ModuleType) -> None:
    class Incomplete(m.BaseExtractor):
        pass

    with pytest.raises(TypeError):
        Incomplete("x")


def test_minimal_subclass_works(m: ModuleType) -> None:
    class Minimal(m.BaseExtractor):
        def extract(self) -> list[dict[str, object]]:
            return [{"a": 1}]

    assert Minimal("demo").run() == [{"a": 1, "_source": "demo"}]


def test_base_init_validates_source_name(m: ModuleType) -> None:
    class Minimal(m.BaseExtractor):
        def extract(self) -> list[dict[str, object]]:
            return []

    with pytest.raises(ValueError):
        Minimal("")


def test_source_name_is_read_only(m: ModuleType) -> None:
    extractor = m.InMemoryExtractor("mem", [])
    assert extractor.source_name == "mem"
    with pytest.raises(AttributeError):
        extractor.source_name = "other"


# --- hooky predka -----------------------------------------------------------


def test_default_validate_uses_required_fields(m: ModuleType, records: list[dict[str, object]]) -> None:
    extractor = m.InMemoryExtractor("mem", [])
    valid = extractor.validate(records)
    assert [r["transaction_id"] for r in valid] == ["T1", "T6"]


def test_validate_with_no_required_fields_keeps_everything(m: ModuleType) -> None:
    class NoRules(m.BaseExtractor):
        def extract(self) -> list[dict[str, object]]:
            return []

    data = [{"x": None}, {}]
    assert NoRules("n").validate(data) == data


def test_default_transform_returns_new_list(m: ModuleType) -> None:
    extractor = m.InMemoryExtractor("mem", [])
    data = [{"a": 1}]
    result = extractor.transform(data)
    assert result == data
    assert result is not data


# --- Template Method --------------------------------------------------------


def test_run_calls_steps_in_order_and_passes_data(m: ModuleType) -> None:
    extractor = m.InMemoryExtractor("mem", [])
    manager = MagicMock()
    extractor.extract = manager.extract  # nahradime metody INSTANCE mocky
    extractor.validate = manager.validate
    extractor.transform = manager.transform
    manager.extract.return_value = ["raw"]
    manager.validate.return_value = ["valid"]
    manager.transform.return_value = [{"id": 1}]

    result = extractor.run()

    assert manager.mock_calls == [
        call.extract(),
        call.validate(["raw"]),
        call.transform(["valid"]),
    ]
    assert result == [{"id": 1, "_source": "mem"}]


def test_run_is_not_overridden_by_subclasses(m: ModuleType) -> None:
    for subclass in (m.InMemoryExtractor, m.CsvFileExtractor, m.NormalizingCsvExtractor):
        assert subclass.run is m.BaseExtractor.run


def test_run_end_to_end_in_memory(m: ModuleType, records: list[dict[str, object]]) -> None:
    result = m.InMemoryExtractor("mem", records).run()
    assert result == [
        {"transaction_id": "T1", "amount": "10.00", "_source": "mem"},
        {"transaction_id": "T6", "amount": "7.50", "_source": "mem"},
    ]


# --- InMemoryExtractor ------------------------------------------------------


def test_in_memory_extractor_is_base_extractor(m: ModuleType) -> None:
    assert issubclass(m.InMemoryExtractor, m.BaseExtractor)
    assert m.InMemoryExtractor.required_fields == ("transaction_id", "amount")
    assert m.BaseExtractor.required_fields == ()


def test_in_memory_extractor_calls_super_init(m: ModuleType) -> None:
    with pytest.raises(ValueError):
        m.InMemoryExtractor("", [])


def test_in_memory_extractor_is_isolated_from_input(m: ModuleType) -> None:
    data = [{"transaction_id": "T1", "amount": "1"}]
    extractor = m.InMemoryExtractor("mem", data)
    data[0]["amount"] = "999"
    data.append({"transaction_id": "T2", "amount": "2"})
    assert extractor.extract() == [{"transaction_id": "T1", "amount": "1"}]


def test_in_memory_extract_returns_copies(m: ModuleType) -> None:
    extractor = m.InMemoryExtractor("mem", [{"transaction_id": "T1", "amount": "1"}])
    first = extractor.extract()
    first[0]["amount"] = "changed"
    assert extractor.extract()[0]["amount"] == "1"


# --- CsvFileExtractor -------------------------------------------------------


@pytest.fixture
def csv_file(tmp_path: Path) -> Path:
    path = tmp_path / "sales.csv"
    path.write_text(
        "transaction_id,store_id,amount\nT1, PRG ,10.00\nT2,BRN,\nT3,brn,  5.50\n",
        encoding="utf-8",
    )
    return path


def test_csv_extractor_extract(m: ModuleType, csv_file: Path) -> None:
    rows = m.CsvFileExtractor("csv", csv_file).extract()
    assert rows[0] == {"transaction_id": "T1", "store_id": " PRG ", "amount": "10.00"}
    assert len(rows) == 3


def test_csv_extractor_accepts_str_path_and_delimiter(m: ModuleType, tmp_path: Path) -> None:
    path = tmp_path / "semi.csv"
    path.write_text("transaction_id;store_id;amount\nT1;PRG;1\n", encoding="utf-8")
    assert m.CsvFileExtractor("csv", str(path), delimiter=";").extract() == [
        {"transaction_id": "T1", "store_id": "PRG", "amount": "1"}
    ]


def test_csv_extractor_missing_file(m: ModuleType, tmp_path: Path) -> None:
    extractor = m.CsvFileExtractor("csv", tmp_path / "missing.csv")  # konstruktor soubor necte
    with pytest.raises(m.ExtractionError):
        extractor.extract()


def test_csv_extractor_run(m: ModuleType, csv_file: Path) -> None:
    result = m.CsvFileExtractor("csv", csv_file).run()
    assert [r["transaction_id"] for r in result] == ["T1", "T3"]
    assert m.CsvFileExtractor.required_fields == ("transaction_id", "store_id", "amount")


# --- NormalizingCsvExtractor ------------------------------------------------


def test_normalizing_extractor_inherits_everything_but_transform(m: ModuleType) -> None:
    own_methods = set(vars(m.NormalizingCsvExtractor)) & {"__init__", "extract", "validate", "transform", "run"}
    assert own_methods == {"transform"}
    assert m.NormalizingCsvExtractor.__mro__[1] is m.CsvFileExtractor


def test_normalizing_extractor_run(m: ModuleType, csv_file: Path) -> None:
    result = m.NormalizingCsvExtractor("norm", csv_file).run()
    assert result == [
        {"transaction_id": "T1", "store_id": "prg", "amount": "10.00", "_source": "norm"},
        {"transaction_id": "T3", "store_id": "brn", "amount": "5.50", "_source": "norm"},
    ]


def test_normalizing_extractor_calls_super_transform(m: ModuleType, csv_file: Path) -> None:
    # patch.object docasne nahradi BaseExtractor.transform spionem, ktery vola puvodni logiku
    original = m.BaseExtractor.transform
    with patch.object(m.BaseExtractor, "transform", autospec=True, side_effect=original) as spy:
        m.NormalizingCsvExtractor("norm", csv_file).run()
    spy.assert_called_once()


# --- run_all + MagicMock(spec=...) -----------------------------------------


def _fake_extractor(m: ModuleType, name: str, n_records: int) -> MagicMock:
    fake = MagicMock(spec=m.BaseExtractor)  # spec = mock ma jen atributy skutecne tridy
    fake.source_name = name
    fake.run.return_value = [{}] * n_records
    return fake


def test_spec_mock_rejects_unknown_attributes(m: ModuleType) -> None:
    fake = _fake_extractor(m, "a", 0)
    with pytest.raises(AttributeError):
        fake.load_everything()  # preklep v nazvu metody by bez spec nikdo neodhalil


def test_run_all_counts_records_per_source(m: ModuleType) -> None:
    a = _fake_extractor(m, "prague", 3)
    b = _fake_extractor(m, "brno", 1)
    assert m.run_all([a, b]) == {"prague": 3, "brno": 1}
    a.run.assert_called_once_with()
    b.run.assert_called_once_with()


def test_run_all_with_real_extractors(m: ModuleType, csv_file: Path, records: list[dict[str, object]]) -> None:
    result = m.run_all([m.InMemoryExtractor("mem", records), m.CsvFileExtractor("csv", csv_file)])
    assert result == {"mem": 2, "csv": 2}


def test_run_all_rejects_duplicate_names(m: ModuleType) -> None:
    with pytest.raises(ValueError):
        m.run_all([_fake_extractor(m, "x", 1), _fake_extractor(m, "x", 2)])


def test_run_all_accepts_generator(m: ModuleType) -> None:
    assert m.run_all(_fake_extractor(m, f"s{i}", i) for i in range(3)) == {"s0": 0, "s1": 1, "s2": 2}
