"""Lekce 02 -- tridy, @property, @staticmethod/@classmethod, @dataclass (CVICENI).

Dopis tela tak, aby prosly testy::

    pytest tests/exercises/test_02_classes_dataclasses.py -v

Doporucene poradi: ColumnSpec -> TableName -> SourceConfig.
Teorie: ``theory/02_classes_dataclasses.html``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, replace  # noqa: F401
from typing import Any, ClassVar

SUPPORTED_FORMATS: frozenset[str] = frozenset({"csv", "json", "parquet"})


class TableName:
    """Plne kvalifikovany nazev tabulky v Unity Catalogu: ``catalog.schema.table``.

    Parameters
    ----------
    catalog : str
        Nazev katalogu.
    schema : str
        Nazev schematu.
    table : str
        Nazev tabulky.

    Raises
    ------
    ValueError
        Kdyz nektera cast neni validni identifikator (viz :meth:`is_valid_identifier`).

    Examples
    --------
    >>> t = TableName("main", "sales", "orders")
    >>> t.full_name
    'main.sales.orders'
    >>> TableName.from_full_name("dev.bronze.raw").schema
    'bronze'
    """

    _IDENTIFIER_RE: ClassVar[re.Pattern[str]] = re.compile(r"^[a-z_][a-z0-9_]*$")

    def __init__(self, catalog: str, schema: str, table: str) -> None:
        # NAPOVEDA 1: zvaliduj vsechny 3 casti (is_valid_identifier) -> jinak ValueError.
        # NAPOVEDA 2: hodnoty uloz do "privatnich" atributu self._catalog, ...
        #             (verejne nazvy catalog/schema/table uz jsou obsazene property nize!)
        raise NotImplementedError("TableName.__init__")

    @staticmethod
    def is_valid_identifier(name: str) -> bool:
        """Overi, ze ``name`` je mala pismena/cislice/podtrzitka a nezacina cislici.

        ``@staticmethod`` nepotrebuje ``self`` ani ``cls`` -- je to obycejna funkce,
        jen logicky patri ke tride. Volat jde ``TableName.is_valid_identifier("x")``.
        """
        # NAPOVEDA: TableName._IDENTIFIER_RE.match(name) vrati Match nebo None -> bool(...)
        raise NotImplementedError("TableName.is_valid_identifier")

    @classmethod
    def from_full_name(cls, full_name: str) -> TableName:
        """Alternativni konstruktor z textu ``"catalog.schema.table"``.

        ``cls`` je trida, na ktere metodu volame -- u podtridy to bude podtrida,
        proto ``cls(...)`` a ne ``TableName(...)``.

        Raises
        ------
        ValueError
            Kdyz text nema presne 3 casti oddelene teckou.
        """
        # NAPOVEDA: str.split("."), zkontroluj delku, pak cls(*parts)
        raise NotImplementedError("TableName.from_full_name")

    @property
    def catalog(self) -> str:
        """Katalog (read-only)."""
        raise NotImplementedError("TableName.catalog")

    @property
    def schema(self) -> str:
        """Schema (read-only)."""
        raise NotImplementedError("TableName.schema")

    @property
    def table(self) -> str:
        """Tabulka -- jde zmenit, ale setter hlida validitu."""
        raise NotImplementedError("TableName.table")

    @table.setter
    def table(self, value: str) -> None:
        # NAPOVEDA: zvaliduj a zapis do self._table (NE do self.table -> nekonecna rekurze!)
        raise NotImplementedError("TableName.table.setter")

    @property
    def full_name(self) -> str:
        """Vypocitana vlastnost -- neuklada se, pocita se pri kazdem cteni."""
        raise NotImplementedError("TableName.full_name")

    def __repr__(self) -> str:
        # NAPOVEDA: TableName('main.sales.orders')
        raise NotImplementedError("TableName.__repr__")


@dataclass(frozen=True)
class ColumnSpec:
    """Popis sloupce. ``frozen=True`` = po vytvoreni nejde menit (a je hashovatelny).

    Parameters
    ----------
    name : str
        Nazev sloupce.
    data_type : str
        Spark SQL typ, napr. ``"string"``, ``"decimal(12,2)"``.
    nullable : bool, optional
        Default ``True``.

    Examples
    --------
    >>> ColumnSpec("amount", "decimal(12,2)", nullable=False).to_ddl()
    'amount DECIMAL(12,2) NOT NULL'
    """

    # NAPOVEDA: deklaruj 3 pole jako anotace na urovni tridy:  nazev: typ  /  nazev: typ = default
    # (zadny __init__ nepis -- @dataclass ho vygeneruje z techto anotaci)

    def to_ddl(self) -> str:
        """Vrati DDL fragment, napr. ``"id STRING NOT NULL"``."""
        raise NotImplementedError("ColumnSpec.to_ddl")


@dataclass
class SourceConfig:
    """Konfigurace jednoho zdroje dat (jako parametry tasku v Databricks jobu).

    ``@dataclass`` vygeneruje ``__init__``, ``__repr__`` a ``__eq__`` z anotaci poli.

    Parameters
    ----------
    name : str
        Nazev zdroje, nesmi byt prazdny.
    path : str
        Cesta k datum.
    file_format : str, optional
        ``"csv"``, ``"json"`` nebo ``"parquet"`` (velikost pismen nevadi, ulozi se mala).
    options : dict[str, str], optional
        Volby readeru. Kazda instance ma VLASTNI slovnik (``default_factory``).
    columns : list[ColumnSpec], optional
        Ocekavane sloupce.

    Raises
    ------
    ValueError
        Prazdne ``name`` nebo nepodporovany ``file_format`` (kontrola v ``__post_init__``).
    """

    # NAPOVEDA 1: 5 poli dle docstringu. Pole bez defaultu musi byt PRED poli s defaultem.
    # NAPOVEDA 2: `options: dict[str, str] = {}` neprojde -- field(default_factory=...)

    def __post_init__(self) -> None:
        # NAPOVEDA: validace name (strip), normalizace file_format na lower, kontrola SUPPORTED_FORMATS
        raise NotImplementedError("SourceConfig.__post_init__")

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SourceConfig:
        """Vytvori konfiguraci ze slovniku (napr. nacteneho z YAML/JSON).

        Polozka ``"columns"`` je seznam slovniku a prevede se na ``ColumnSpec``.
        Vstupni slovnik se nemeni. Neznamy klic vyhodi ``TypeError`` (z ``__init__``).
        """
        # NAPOVEDA 1: udelej si kopii dict(data) a z ni .pop("columns", [])
        # NAPOVEDA 2: ColumnSpec(**column_dict) ; na konci cls(**values, columns=...)
        raise NotImplementedError("SourceConfig.from_dict")

    @property
    def column_names(self) -> list[str]:
        """Nazvy sloupcu v poradi definice."""
        raise NotImplementedError("SourceConfig.column_names")

    def with_option(self, key: str, value: str) -> SourceConfig:
        """Vrati NOVOU konfiguraci s pridanou volbou. Puvodni instance se nemeni.

        ``dataclasses.replace`` vytvori kopii s prepsanymi poli (a znovu zavola ``__post_init__``).
        """
        # NAPOVEDA: {**stary_dict, key: value} vytvori novy slovnik. Pak replace(self, options=...)
        raise NotImplementedError("SourceConfig.with_option")
