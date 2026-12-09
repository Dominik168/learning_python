"""Lekce 00 -- datove typy (CVICENI).

Dopis tela funkci tak, aby prosly testy::

    pytest tests/exercises/test_00_datatypes.py -v

Postupuj po jedne funkci. Teorie: ``theory/00_datatypes.html``.
Do ``reseni.py`` se divej az kdyz jsi opravdu zaseknuty.
"""

from __future__ import annotations

import copy  # noqa: F401 - bude se hodit v merge_configs
from collections import Counter  # noqa: F401 - bude se hodit v count_by_key
from datetime import date, datetime  # noqa: F401
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation  # noqa: F401
from typing import Any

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
    # NAPOVEDA 1: isinstance(value, int) -- co vrati pro True? Zkus si to v REPL.
    # NAPOVEDA 2: na None se v Pythonu pta `value is None`, ne `value == None`.
    # NAPOVEDA 3: zalezi na PORADI if-u.
    if value is None:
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
    # NAPOVEDA 1: stejna zrada jako bool/int: isinstance(datetime.now(), date) == True.
    # NAPOVEDA 2: misto deseti if-u zkus seznam dvojic (python_typ, "spark_nazev") a for cyklus.
    # NAPOVEDA 3: kdyz nic nesedi -> raise TypeError(...).
    if value is None:
        return "void"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "bigint"
    if isinstance(value, float):
        return "double"
    if isinstance(value, str):
        return "string"
    if isinstance(value, Decimal):
        return "decimal"
    if isinstance(value, datetime):
        return "timestamp"
    if isinstance(value, date):
        return "date"

    raise TypeError(f"Cannot map type {type(value)} to Spark SQL type")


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
    # NAPOVEDA 1: str.strip() a str.replace(",", ".").
    # NAPOVEDA 2: Decimal("abc") vyhodi decimal.InvalidOperation -> try/except.
    # NAPOVEDA 3: zaokrouhleni: Decimal(...).quantize(MONEY_QUANT, rounding=ROUND_HALF_UP).
    if value is None:
        return None
    value = value.strip().replace(",", ".")
    try:
        return Decimal(value).quantize(MONEY_QUANT, rounding=ROUND_HALF_UP)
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
    # NAPOVEDA: znovupouzij safe_to_decimal. Zacni od Decimal("0"), ne od 0.0.
    total = Decimal("0")
    for amount in amounts:
        dec = safe_to_decimal(amount)
        if dec is not None:
            total += dec
    return total.quantize(MONEY_QUANT, rounding=ROUND_HALF_UP)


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
    # NAPOVEDA: novy seznam vytvor UVNITR funkce, jen kdyz bucket is None.
    if not isinstance(item, str):
        raise TypeError(f"item must be str, got {type(item).__name__}")
    if bucket is not None and not isinstance(bucket, list):
        raise TypeError(f"bucket must be list or None, got {type(bucket).__name__}")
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
    # NAPOVEDA 1: set() poradi nezachova. Co si poradi pamatuje? (dict od Pythonu 3.7)
    # NAPOVEDA 2: podivej se na dict.fromkeys(...).
    raise NotImplementedError("dedupe_preserve_order")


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
    # NAPOVEDA 1: row[key] vyhodi KeyError, row.get(key) vrati None.
    # NAPOVEDA 2: collections.Counter umi pocitat z iterable (generator expression).
    raise NotImplementedError("count_by_key")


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
    # NAPOVEDA 1: dict(base) je MELKA kopie -- vnorene dicty zustanou sdilene. copy.deepcopy?
    # NAPOVEDA 2: kdyz jsou obe hodnoty pod stejnym klicem dict -> zavolej merge_configs rekurzivne.
    raise NotImplementedError("merge_configs")


print(append_item(21212))
