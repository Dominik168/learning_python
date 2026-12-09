"""
config.py — konfigurace zdroje dat.

Tenhle soubor je HOTOVÝ (na rozdíl od zbytku projektu) — je to čistý
dataclass bez logiky, přesně vzor, co znáš z lekce `02_classes_dataclasses`.
Zaměř svou energii na `loaders/base_loader.py`, `loaders/csv_loader.py`
a `pipeline.py` — tam je práce, co musíš odvést sám/sama.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class SourceConfig:
    """Konfigurace jednoho zdroje dat (jeden obchod / jeden CSV soubor).

    Parameters
    ----------
    source_name : str
        Logický název zdroje, používá se v logách a chybových hláškách.
    path : str
        Cesta k CSV souboru.
    timezone : str
        IANA timezone název, ve kterém jsou `sale_time` hodnoty v souboru
        (např. "Europe/Prague", "Europe/Berlin") — POUŽIJEŠ ho při
        normalizaci na UTC.
    expected_columns : list[str], optional
        Sloupce, které musí výsledný DataFrame obsahovat po načtení.
    """

    source_name: str
    path: str
    timezone: str
    expected_columns: list[str] = field(default_factory=list)
