"""Lekce 02 -- tridy, @property, @staticmethod/@classmethod, @dataclass (referencni reseni).

Co si tu procvicis
------------------
* ``__init__`` a instancni atributy, konvence ``_private``,
* ``@property`` (read-only atribut) a ``@<name>.setter`` (validace pri zapisu),
* ``@staticmethod`` (funkce "pribalena" ke tride, nema ``self``),
* ``@classmethod`` jako alternativni konstruktor (``from_full_name``),
* ``@dataclass`` jako konfigurace: ``field(default_factory=...)``, ``__post_init__``,
  ``frozen=True``, ``dataclasses.replace``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, replace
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

    # Atribut TRIDY (sdileny vsemi instancemi), ne instance. ClassVar to rika type checkeru.
    _IDENTIFIER_RE: ClassVar[re.Pattern[str]] = re.compile(r"^[a-z_][a-z0-9_]*$")

    def __init__(self, catalog: str, schema: str, table: str) -> None:
        for part in (catalog, schema, table):
            if not self.is_valid_identifier(part):
                raise ValueError(f"Invalid identifier: {part!r}")
        # Podtrzitko = "interni, nesahej zvenku". Python to nevynucuje, je to dohoda.
        self._catalog = catalog
        self._schema = schema
        self._table = table

    @staticmethod
    def is_valid_identifier(name: str) -> bool:
        """Overi, ze ``name`` je mala pismena/cislice/podtrzitka a nezacina cislici.

        ``@staticmethod`` nepotrebuje ``self`` ani ``cls`` -- je to obycejna funkce,
        jen logicky patri ke tride. Volat jde ``TableName.is_valid_identifier("x")``.
        """
        return bool(TableName._IDENTIFIER_RE.match(name))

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
        parts = full_name.split(".")
        if len(parts) != 3:
            raise ValueError(f"Expected 'catalog.schema.table', got {full_name!r}")
        return cls(*parts)

    @property
    def catalog(self) -> str:
        """Katalog (read-only)."""
        return self._catalog

    @property
    def schema(self) -> str:
        """Schema (read-only)."""
        return self._schema

    @property
    def table(self) -> str:
        """Tabulka -- jde zmenit, ale setter hlida validitu."""
        return self._table

    @table.setter
    def table(self, value: str) -> None:
        if not self.is_valid_identifier(value):
            raise ValueError(f"Invalid identifier: {value!r}")
        self._table = value

    @property
    def full_name(self) -> str:
        """Vypocitana vlastnost -- neuklada se, pocita se pri kazdem cteni."""
        return f"{self._catalog}.{self._schema}.{self._table}"

    def __repr__(self) -> str:
        return f"TableName('{self.full_name}')"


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

    name: str
    data_type: str
    nullable: bool = True

    def to_ddl(self) -> str:
        """Vrati DDL fragment, napr. ``"id STRING NOT NULL"``."""
        ddl = f"{self.name} {self.data_type.upper()}"
        return ddl if self.nullable else f"{ddl} NOT NULL"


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

    name: str
    path: str
    file_format: str = "csv"
    # `options: dict = {}` by dataclass ODMITL (ValueError: mutable default) -- stejna past jako v lekci 00.
    options: dict[str, str] = field(default_factory=dict)
    columns: list[ColumnSpec] = field(default_factory=list)

    def __post_init__(self) -> None:
        # Bezi automaticky na konci vygenerovaneho __init__.
        if not self.name.strip():
            raise ValueError("name must not be empty")
        self.file_format = self.file_format.lower()
        if self.file_format not in SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported format {self.file_format!r}, expected one of {sorted(SUPPORTED_FORMATS)}")

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SourceConfig:
        """Vytvori konfiguraci ze slovniku (napr. nacteneho z YAML/JSON).

        Polozka ``"columns"`` je seznam slovniku a prevede se na ``ColumnSpec``.
        Vstupni slovnik se nemeni. Neznamy klic vyhodi ``TypeError`` (z ``__init__``).
        """
        values = dict(data)  # kopie, at nemutujeme vstup pri pop()
        columns = [ColumnSpec(**column) for column in values.pop("columns", [])]
        return cls(**values, columns=columns)

    @property
    def column_names(self) -> list[str]:
        """Nazvy sloupcu v poradi definice."""
        return [column.name for column in self.columns]

    def with_option(self, key: str, value: str) -> SourceConfig:
        """Vrati NOVOU konfiguraci s pridanou volbou. Puvodni instance se nemeni.

        ``dataclasses.replace`` vytvori kopii s prepsanymi poli (a znovu zavola ``__post_init__``).
        """
        return replace(self, options={**self.options, key: value})
