import logging
# ^ standardní knihovna pro logování - DEBUG/INFO/WARNING/ERROR místo print()

from abc import ABC, abstractmethod
# ^ ABC = "Abstract Base Class", rodičovská třída, co zabrání vytvoření
#   objektu bez doplněných abstraktních metod
# ^ abstractmethod = dekorátor, kterým označíš metodu jako "musí ji
#   doplnit každá child třída"

from typing import TYPE_CHECKING, Optional
# ^ TYPE_CHECKING = speciální konstanta, co je True JEN pro nástroje jako
#   mypy/IDE, ale False za běhu programu - proto se blok pod ní nikdy
#   reálně nespustí, jen "existuje" pro účely type hintů
# ^ Optional = type hint "buď tenhle typ, nebo None" (Optional[X] = X | None)

if TYPE_CHECKING:  # pragma: no cover
    # ^ tenhle blok se spustí JEN při statické analýze (IDE, mypy), NIKDY
    #   za běhu - proto uvnitř klidně importuješ PySpark věci, aniž by
    #   modul vyžadoval PySpark nainstalovaný, aby šel vůbec načíst
    from pyspark.sql import DataFrame, SparkSession
    # ^ DataFrame, SparkSession - typy, co použiješ jen v type hintech (v uvozovkách)
    from config import SourceConfig
    # ^ SourceConfig - tvůj vlastní dataclass z config.py, taky jen pro type hint

logger = logging.getLogger(__name__)
# ^ vytvoří (nebo najde existující) logger pojmenovaný podle TOHOTO modulu
#   (__name__ je vždy "jméno aktuálního souboru/modulu")
# ^ je to NA ÚROVNI MODULU (bez odsazení) - proto ho pak metody uvnitř
#   třídy můžou používat, aniž by ho měly jako svůj atribut

class BaseLoader(ABC):
    """Abstraktní base class pro všechny loadery v tomhle projektu."""
    def __init__(self, spark: "SparkSession") -> None:
        self.spark = spark
        self.config = None  # Placeholder, child classes should set this appropriately

    def configure(self, config): 
      if config.path == "":
            raise ValueError(f"[{config.source_name}] path must not be empty")
      self.config = config
      return self 