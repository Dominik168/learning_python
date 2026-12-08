"""Testy lekce 06 -- logging.

Tri zpusoby, jak testovat logovani:

* ``caplog`` (pytest fixture) -- zachyti skutecne LogRecordy,
* ``MagicMock`` jako injektovany logger -- overi presne volani ``logger.warning(...)``,
* ``io.StringIO`` jako stream handleru -- overi finalni naformatovany text.
"""

from __future__ import annotations

import io
import logging
import uuid
from collections.abc import Iterator
from decimal import Decimal
from types import ModuleType
from unittest.mock import MagicMock, call

import pytest

from tests._loader import load_module


@pytest.fixture(scope="module")
def m() -> ModuleType:
    return load_module("06_logging", "reseni")


@pytest.fixture
def fresh_logger() -> Iterator[logging.Logger]:
    """Unikatni logger pro kazdy test (loggery jsou globalni singletony -> izolace)."""
    logger = logging.getLogger(f"test.{uuid.uuid4().hex}")
    yield logger
    logger.handlers.clear()


# --- get_logger -------------------------------------------------------------


def test_get_logger_returns_same_instance(m: ModuleType) -> None:
    assert m.get_logger("pipeline.loaders") is m.get_logger("pipeline.loaders")
    assert m.get_logger("pipeline.loaders").name == "pipeline.loaders"


def test_get_logger_does_not_configure(m: ModuleType) -> None:
    logger = m.get_logger(f"lib.{uuid.uuid4().hex}")
    assert logger.handlers == []
    assert logger.level == logging.NOTSET


# --- create_stream_handler --------------------------------------------------


def test_create_stream_handler(m: ModuleType) -> None:
    stream = io.StringIO()
    handler = m.create_stream_handler(stream, level=logging.WARNING, fmt="%(levelname)s:%(message)s")
    assert isinstance(handler, logging.StreamHandler)
    assert handler.stream is stream
    assert handler.level == logging.WARNING
    record = logging.LogRecord("x", logging.WARNING, __file__, 1, "Hello %s", ("Dominik",), None)
    assert handler.format(record) == "WARNING:Hello Dominik"


def test_create_stream_handler_defaults(m: ModuleType) -> None:
    handler = m.create_stream_handler(io.StringIO())
    assert handler.level == logging.INFO
    assert handler.formatter._fmt == m.DEFAULT_FORMAT


# --- configure_logger -------------------------------------------------------


def test_configure_logger_writes_formatted_output(m: ModuleType, fresh_logger: logging.Logger) -> None:
    stream = io.StringIO()
    logger = m.configure_logger(fresh_logger, stream, level=logging.INFO, fmt="%(levelname)s|%(message)s")
    assert logger is fresh_logger
    logger.debug("hidden")
    logger.info("Loaded %d rows", 3)
    assert stream.getvalue() == "INFO|Loaded 3 rows\n"


def test_configure_logger_is_idempotent(m: ModuleType, fresh_logger: logging.Logger) -> None:
    stream = io.StringIO()
    for _ in range(3):  # jako 3x spustena bunka v notebooku
        m.configure_logger(fresh_logger, stream, fmt="%(message)s")
    fresh_logger.info("once")
    assert stream.getvalue() == "once\n"
    assert len(fresh_logger.handlers) == 1


def test_configure_logger_keeps_foreign_handlers(m: ModuleType, fresh_logger: logging.Logger) -> None:
    foreign = logging.NullHandler()
    fresh_logger.addHandler(foreign)
    m.configure_logger(fresh_logger, io.StringIO())
    m.configure_logger(fresh_logger, io.StringIO())
    assert foreign in fresh_logger.handlers
    assert len(fresh_logger.handlers) == 2


def test_configure_logger_sets_level_and_disables_propagation(m: ModuleType, fresh_logger: logging.Logger) -> None:
    m.configure_logger(fresh_logger, io.StringIO(), level=logging.DEBUG)
    assert fresh_logger.level == logging.DEBUG
    assert fresh_logger.propagate is False


# --- RecordProcessor --------------------------------------------------------


@pytest.fixture
def records() -> list[dict[str, object]]:
    return [
        {"transaction_id": "T1", "amount": "10.50"},
        {"transaction_id": "T2", "amount": ""},
        {"transaction_id": "T3", "amount": "abc"},
        {"transaction_id": "T4", "amount": None},
        {"transaction_id": "T5", "amount": 7},
    ]


def test_record_processor_filters_and_converts(m: ModuleType, records: list[dict[str, object]]) -> None:
    result = m.RecordProcessor(MagicMock()).process(records)
    assert result == [
        {"transaction_id": "T1", "amount": Decimal("10.50")},
        {"transaction_id": "T5", "amount": Decimal("7")},
    ]
    assert records[0]["amount"] == "10.50"  # vstup se nezmenil


def test_record_processor_exact_log_calls(m: ModuleType, records: list[dict[str, object]]) -> None:
    logger = MagicMock()
    m.RecordProcessor(logger).process(records)

    assert logger.info.call_args_list == [
        call("Processing %d records", 5),
        call("Processed %d records, skipped %d", 2, 3),
    ]
    assert logger.warning.call_args_list == [
        call("Skipping record %s: missing amount", "T2"),
        call("Skipping record %s: missing amount", "T4"),
    ]
    logger.error.assert_called_once_with("Skipping record %s: invalid amount %r", "T3", "abc")
    assert logger.debug.call_args_list == [call("Record %s OK", "T1"), call("Record %s OK", "T5")]


def test_record_processor_with_caplog(
    m: ModuleType, records: list[dict[str, object]], fresh_logger: logging.Logger, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.WARNING, logger=fresh_logger.name):
        m.RecordProcessor(fresh_logger).process(records)

    assert [(r.levelname, r.getMessage()) for r in caplog.records] == [
        ("WARNING", "Skipping record T2: missing amount"),
        ("ERROR", "Skipping record T3: invalid amount 'abc'"),
        ("WARNING", "Skipping record T4: missing amount"),
    ]


def test_record_processor_default_logger_is_module_logger(m: ModuleType) -> None:
    processor = m.RecordProcessor()
    assert processor.logger is logging.getLogger(m.__name__)


def test_record_processor_never_prints(
    m: ModuleType, records: list[dict[str, object]], capsys: pytest.CaptureFixture[str]
) -> None:
    m.RecordProcessor().process(records)
    assert capsys.readouterr().out == ""


# --- log_execution ----------------------------------------------------------


def test_log_execution_success(m: ModuleType) -> None:
    logger = MagicMock()

    @m.log_execution(logger)
    def load_sales(n: int) -> int:
        """Doc."""
        return n * 2

    assert load_sales(21) == 42
    assert load_sales.__name__ == "load_sales"
    assert logger.info.call_args_list[0] == call("Starting %s", "load_sales")
    finished = logger.info.call_args_list[1]
    assert finished.args[:2] == ("Finished %s in %.3f s", "load_sales")
    assert isinstance(finished.args[2], float)
    logger.exception.assert_not_called()


def test_log_execution_failure_logs_traceback_and_reraises(
    m: ModuleType, fresh_logger: logging.Logger, caplog: pytest.LogCaptureFixture
) -> None:
    @m.log_execution(fresh_logger)
    def broken() -> None:
        raise RuntimeError("boom")

    with caplog.at_level(logging.INFO, logger=fresh_logger.name):
        with pytest.raises(RuntimeError, match="boom"):
            broken()

    messages = [(r.levelname, r.getMessage()) for r in caplog.records]
    assert messages == [("INFO", "Starting broken"), ("ERROR", "Failed broken")]
    assert caplog.records[-1].exc_info is not None  # traceback je prilozeny


# --- RunContextAdapter / get_run_logger -------------------------------------


def test_run_context_adapter_prefixes_messages(
    m: ModuleType, fresh_logger: logging.Logger, caplog: pytest.LogCaptureFixture
) -> None:
    adapter = m.RunContextAdapter(fresh_logger, {"run_id": "42"})
    with caplog.at_level(logging.INFO, logger=fresh_logger.name):
        adapter.info("Loaded %d rows", 10)
    assert caplog.records[0].getMessage() == "[run_id=42] Loaded 10 rows"


def test_get_run_logger(m: ModuleType) -> None:
    name = f"job.{uuid.uuid4().hex}"
    adapter = m.get_run_logger(name, "run-7")
    assert isinstance(adapter, m.RunContextAdapter)
    assert adapter.logger is logging.getLogger(name)
    assert adapter.process("hello", {}) == ("[run_id=run-7] hello", {})
