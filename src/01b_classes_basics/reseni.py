"""Lekce 01b -- Tridy jednoduse (referencni reseni)."""

from __future__ import annotations


class Counter:
    """Pocitadlo."""

    def __init__(self, start: int = 0) -> None:
        self.count = start

    def increment(self, step: int = 1) -> None:
        """Zvysi ``count`` o ``step``."""
        self.count += step

    def reset(self) -> None:
        """Vrati ``count`` na 0."""
        self.count = 0


class Product:
    """Zbozi: jmeno jen ke cteni, cena s kontrolou."""

    def __init__(self, name: str, price: float) -> None:
        self._name = name
        self.price = price  # zavola setter

    @property
    def name(self) -> str:
        return self._name

    @property
    def price(self) -> float:
        return self._price

    @price.setter
    def price(self, value: float) -> None:
        if value < 0:
            raise ValueError("price must not be negative")
        self._price = value

    def price_with_vat(self, rate: float = 0.21) -> float:
        """Cena s DPH na 2 mista."""
        return round(self.price * (1 + rate), 2)


class BankAccount:
    """Ucet se zustatkem meneny jen pres metody."""

    def __init__(self, owner: str, balance: float = 0) -> None:
        if balance < 0:
            raise ValueError("balance must not be negative")
        self._owner = owner
        self._balance = balance

    @property
    def owner(self) -> str:
        return self._owner

    @property
    def balance(self) -> float:
        return self._balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("amount must be positive")
        self._balance += amount

    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("amount must be positive")
        if amount > self._balance:
            raise ValueError("insufficient funds")
        self._balance -= amount


class Rectangle:
    """Obdelnik s kontrolou rozmeru."""

    def __init__(self, width: float, height: float) -> None:
        self.width = width
        self.height = height

    @property
    def width(self) -> float:
        return self._width

    @width.setter
    def width(self, value: float) -> None:
        if value <= 0:
            raise ValueError("width must be positive")
        self._width = value

    @property
    def height(self) -> float:
        return self._height

    @height.setter
    def height(self, value: float) -> None:
        if value <= 0:
            raise ValueError("height must be positive")
        self._height = value

    def area(self) -> float:
        return self.width * self.height

    def perimeter(self) -> float:
        return 2 * (self.width + self.height)

    @property
    def is_square(self) -> bool:
        return self.width == self.height


class ShoppingList:
    """Nakupni seznam."""

    def __init__(self) -> None:
        self._items: list[str] = []

    def add(self, item: str) -> None:
        self._items.append(item)

    def remove(self, item: str) -> None:
        self._items.remove(item)

    @property
    def count(self) -> int:
        return len(self._items)

    @property
    def items(self) -> list[str]:
        return list(self._items)
