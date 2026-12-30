"""Lekce 01b -- Tridy jednoduse: atributy, metody, getter a setter (CVICENI).

Dopis telo kazde tridy tak, aby prosly testy::

    pytest tests/exercises/test_01b_classes_basics.py -v

Jedna trida po druhe, od nejjednodussi. Teorie: ``theory/01b_classes_basics.html``.
Do ``reseni.py`` se divej az kdyz jsi opravdu zaseknuta/zaseknuty.
"""

from __future__ import annotations


class Counter:
    """Pocitadlo. Uklada cislo v atributu ``count``.

    Examples
    --------
    >>> c = Counter()
    >>> c.increment()
    >>> c.increment(5)
    >>> c.count
    6
    """

    def __init__(self, start: int = 0) -> None:
        """Nastavi ``self.count`` na ``start``."""
        # NAPOVEDA: self.count = start
        raise NotImplementedError("Counter.__init__")

    def increment(self, step: int = 1) -> None:
        """Zvysi ``count`` o ``step``. Nic nevraci."""
        # NAPOVEDA: self.count += step
        raise NotImplementedError("Counter.increment")

    def reset(self) -> None:
        """Vrati ``count`` na 0."""
        raise NotImplementedError("Counter.reset")


class Product:
    """Zbozi se jmenem (jen ke cteni) a cenou (cteni i zapis, ale nesmi byt zaporna).

    Examples
    --------
    >>> p = Product("Kava", 100)
    >>> p.price = 120
    >>> p.price_with_vat()
    145.2
    """

    def __init__(self, name: str, price: float) -> None:
        """Ulozi jmeno a cenu. Cenu nastav pres ``self.price = price``, at se zkontroluje."""
        # NAPOVEDA 1: soukrome atributy maji podtrzitko: self._name, self._price.
        # NAPOVEDA 2: self.price = price zavola SETTER, takze zaporna cena vyhodi chybu uz tady.
        raise NotImplementedError("Product.__init__")

    @property
    def name(self) -> str:
        """GETTER: vrati jmeno. Zadny setter -> ``p.name = "x"`` vyhodi AttributeError."""
        raise NotImplementedError("Product.name")

    @property
    def price(self) -> float:
        """GETTER: vrati cenu."""
        raise NotImplementedError("Product.price")

    @price.setter
    def price(self, value: float) -> None:
        """SETTER: nastavi cenu. Zaporna hodnota -> ``ValueError``."""
        # NAPOVEDA: if value < 0: raise ValueError("price must not be negative")
        raise NotImplementedError("Product.price setter")

    def price_with_vat(self, rate: float = 0.21) -> float:
        """Vrati cenu s DPH, zaokrouhlenou na 2 desetinna mista. ``100`` a ``0.21`` -> ``121.0``."""
        # NAPOVEDA: round(self.price * (1 + rate), 2)
        raise NotImplementedError("Product.price_with_vat")


class BankAccount:
    """Ucet. Zustatek jde menit jen pres ``deposit`` a ``withdraw``, primo ne.

    Examples
    --------
    >>> acc = BankAccount("Eva", 100)
    >>> acc.deposit(50)
    >>> acc.withdraw(30)
    >>> acc.balance
    120
    """

    def __init__(self, owner: str, balance: float = 0) -> None:
        """Ulozi majitele a pocatecni zustatek. Zaporny pocatecni zustatek -> ``ValueError``."""
        raise NotImplementedError("BankAccount.__init__")

    @property
    def owner(self) -> str:
        """GETTER: majitel (jen ke cteni)."""
        raise NotImplementedError("BankAccount.owner")

    @property
    def balance(self) -> float:
        """GETTER: zustatek (jen ke cteni -- ``acc.balance = 5`` vyhodi AttributeError)."""
        raise NotImplementedError("BankAccount.balance")

    def deposit(self, amount: float) -> None:
        """Pricte ``amount``. Cislo ``<= 0`` -> ``ValueError``."""
        raise NotImplementedError("BankAccount.deposit")

    def withdraw(self, amount: float) -> None:
        """Odecte ``amount``. Cislo ``<= 0`` -> ``ValueError``; vic nez je zustatek -> ``ValueError``."""
        # NAPOVEDA: nejdriv zkontroluj vstup (raise ValueError), az potom meni stav.
        raise NotImplementedError("BankAccount.withdraw")


class Rectangle:
    """Obdelnik. Sirka i vyska musi byt kladne (kontroluje setter).

    Examples
    --------
    >>> r = Rectangle(2, 3)
    >>> r.area()
    6
    >>> r.is_square
    False
    """

    def __init__(self, width: float, height: float) -> None:
        """Nastavi sirku a vysku pres settery (``self.width = width``)."""
        raise NotImplementedError("Rectangle.__init__")

    @property
    def width(self) -> float:
        """GETTER sirky."""
        raise NotImplementedError("Rectangle.width")

    @width.setter
    def width(self, value: float) -> None:
        """SETTER sirky. Hodnota ``<= 0`` -> ``ValueError``."""
        raise NotImplementedError("Rectangle.width setter")

    @property
    def height(self) -> float:
        """GETTER vysky."""
        raise NotImplementedError("Rectangle.height")

    @height.setter
    def height(self, value: float) -> None:
        """SETTER vysky. Hodnota ``<= 0`` -> ``ValueError``."""
        raise NotImplementedError("Rectangle.height setter")

    def area(self) -> float:
        """Obsah = sirka * vyska."""
        raise NotImplementedError("Rectangle.area")

    def perimeter(self) -> float:
        """Obvod = 2 * (sirka + vyska)."""
        raise NotImplementedError("Rectangle.perimeter")

    @property
    def is_square(self) -> bool:
        """Vypocitana vlastnost (bez zavorek!): je to ctverec, tedy ``width == height``?"""
        raise NotImplementedError("Rectangle.is_square")


class ShoppingList:
    """Nakupni seznam.

    Examples
    --------
    >>> s = ShoppingList()
    >>> s.add("mleko")
    >>> s.count
    1
    """

    def __init__(self) -> None:
        """Zalozi prazdny seznam polozek."""
        # NAPOVEDA: self._items = [] -- nove pro KAZDY objekt (viz lekce 00: mutable default).
        raise NotImplementedError("ShoppingList.__init__")

    def add(self, item: str) -> None:
        """Prida polozku na konec."""
        raise NotImplementedError("ShoppingList.add")

    def remove(self, item: str) -> None:
        """Odebere polozku. Kdyz tam neni -> ``ValueError``."""
        # NAPOVEDA: list.remove(...) tohle umi samo.
        raise NotImplementedError("ShoppingList.remove")

    @property
    def count(self) -> int:
        """GETTER: pocet polozek."""
        raise NotImplementedError("ShoppingList.count")

    @property
    def items(self) -> list[str]:
        """GETTER: KOPIE seznamu polozek (zmena kopie nesmi zmenit nakupni seznam)."""
        # NAPOVEDA: list(self._items) udela kopii.
        raise NotImplementedError("ShoppingList.items")
