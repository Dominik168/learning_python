"""
config.py — konfigurace zdroje dat.

Tenhle soubor je HOTOVÝ (na rozdíl od zbytku projektu) — je to čistý
dataclass bez logiky, přesně vzor, co znáš z lekce `02_classes_dataclasses`.
Zaměř svou energii na `loaders/base_loader.py`, `loaders/csv_loader.py`
a `pipeline.py` — tam je práce, co musíš odvést sám/sama.
"""

from __future__ import annotations

import os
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


@dataclass(frozen=True)
class JdbcConfig:
    """Připojení k PostgreSQL (HOTOVO). Heslo se nevypisuje do `repr`.

    Parameters
    ----------
    host, database, user, password : str
        Údaje o připojení.
    port : int
        Port databáze (výchozí 5432).
    sslmode : str | None
        Např. "require" pro cloudové databáze (Neon, Supabase); lokálně nech `None`.
    """

    host: str
    database: str
    user: str
    password: str = field(repr=False)
    port: int = 5432
    sslmode: str | None = None

    @property
    def url(self) -> str:
        """JDBC URL pro Spark."""
        base = f"jdbc:postgresql://{self.host}:{self.port}/{self.database}"
        return f"{base}?sslmode={self.sslmode}" if self.sslmode else base

    @classmethod
    def from_env(cls) -> "JdbcConfig":
        """Načte konfiguraci z proměnných prostředí PG_HOST, PG_DATABASE, PG_USER, PG_PASSWORD (+ PG_PORT, PG_SSLMODE)."""
        return cls(
            host=os.environ["PG_HOST"],
            database=os.environ["PG_DATABASE"],
            user=os.environ["PG_USER"],
            password=os.environ["PG_PASSWORD"],
            port=int(os.getenv("PG_PORT", "5432")),
            sslmode=os.getenv("PG_SSLMODE") or None,
        )
