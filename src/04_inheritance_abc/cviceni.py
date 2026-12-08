"""Lekce 04 -- dedicnost, ABC, @abstractmethod, Template Method (CVICENI).

Dopis tela tak, aby prosly testy::

    pytest tests/exercises/test_04_inheritance_abc.py -v

Doporucene poradi: BaseExtractor (__init__, source_name, extract, validate, transform, run)
-> InMemoryExtractor -> CsvFileExtractor -> NormalizingCsvExtractor -> run_all.
Teorie: ``theory/04_inheritance_abc.html``.
"""

from __future__ import annotations

import csv  # noqa: F401
from abc import ABC, abstractmethod  # noqa: F401
from collections.abc import Iterable
from pathlib import Path
from typing import Any, ClassVar

Record = dict[str, Any]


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
        raise NotImplementedError("BaseExtractor.__init__")

    @property
    def source_name(self) -> str:
        """Nazev zdroje (read-only)."""
        raise NotImplementedError("BaseExtractor.source_name")

    def extract(self) -> list[Record]:
        """Nacte surove zaznamy. KAZDA podtrida to musi implementovat.

        Dokud podtrida tuto metodu neimplementuje, nejde vytvorit jeji instance
        (``TypeError: Can't instantiate abstract class ...``).
        """
        # NAPOVEDA 1: tahle metoda nema telo -- ma byt ABSTRAKTNI. Ktery dekorator to zaridi?
        # NAPOVEDA 2: az pridas dekorator, staci jako telo jen docstring (tento raise smaz).
        raise NotImplementedError("BaseExtractor.extract")

    @staticmethod
    def _is_blank(value: object) -> bool:
        # NAPOVEDA: None, nebo string, ktery je po strip() prazdny
        raise NotImplementedError("BaseExtractor._is_blank")

    def validate(self, records: list[Record]) -> list[Record]:
        """Hook: ponecha jen zaznamy, ktere maji vsechna :attr:`required_fields` neprazdna.

        Prazdna hodnota = chybejici klic, ``None`` nebo string jen z mezer.
        """
        # NAPOVEDA: list comprehension + all(...) pres self.required_fields; record.get(...)
        raise NotImplementedError("BaseExtractor.validate")

    def transform(self, records: list[Record]) -> list[Record]:
        """Hook: vychozi implementace nic nemeni (vraci novy seznam). Podtridy mohou prepsat."""
        raise NotImplementedError("BaseExtractor.transform")

    def run(self) -> list[Record]:
        """TEMPLATE METHOD: ``extract -> validate -> transform -> pridani _source``.

        Podtridy tuto metodu NEprepisuji -- meni jen jednotlive kroky.

        Returns
        -------
        list[Record]
            Zpracovane zaznamy, kazdy s klicem ``"_source"``.
        """
        # NAPOVEDA 1: volej kroky pres self.<metoda>(...) -- diky tomu se zavola verze z PODTRIDY.
        # NAPOVEDA 2: {**record, "_source": ...} vytvori novy dict s pridanym klicem.
        raise NotImplementedError("BaseExtractor.run")


class InMemoryExtractor(BaseExtractor):
    """Extraktor nad daty v pameti (typicky pro testy a dema).

    Parameters
    ----------
    source_name : str
        Nazev zdroje.
    records : list[Record]
        Zaznamy; ulozi se jejich kopie (zmena vstupu extraktor neovlivni).
    """

    # NAPOVEDA: prepis required_fields na urovni tridy (viz testy, ktera pole).

    def __init__(self, source_name: str, records: list[Record]) -> None:
        # NAPOVEDA: nejdriv super().__init__(...), pak si uloz kopie zaznamu.
        raise NotImplementedError("InMemoryExtractor.__init__")

    def extract(self) -> list[Record]:
        """Vrati kopie ulozenych zaznamu."""
        raise NotImplementedError("InMemoryExtractor.extract")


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

    # NAPOVEDA: required_fields pro CSV

    def __init__(self, source_name: str, path: Path | str, delimiter: str = ",") -> None:
        raise NotImplementedError("CsvFileExtractor.__init__")

    def extract(self) -> list[Record]:
        """Nacte soubor pres :class:`csv.DictReader`.

        Raises
        ------
        ExtractionError
            Kdyz soubor neexistuje.
        """
        # NAPOVEDA 1: Path.exists()
        # NAPOVEDA 2: with self._path.open(newline="", encoding="utf-8") as handle: ...
        raise NotImplementedError("CsvFileExtractor.extract")


class NormalizingCsvExtractor(CsvFileExtractor):
    """CSV extraktor, ktery navic orezava mezery a ``store_id`` prevadi na mala pismena.

    Prepisuje JEN hook :meth:`transform`; ``__init__``, ``extract`` i ``run`` dedi.
    """

    def transform(self, records: list[Record]) -> list[Record]:
        """Nejdriv zavola ``super().transform`` (zachova chovani predka), pak normalizuje."""
        raise NotImplementedError("NormalizingCsvExtractor.transform")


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
    raise NotImplementedError("run_all")
