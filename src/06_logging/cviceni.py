"""Lekce 06 -- logging misto print() (CVICENI).

Dopis tela tak, aby prosly testy::

    pytest tests/exercises/test_06_logging.py -v

Teorie: ``theory/06_logging.html``.
"""

from __future__ import annotations

import functools  # noqa: F401
import logging
import time  # noqa: F401
from collections.abc import Callable, MutableMapping
from decimal import Decimal, InvalidOperation  # noqa: F401
from typing import Any, TextIO

DEFAULT_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
_MANAGED_ATTR = "_managed_by_configure_logger"


def get_logger(name: str) -> logging.Logger:
    """Vrati logger pro knihovni kod -- bez handleru a bez nastavene urovne.

    Parameters
    ----------
    name : str
        Typicky ``__name__`` modulu -> hierarchie ``"pipeline.loaders.csv"``.

    Returns
    -------
    logging.Logger
        Stejny objekt pri kazdem volani se stejnym jmenem (logging si je cachuje).
    """
    # NAPOVEDA: jeden radek. Zadne addHandler / setLevel!
    raise NotImplementedError("get_logger")


def create_stream_handler(
    stream: TextIO, level: int = logging.INFO, fmt: str = DEFAULT_FORMAT
) -> logging.StreamHandler:
    """Vytvori handler, ktery zapisuje do ``stream`` (``sys.stdout``, soubor, ``io.StringIO``).

    Parameters
    ----------
    stream : TextIO
        Kam psat. Injektovane -> v testu ``io.StringIO``.
    level : int, optional
        Minimalni uroven, kterou handler propusti. Default ``logging.INFO``.
    fmt : str, optional
        Format zpravy. Default :data:`DEFAULT_FORMAT`.

    Returns
    -------
    logging.StreamHandler
        Nakonfigurovany handler.
    """
    # NAPOVEDA: logging.StreamHandler(stream), .setLevel(...), .setFormatter(logging.Formatter(fmt))
    raise NotImplementedError("create_stream_handler")


def configure_logger(
    logger: logging.Logger, stream: TextIO, level: int = logging.INFO, fmt: str = DEFAULT_FORMAT
) -> logging.Logger:
    """Nakonfiguruje logger pro APLIKACI. Opakovane volani NEduplikuje handlery.

    (Klasicka notebookova chyba: kazde spusteni bunky prida dalsi handler a kazda
    zprava se pak vypise 2x, 3x, ...)

    Parameters
    ----------
    logger : logging.Logger
        Logger ke konfiguraci.
    stream : TextIO
        Kam psat.
    level : int, optional
        Uroven loggeru i handleru. Default ``logging.INFO``.
    fmt : str, optional
        Format zpravy.

    Returns
    -------
    logging.Logger
        Tentyz logger (pro pohodlne ``log = configure_logger(...)``).

    Notes
    -----
    Handlery pridane drive touto funkci se odeberou; cizi handlery zustanou.
    ``propagate`` se vypne, aby zpravy nesly navic i do root loggeru (dvoji vypis).
    """
    # NAPOVEDA 1: jak poznas "svuj" handler? Oznac ho atributem: setattr(handler, _MANAGED_ATTR, True)
    # NAPOVEDA 2: pri mazani iteruj pres KOPII: for h in list(logger.handlers): ...
    # NAPOVEDA 3: nezapomen logger.setLevel(...) a logger.propagate = False
    raise NotImplementedError("configure_logger")


class RecordProcessor:
    """Validuje castky v zaznamech a loguje, co dela. Logger je injektovany.

    Parameters
    ----------
    logger : logging.Logger | None, optional
        Logger; default ``logging.getLogger(__name__)`` tohoto modulu.

    Notes
    -----
    Presne zpravy (testy je overuji, vsechny s lenivym ``%`` formatovanim)::

        INFO    "Processing %d records"                        (pocet vstupnich)
        WARNING "Skipping record %s: missing amount"           (transaction_id)
        ERROR   "Skipping record %s: invalid amount %r"        (transaction_id, hodnota)
        DEBUG   "Record %s OK"                                 (transaction_id)
        INFO    "Processed %d records, skipped %d"             (platnych, preskocenych)
    """

    def __init__(self, logger: logging.Logger | None = None) -> None:
        # NAPOVEDA: `a or b` vrati b, kdyz je a None.
        raise NotImplementedError("RecordProcessor.__init__")

    @property
    def logger(self) -> logging.Logger:
        """Pouzity logger (read-only)."""
        raise NotImplementedError("RecordProcessor.logger")

    def process(self, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Vrati jen zaznamy s platnou castkou; ``amount`` prevede na ``Decimal``.

        Parameters
        ----------
        records : list[dict[str, Any]]
            Zaznamy s klici ``transaction_id`` a ``amount``.

        Returns
        -------
        list[dict[str, Any]]
            Nove slovniky (vstup se nemeni) s ``amount`` typu ``Decimal``.
        """
        # NAPOVEDA 1: self._logger.info("Processing %d records", len(records))  <- ne f-string!
        # NAPOVEDA 2: Decimal("abc") -> InvalidOperation
        # NAPOVEDA 3: zadny print() -- test to kontroluje
        raise NotImplementedError("RecordProcessor.process")


def log_execution(logger: logging.Logger) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Dekorator (s parametrem), ktery zaloguje start, konec + dobu behu, pripadne selhani.

    Zpravy::

        INFO      "Starting %s"            (nazev funkce)
        INFO      "Finished %s in %.3f s"  (nazev funkce, sekundy)
        EXCEPTION "Failed %s"              (nazev funkce) -- uroven ERROR + traceback, vyjimka leti dal

    Parameters
    ----------
    logger : logging.Logger
        Kam logovat.

    Returns
    -------
    Callable
        Dekorator.
    """
    # NAPOVEDA 1: stejna 3-vrstva struktura jako retry() v lekci 08 (dekoratory).
    # NAPOVEDA 2: try/except Exception: logger.exception(...); raise
    raise NotImplementedError("log_execution")


class RunContextAdapter(logging.LoggerAdapter):
    """Adapter, ktery pred kazdou zpravu prida ``[run_id=...]`` (jako job run ID v Databricks).

    Examples
    --------
    >>> log = RunContextAdapter(logging.getLogger("job"), {"run_id": "42"})
    >>> log.info("Loaded %d rows", 10)   # -> "[run_id=42] Loaded 10 rows"   # doctest: +SKIP
    """

    def process(self, msg: Any, kwargs: MutableMapping[str, Any]) -> tuple[Any, MutableMapping[str, Any]]:
        """Upravi zpravu pred predanim loggeru. ``self.extra`` je slovnik z konstruktoru."""
        # NAPOVEDA: vrat dvojici (nova_zprava, kwargs)
        raise NotImplementedError("RunContextAdapter.process")


def get_run_logger(name: str, run_id: str) -> RunContextAdapter:
    """Vrati logger s kontextem behu.

    Parameters
    ----------
    name : str
        Nazev loggeru.
    run_id : str
        ID behu, ktere se prida ke kazde zprave.

    Returns
    -------
    RunContextAdapter
        Adapter obalujici ``logging.getLogger(name)``.
    """
    raise NotImplementedError("get_run_logger")
