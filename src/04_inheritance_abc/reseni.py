"""Lekce 04 -- dedicnost, ABC, @abstractmethod, Template Method (referencni reseni).

Tohle je "loader pattern" z produkcnich repozitaru, jen bez Sparku (pracujeme
s ``list[dict]``), aby vynikla samotna OOP struktura:

* :class:`BaseExtractor` (ABC) definuje KOSTRU algoritmu v :meth:`BaseExtractor.run`
  -- to je *Template Method*. Poradi kroku je pevne dane v predkovi.
* Podtridy MUSI doplnit abstraktni krok :meth:`extract` a MOHOU prepsat "hooky"
  :meth:`validate` a :meth:`transform`.
* Kod, ktery extraktory pouziva (:func:`run_all`), zna jen rozhrani predka -- polymorfismus.

Analogie z Databricks: ``run()`` je jako job s pevnymi tasky (extract -> validate ->
transform), kazdy zdroj si jen "doplni" svuj notebook pro task extract.
"""

from __future__ import annotations

import csv
from abc import ABC, abstractmethod
from collections.abc import Iterable
from pathlib import Path
from typing import Any, ClassVar

Record = dict[str, Any]  # type alias -- kratsi a citelnejsi anotace


class ExtractionError(Exception):
    """Zdroj nejde nacist (napr. chybi soubor). Vlastni vyjimka = volajici ji muze cilene chytat."""


class BaseExtractor(ABC):
    """Abstraktni predek vsech extraktoru.

    Parameters
    ----------
    source_name : str
        Nazev zdroje; nesmi byt prazdny. Prida se ke kazdemu zaznamu jako ``_source``.

    Attributes
    ----------
    required_fields : ClassVar[tuple[str, ...]]
        Pole, ktera musi mit kazdy zaznam neprazdna. Podtridy ho prepisuji na urovni tridy.

    Raises
    ------
    ValueError
        Pro prazdny ``source_name``.
    """

    required_fields: ClassVar[tuple[str, ...]] = ()

    def __init__(self, source_name: str) -> None:
        if not source_name:
            raise ValueError("source_name must not be empty")
        self._source_name = source_name

    @property
    def source_name(self) -> str:
        """Nazev zdroje (read-only)."""
        return self._source_name

    @abstractmethod
    def extract(self) -> list[Record]:
        """Nacte surove zaznamy. KAZDA podtrida to musi implementovat.

        Dokud podtrida tuto metodu neimplementuje, nejde vytvorit jeji instance
        (``TypeError: Can't instantiate abstract class ...``).
        """

    @staticmethod
    def _is_blank(value: object) -> bool:
        return value is None or (isinstance(value, str) and not value.strip())

    def validate(self, records: list[Record]) -> list[Record]:
        """Hook: ponecha jen zaznamy, ktere maji vsechna :attr:`required_fields` neprazdna.

        Prazdna hodnota = chybejici klic, ``None`` nebo string jen z mezer.
        """
        return [
            record
            for record in records
            if all(not self._is_blank(record.get(field_name)) for field_name in self.required_fields)
        ]

    def transform(self, records: list[Record]) -> list[Record]:
        """Hook: vychozi implementace nic nemeni (vraci novy seznam). Podtridy mohou prepsat."""
        return list(records)

    def run(self) -> list[Record]:
        """TEMPLATE METHOD: ``extract -> validate -> transform -> pridani _source``.

        Podtridy tuto metodu NEprepisuji -- meni jen jednotlive kroky.

        Returns
        -------
        list[Record]
            Zpracovane zaznamy, kazdy s klicem ``"_source"``.
        """
        records = self.extract()
        valid = self.validate(records)
        transformed = self.transform(valid)
        return [{**record, "_source": self.source_name} for record in transformed]


class InMemoryExtractor(BaseExtractor):
    """Extraktor nad daty v pameti (typicky pro testy a dema).

    Parameters
    ----------
    source_name : str
        Nazev zdroje.
    records : list[Record]
        Zaznamy; ulozi se jejich kopie (zmena vstupu extraktor neovlivni).
    """

    required_fields = ("transaction_id", "amount")

    def __init__(self, source_name: str, records: list[Record]) -> None:
        super().__init__(source_name)  # nech predka udelat svou cast (validace + ulozeni jmena)
        self._records = [dict(record) for record in records]

    def extract(self) -> list[Record]:
        """Vrati kopie ulozenych zaznamu."""
        return [dict(record) for record in self._records]


class CsvFileExtractor(BaseExtractor):
    """Extraktor CSV souboru (hlavicka v prvnim radku, vse jako string).

    Parameters
    ----------
    source_name : str
        Nazev zdroje.
    path : Path | str
        Cesta k souboru.
    delimiter : str, optional
        Oddelovac sloupcu. Default ``","``.
    """

    required_fields = ("transaction_id", "store_id", "amount")

    def __init__(self, source_name: str, path: Path | str, delimiter: str = ",") -> None:
        super().__init__(source_name)
        self._path = Path(path)
        self._delimiter = delimiter

    def extract(self) -> list[Record]:
        """Nacte soubor pres :class:`csv.DictReader`.

        Raises
        ------
        ExtractionError
            Kdyz soubor neexistuje.
        """
        if not self._path.exists():
            raise ExtractionError(f"File not found: {self._path}")
        with self._path.open(newline="", encoding="utf-8") as handle:
            return list(csv.DictReader(handle, delimiter=self._delimiter))


class NormalizingCsvExtractor(CsvFileExtractor):
    """CSV extraktor, ktery navic orezava mezery a ``store_id`` prevadi na mala pismena.

    Prepisuje JEN hook :meth:`transform`; ``__init__``, ``extract`` i ``run`` dedi.
    """

    def transform(self, records: list[Record]) -> list[Record]:
        """Nejdriv zavola ``super().transform`` (zachova chovani predka), pak normalizuje."""
        records = super().transform(records)
        normalized: list[Record] = []
        for record in records:
            clean = {key: value.strip() if isinstance(value, str) else value for key, value in record.items()}
            clean["store_id"] = clean["store_id"].lower()
            normalized.append(clean)
        return normalized


def run_all(extractors: Iterable[BaseExtractor]) -> dict[str, int]:
    """Spusti vsechny extraktory a vrati pocet zaznamu podle zdroje.

    Funkce zna jen rozhrani :class:`BaseExtractor` (``source_name``, ``run()``),
    nezajima ji, jestli jde o CSV, pamet nebo mock -- to je polymorfismus.

    Parameters
    ----------
    extractors : Iterable[BaseExtractor]
        Libovolne extraktory.

    Returns
    -------
    dict[str, int]
        ``{source_name: pocet_zaznamu}``.

    Raises
    ------
    ValueError
        Kdyz se nazev zdroje opakuje.
    """
    counts: dict[str, int] = {}
    for extractor in extractors:
        if extractor.source_name in counts:
            raise ValueError(f"Duplicate source_name: {extractor.source_name}")
        counts[extractor.source_name] = len(extractor.run())
    return counts
