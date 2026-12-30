"""Testy lekce 08 -- Pokrocily Python."""

from __future__ import annotations

import os
from decimal import Decimal
from types import ModuleType

import pytest

from tests._loader import load_module


@pytest.fixture(scope="module")
def m() -> ModuleType:
    return load_module("08_advanced_python", "reseni")


# --- *args / **kwargs -------------------------------------------------------


def test_build_column_list_without_prefix(m: ModuleType) -> None:
    assert m.build_column_list("a", " b ", "", "c") == ["a", "b", "c"]


def test_build_column_list_with_prefix(m: ModuleType) -> None:
    assert m.build_column_list("id", "amount", prefix="src_") == ["src_id", "src_amount"]


def test_build_column_list_accepts_unpacked_list(m: ModuleType) -> None:
    cols = ["x", "y"]
    assert m.build_column_list(*cols) == ["x", "y"]


def test_build_column_list_prefix_is_keyword_only(m: ModuleType) -> None:
    # Treti pozicni argument je dalsi sloupec, NE prefix
    assert m.build_column_list("a", "src_") == ["a", "src_"]


def test_describe_options(m: ModuleType) -> None:
    assert m.describe_options(header=True, delimiter=";", inferSchema=False) == (
        "delimiter=;, header=true, inferSchema=false"
    )


def test_describe_options_empty(m: ModuleType) -> None:
    assert m.describe_options() == ""


def test_describe_options_accepts_unpacked_dict(m: ModuleType) -> None:
    opts = {"sep": ",", "maxRows": 10}
    assert m.describe_options(**opts) == "maxRows=10, sep=,"


# --- call_counter -----------------------------------------------------------


def test_call_counter_counts_and_returns_result(m: ModuleType) -> None:
    @m.call_counter
    def add(a: int, b: int) -> int:
        return a + b

    assert add.calls == 0
    assert add(1, 2) == 3
    assert add(b=5, a=1) == 6
    assert add.calls == 2


def test_call_counter_preserves_metadata(m: ModuleType) -> None:
    @m.call_counter
    def documented() -> None:
        """Docstring."""

    assert documented.__name__ == "documented"
    assert documented.__doc__ == "Docstring."


def test_call_counter_counters_are_independent(m: ModuleType) -> None:
    @m.call_counter
    def f() -> None:
        pass

    @m.call_counter
    def g() -> None:
        pass

    f()
    f()
    g()
    assert (f.calls, g.calls) == (2, 1)


# --- retry ------------------------------------------------------------------


def test_retry_succeeds_after_failures(m: ModuleType) -> None:
    attempts = {"n": 0}

    @m.retry(times=3)
    def flaky() -> str:
        attempts["n"] += 1
        if attempts["n"] < 3:
            raise ConnectionError("network down")
        return "ok"

    assert flaky() == "ok"
    assert attempts["n"] == 3


def test_retry_reraises_last_error_when_exhausted(m: ModuleType) -> None:
    attempts = {"n": 0}

    @m.retry(times=2)
    def always_fails() -> None:
        attempts["n"] += 1
        raise TimeoutError(f"attempt {attempts['n']}")

    with pytest.raises(TimeoutError, match="attempt 2"):
        always_fails()
    assert attempts["n"] == 2


def test_retry_does_not_retry_unlisted_exceptions(m: ModuleType) -> None:
    attempts = {"n": 0}

    @m.retry(times=5, exceptions=(ConnectionError,))
    def bad_input() -> None:
        attempts["n"] += 1
        raise ValueError("bad")

    with pytest.raises(ValueError):
        bad_input()
    assert attempts["n"] == 1


def test_retry_validates_times_immediately(m: ModuleType) -> None:
    with pytest.raises(ValueError):
        m.retry(times=0)


def test_retry_preserves_metadata(m: ModuleType) -> None:
    @m.retry(times=1)
    def job() -> None:
        """Job doc."""

    assert job.__name__ == "job"
    assert job.__doc__ == "Job doc."


# --- Timer ------------------------------------------------------------------


def test_timer_uses_injected_clock(m: ModuleType) -> None:
    fake_times = iter([10.0, 12.5])
    with m.Timer(clock=lambda: next(fake_times)) as timer:
        assert timer.elapsed is None
    assert timer.elapsed == pytest.approx(2.5)


def test_timer_with_real_clock(m: ModuleType) -> None:
    with m.Timer() as timer:
        sum(range(1000))
    assert isinstance(timer.elapsed, float)
    assert timer.elapsed >= 0


def test_timer_does_not_swallow_exceptions_but_still_measures(m: ModuleType) -> None:
    fake_times = iter([1.0, 4.0])
    timer = m.Timer(clock=lambda: next(fake_times))
    with pytest.raises(RuntimeError):
        with timer:
            raise RuntimeError("boom")
    assert timer.elapsed == pytest.approx(3.0)


# --- temporary_env ----------------------------------------------------------

ENV_NAME = "LEARNING_VIGRE_TEST_VAR"


def test_temporary_env_sets_and_removes_new_variable(m: ModuleType) -> None:
    os.environ.pop(ENV_NAME, None)
    with m.temporary_env(ENV_NAME, "dev"):
        assert os.environ[ENV_NAME] == "dev"
    assert ENV_NAME not in os.environ


def test_temporary_env_restores_previous_value(m: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(ENV_NAME, "prod")
    with m.temporary_env(ENV_NAME, "dev"):
        assert os.environ[ENV_NAME] == "dev"
    assert os.environ[ENV_NAME] == "prod"


def test_temporary_env_restores_even_on_exception(m: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(ENV_NAME, "prod")
    with pytest.raises(KeyError):
        with m.temporary_env(ENV_NAME, "dev"):
            raise KeyError("boom")
    assert os.environ[ENV_NAME] == "prod"


# --- chunked ----------------------------------------------------------------


@pytest.mark.parametrize(
    ("items", "size", "expected"),
    [
        ([1, 2, 3, 4, 5], 2, [[1, 2], [3, 4], [5]]),
        ([1, 2, 3, 4], 2, [[1, 2], [3, 4]]),
        ([], 3, []),
        ([1], 10, [[1]]),
    ],
)
def test_chunked(m: ModuleType, items: list[int], size: int, expected: list[list[int]]) -> None:
    assert list(m.chunked(items, size)) == expected


def test_chunked_works_with_generator_input(m: ModuleType) -> None:
    source = (i * i for i in range(5))
    assert list(m.chunked(source, 3)) == [[0, 1, 4], [9, 16]]


def test_chunked_is_lazy(m: ModuleType) -> None:
    result = m.chunked([1, 2, 3], 0)  # zatim zadna chyba -- generator jeste nebezi
    with pytest.raises(ValueError):
        next(result)


# --- Money ------------------------------------------------------------------


def test_money_init_normalizes(m: ModuleType) -> None:
    money = m.Money("10.5", "czk")
    assert money.amount == Decimal("10.50")
    assert money.currency == "CZK"


def test_money_repr_and_str(m: ModuleType) -> None:
    money = m.Money(3, "eur")
    assert repr(money) == "Money('3.00', 'EUR')"
    assert str(money) == "3.00 EUR"
    assert f"{money}" == "3.00 EUR"


def test_money_equality_and_hash(m: ModuleType) -> None:
    assert m.Money("1.0", "CZK") == m.Money(1, "czk")
    assert m.Money(1, "CZK") != m.Money(1, "EUR")
    assert m.Money(1, "CZK") != "1.00 CZK"
    assert len({m.Money(1, "CZK"), m.Money("1.00", "CZK")}) == 1


def test_money_add_returns_new_object(m: ModuleType) -> None:
    a = m.Money(1, "CZK")
    b = m.Money("2.5", "CZK")
    result = a + b
    assert result == m.Money("3.50", "CZK")
    assert a == m.Money(1, "CZK")  # puvodni objekt se nezmenil


def test_money_add_currency_mismatch(m: ModuleType) -> None:
    with pytest.raises(ValueError):
        m.Money(1, "CZK") + m.Money(1, "EUR")


def test_money_add_non_money_raises_type_error(m: ModuleType) -> None:
    with pytest.raises(TypeError):
        m.Money(1, "CZK") + 5


def test_money_works_with_sum(m: ModuleType) -> None:
    assert sum([m.Money(1, "EUR"), m.Money(2, "EUR"), m.Money("0.5", "EUR")]) == m.Money("3.50", "EUR")


def test_money_ordering(m: ModuleType) -> None:
    prices = [m.Money(5, "CZK"), m.Money(1, "CZK"), m.Money(3, "CZK")]
    assert sorted(prices) == [m.Money(1, "CZK"), m.Money(3, "CZK"), m.Money(5, "CZK")]
    assert max(prices) == m.Money(5, "CZK")


def test_money_bool(m: ModuleType) -> None:
    assert not m.Money(0, "CZK")
    assert m.Money("0.01", "CZK")


# --- RowBatch ---------------------------------------------------------------


@pytest.fixture
def rows() -> list[dict[str, object]]:
    return [
        {"transaction_id": "T1", "amount": 10},
        {"transaction_id": "T2", "amount": 20},
        {"transaction_id": "T3", "amount": 30},
    ]


def test_row_batch_len_iter_getitem(m: ModuleType, rows: list[dict[str, object]]) -> None:
    batch = m.RowBatch(rows)
    assert len(batch) == 3
    assert [row["amount"] for row in batch] == [10, 20, 30]
    assert batch[0]["transaction_id"] == "T1"
    assert batch[-1]["transaction_id"] == "T3"


def test_row_batch_contains_by_transaction_id(m: ModuleType, rows: list[dict[str, object]]) -> None:
    batch = m.RowBatch(rows)
    assert "T2" in batch
    assert "T9" not in batch


def test_row_batch_copies_input(m: ModuleType, rows: list[dict[str, object]]) -> None:
    batch = m.RowBatch(rows)
    rows.append({"transaction_id": "T4"})
    assert len(batch) == 3


def test_row_batch_accepts_generator(m: ModuleType) -> None:
    batch = m.RowBatch({"transaction_id": f"T{i}"} for i in range(2))
    assert len(batch) == 2
