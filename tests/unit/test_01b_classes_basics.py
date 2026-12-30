"""Testy lekce 01b -- Tridy jednoduse.

Stejne testy se spousti i proti ``cviceni.py`` (``tests/exercises/test_01b_classes_basics.py``).
"""

from __future__ import annotations

from types import ModuleType

import pytest

from tests._loader import load_module


@pytest.fixture(scope="module")
def m() -> ModuleType:
    return load_module("01b_classes_basics", "reseni")


# --- Counter ----------------------------------------------------------------


def test_counter_starts_at_zero(m: ModuleType) -> None:
    assert m.Counter().count == 0


def test_counter_can_start_at_given_value(m: ModuleType) -> None:
    assert m.Counter(10).count == 10


def test_counter_increment_adds_one_by_default(m: ModuleType) -> None:
    counter = m.Counter()

    counter.increment()
    counter.increment()

    assert counter.count == 2


def test_counter_increment_with_step(m: ModuleType) -> None:
    counter = m.Counter()

    counter.increment(5)

    assert counter.count == 5


def test_counter_reset_sets_zero(m: ModuleType) -> None:
    counter = m.Counter(7)

    counter.reset()

    assert counter.count == 0


def test_counters_do_not_share_state(m: ModuleType) -> None:
    first, second = m.Counter(), m.Counter()

    first.increment()

    assert second.count == 0


# --- Product (getter a setter) ----------------------------------------------


def test_product_getters_return_values(m: ModuleType) -> None:
    product = m.Product("Kava", 100)

    assert (product.name, product.price) == ("Kava", 100)


def test_product_price_setter_changes_price(m: ModuleType) -> None:
    product = m.Product("Kava", 100)

    product.price = 120

    assert product.price == 120


def test_product_rejects_negative_price_in_setter(m: ModuleType) -> None:
    product = m.Product("Kava", 100)

    with pytest.raises(ValueError):
        product.price = -1

    assert product.price == 100


def test_product_rejects_negative_price_in_constructor(m: ModuleType) -> None:
    with pytest.raises(ValueError):
        m.Product("Kava", -5)


def test_product_name_is_read_only(m: ModuleType) -> None:
    product = m.Product("Kava", 100)

    with pytest.raises(AttributeError):
        product.name = "Caj"


def test_product_price_with_vat(m: ModuleType) -> None:
    assert m.Product("Kava", 100).price_with_vat() == 121.0


def test_product_price_with_custom_vat_is_rounded(m: ModuleType) -> None:
    assert m.Product("Kava", 99.99).price_with_vat(0.1) == 109.99


# --- BankAccount ------------------------------------------------------------


def test_bank_account_starts_with_given_balance(m: ModuleType) -> None:
    account = m.BankAccount("Eva", 100)

    assert (account.owner, account.balance) == ("Eva", 100)


def test_bank_account_default_balance_is_zero(m: ModuleType) -> None:
    assert m.BankAccount("Eva").balance == 0


def test_bank_account_rejects_negative_start(m: ModuleType) -> None:
    with pytest.raises(ValueError):
        m.BankAccount("Eva", -1)


def test_bank_account_deposit_and_withdraw(m: ModuleType) -> None:
    account = m.BankAccount("Eva", 100)

    account.deposit(50)
    account.withdraw(30)

    assert account.balance == 120


@pytest.mark.parametrize("amount", [0, -10])
def test_bank_account_deposit_rejects_non_positive_amount(m: ModuleType, amount: float) -> None:
    account = m.BankAccount("Eva", 100)

    with pytest.raises(ValueError):
        account.deposit(amount)

    assert account.balance == 100


def test_bank_account_withdraw_rejects_more_than_balance(m: ModuleType) -> None:
    account = m.BankAccount("Eva", 100)

    with pytest.raises(ValueError, match="insufficient"):
        account.withdraw(101)

    assert account.balance == 100


def test_bank_account_can_withdraw_whole_balance(m: ModuleType) -> None:
    account = m.BankAccount("Eva", 100)

    account.withdraw(100)

    assert account.balance == 0


def test_bank_account_balance_is_read_only(m: ModuleType) -> None:
    account = m.BankAccount("Eva", 100)

    with pytest.raises(AttributeError):
        account.balance = 5


# --- Rectangle --------------------------------------------------------------


def test_rectangle_area_and_perimeter(m: ModuleType) -> None:
    rectangle = m.Rectangle(2, 3)

    assert (rectangle.area(), rectangle.perimeter()) == (6, 10)


def test_rectangle_is_square_only_when_sides_equal(m: ModuleType) -> None:
    assert m.Rectangle(3, 3).is_square is True
    assert m.Rectangle(2, 3).is_square is False


def test_rectangle_setter_changes_size(m: ModuleType) -> None:
    rectangle = m.Rectangle(2, 3)

    rectangle.width = 5

    assert rectangle.area() == 15


@pytest.mark.parametrize(("width", "height"), [(0, 1), (1, 0), (-1, 2), (2, -1)])
def test_rectangle_rejects_non_positive_size(m: ModuleType, width: float, height: float) -> None:
    with pytest.raises(ValueError):
        m.Rectangle(width, height)


def test_rectangle_setter_rejects_non_positive_size(m: ModuleType) -> None:
    rectangle = m.Rectangle(2, 3)

    with pytest.raises(ValueError):
        rectangle.height = 0

    assert rectangle.height == 3


# --- ShoppingList -----------------------------------------------------------


def test_shopping_list_starts_empty(m: ModuleType) -> None:
    shopping = m.ShoppingList()

    assert (shopping.count, shopping.items) == (0, [])


def test_shopping_list_add_and_count(m: ModuleType) -> None:
    shopping = m.ShoppingList()

    shopping.add("mleko")
    shopping.add("chleb")

    assert shopping.count == 2
    assert shopping.items == ["mleko", "chleb"]


def test_shopping_list_remove(m: ModuleType) -> None:
    shopping = m.ShoppingList()
    shopping.add("mleko")

    shopping.remove("mleko")

    assert shopping.count == 0


def test_shopping_list_remove_missing_item_raises(m: ModuleType) -> None:
    with pytest.raises(ValueError):
        m.ShoppingList().remove("mleko")


def test_shopping_list_items_returns_a_copy(m: ModuleType) -> None:
    shopping = m.ShoppingList()
    shopping.add("mleko")

    shopping.items.append("sunka")

    assert shopping.items == ["mleko"]


def test_shopping_lists_do_not_share_items(m: ModuleType) -> None:
    first, second = m.ShoppingList(), m.ShoppingList()

    first.add("mleko")

    assert second.count == 0
