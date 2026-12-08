"""Lekce 00 -- datove typy (referencni reseni).

Co si tu procvicis
------------------
* zakladni typy (``int``, ``float``, ``bool``, ``str``, ``None``) a jejich zradnosti
  (``bool`` je podtrida ``int``, ``datetime`` je podtrida ``date``),
* ``Decimal`` pro penize misto ``float``,
* kolekce (``list``, ``dict``, ``set``, ``tuple``) a mutabilitu,
* past "mutable default argument",
* type hinty (``str | None``, ``list[str]``, ``dict[str, int]``).

Analogie se Sparkem: tyto funkce delaji "v malem" to, co Spark dela nad sloupci --
``cast``, ``groupBy().count()``, ``dropDuplicates()``, mapovani na ``StructType``.
"""

from __future__ import annotations

import copy
from collections import Counter
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Any

# Konstanta modulu = VELKA_PISMENA. Python konstanty "nevynucuje", je to konvence.
MONEY_QUANT = Decimal("0.01")


def classify_value(value: object) -> str:
    """Vrati nazev "druhu" hodnoty.

    Parameters
    ----------
    value : object
        Libovolna hodnota.

    Returns
    -------
    str
        Jedno z ``"none"``, ``"bool"``, ``"int"``, ``"float"``, ``"str"``,
        ``"list"``, ``"dict"``, ``"other"``.

    Examples
    --------
    >>> classify_value(True)
    'bool'
    >>> classify_value(1)
    'int'
    """
    # POZOR na poradi: bool je podtrida int -> isinstance(True, int) == True.
    # Kdybychom testovali int driv, True by se klasifikovalo jako "int".
    if value is None:  # None se porovnava pres `is`, ne `==`
        return "none"
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, int):
        return "int"
    if isinstance(value, float):
        return "float"
    if isinstance(value, str):
        return "str"
    if isinstance(value, list):
        return "list"
    if isinstance(value, dict):
        return "dict"
    return "other"


def to_spark_type_name(value: object) -> str:
    """Namapuje Python hodnotu na nazev Spark SQL typu (jako ``DataType.simpleString()``).

    Parameters
    ----------
    value : object
        Hodnota, jejiz typ chceme zjistit.

    Returns
    -------
    str
        ``"void"`` (None), ``"boolean"``, ``"bigint"``, ``"double"``, ``"string"``,
        ``"decimal"``, ``"timestamp"``, ``"date"``.

    Raises
    ------
    TypeError
        Pro typ, ktery neumime namapovat (napr. ``list``).
    """
    if value is None:
        return "void"
    # Stejna zrada jako u bool/int: datetime je podtrida date -> testovat datetime jako prvni.
    checks: list[tuple[type, str]] = [
        (bool, "boolean"),
        (int, "bigint"),  # Python int nema limit, Spark ho infer-uje jako LongType (bigint)
        (float, "double"),
        (str, "string"),
        (Decimal, "decimal"),
        (datetime, "timestamp"),
        (date, "date"),
    ]
    for python_type, spark_name in checks:
        if isinstance(value, python_type):
            return spark_name
    raise TypeError(f"Unsupported type: {type(value).__name__}")


def safe_to_decimal(value: str | None) -> Decimal | None:
    """Prevede textovou castku na ``Decimal`` (obdoba ``try_cast(amount AS DECIMAL)``).

    Akceptuje okolni mezery a desetinnou carku (``"3,50"``).
    Prazdny/neplatny vstup vrati ``None`` misto vyjimky.

    Parameters
    ----------
    value : str | None
        Textova hodnota z CSV.

    Returns
    -------
    Decimal | None
        Castka zaokrouhlena na 2 desetinna mista, nebo ``None``.

    Examples
    --------
    >>> safe_to_decimal(" 3,5 ")
    Decimal('3.50')
    >>> safe_to_decimal("") is None
    True
    """
    if value is None:
        return None
    cleaned = value.strip().replace(",", ".")
    if not cleaned:  # prazdny string je "falsy"
        return None
    try:
        return Decimal(cleaned).quantize(MONEY_QUANT, rounding=ROUND_HALF_UP)
    except InvalidOperation:
        return None


def sum_money(amounts: list[str]) -> Decimal:
    """Secte castky presne (bez float chyb). Neplatne/prazdne polozky preskoci.

    Parameters
    ----------
    amounts : list[str]
        Castky jako text.

    Returns
    -------
    Decimal
        Soucet zaokrouhleny na 2 desetinna mista. Pro prazdny seznam ``Decimal("0.00")``.

    Notes
    -----
    ``0.1 + 0.2 == 0.30000000000000004`` ve floatu. ``Decimal("0.1") + Decimal("0.2") == Decimal("0.3")``.
    """
    total = Decimal("0")
    for raw in amounts:
        parsed = safe_to_decimal(raw)
        if parsed is not None:
            total += parsed
    return total.quantize(MONEY_QUANT)


def append_item(item: str, bucket: list[str] | None = None) -> list[str]:
    """Prida ``item`` do ``bucket`` a vrati ho. Bez ``bucket`` zalozi NOVY seznam.

    Parameters
    ----------
    item : str
        Polozka k pridani.
    bucket : list[str] | None, optional
        Existujici seznam. Default ``None`` -> vytvori se novy.

    Returns
    -------
    list[str]
        Seznam s pridanou polozkou.

    Notes
    -----
    Spatne by bylo ``def append_item(item, bucket=[])`` -- defaultni hodnota se vytvori
    JEDNOU pri definici funkce a sdili se mezi vsemi volanimi.
    """
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket


def dedupe_preserve_order(items: list[str]) -> list[str]:
    """Odstrani duplicity a zachova poradi prvniho vyskytu (obdoba ``dropDuplicates``).

    Parameters
    ----------
    items : list[str]
        Vstupni polozky.

    Returns
    -------
    list[str]
        Unikatni polozky v puvodnim poradi.
    """
    # dict si od Pythonu 3.7 pamatuje poradi vlozeni -> dict.fromkeys je idiom pro "ordered set".
    # set(items) by poradi NEzachoval.
    return list(dict.fromkeys(items))


def count_by_key(rows: list[dict[str, Any]], key: str) -> dict[str, int]:
    """Spocita radky podle hodnoty klice (obdoba ``df.groupBy(key).count()``).

    Radky, ktere klic nemaji (nebo maji ``None``), se pocitaji pod ``"<missing>"``.
    Hodnoty klice se prevadi na ``str``.

    Parameters
    ----------
    rows : list[dict[str, Any]]
        Radky jako slovniky.
    key : str
        Nazev "sloupce".

    Returns
    -------
    dict[str, int]
        Mapovani hodnota -> pocet.
    """
    # dict.get(key) vrati None misto KeyError, kdyz klic chybi.
    counter = Counter(str(row.get(key)) if row.get(key) is not None else "<missing>" for row in rows)
    return dict(counter)


def merge_configs(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """Rekurzivne slouci dva konfiguracni slovniky. ``override`` vyhrava.

    Vstupy NESMI byt zmeneny (mutovany) -- vraci se novy slovnik.

    Parameters
    ----------
    base : dict[str, Any]
        Vychozi konfigurace.
    override : dict[str, Any]
        Prepisy. Vnorene slovniky se slucuji rekurzivne.

    Returns
    -------
    dict[str, Any]
        Nova sloucena konfigurace.

    Examples
    --------
    >>> merge_configs({"spark": {"a": 1, "b": 2}}, {"spark": {"b": 3}})
    {'spark': {'a': 1, 'b': 3}}
    """
    # Hluboka kopie: dict(base) by byla jen MELKA kopie -- vnorene slovniky by
    # vysledek sdilel s `base` a pozdejsi zapis do vysledku by zmenil i `base`.
    result = copy.deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge_configs(result[key], value)
        else:
            result[key] = value
    return result
