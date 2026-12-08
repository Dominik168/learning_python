"""Lekce 06 -- logging misto print() (referencni reseni).

Pravidla z produkce
-------------------
* nikdy ``print()`` -- ``logging`` ma urovne, casove razitko, nazev modulu a jde vypnout/presmerovat,
* knihovni kod si logger jen VEZME (``logging.getLogger(__name__)``), NEkonfiguruje ho;
  handlery a format nastavuje az aplikace (entrypoint jobu),
* lenive formatovani: ``logger.info("Loaded %d rows", n)`` misto f-stringu -- text se slozi,
  jen kdyz se zprava opravdu vypise,
* ``logger.exception(...)`` uvnitr ``except`` prida traceback,
* logger jde injektovat (DI) -> v testu ``MagicMock`` nebo pytest fixture ``caplog``.
"""

from __future__ import annotations

import functools
import logging
import time
from collections.abc import Callable, MutableMapping
from decimal import Decimal, InvalidOperation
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
    return logging.getLogger(name)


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
    handler = logging.StreamHandler(stream)
    handler.setLevel(level)
    handler.setFormatter(logging.Formatter(fmt))
    return handler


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
    for existing in list(logger.handlers):  # list(...) = kopie, z originalu behem cyklu mazeme
        if getattr(existing, _MANAGED_ATTR, False):
            logger.removeHandler(existing)
    handler = create_stream_handler(stream, level, fmt)
    setattr(handler, _MANAGED_ATTR, True)
    logger.addHandler(handler)
    logger.setLevel(level)
    logger.propagate = False
    return logger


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
        self._logger = logger or logging.getLogger(__name__)

    @property
    def logger(self) -> logging.Logger:
        """Pouzity logger (read-only)."""
        return self._logger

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
        self._logger.info("Processing %d records", len(records))
        valid: list[dict[str, Any]] = []
        for record in records:
            transaction_id = record.get("transaction_id")
            raw_amount = record.get("amount")
            if raw_amount is None or str(raw_amount).strip() == "":
                self._logger.warning("Skipping record %s: missing amount", transaction_id)
                continue
            try:
                amount = Decimal(str(raw_amount).strip())
            except InvalidOperation:
                self._logger.error("Skipping record %s: invalid amount %r", transaction_id, raw_amount)
                continue
            self._logger.debug("Record %s OK", transaction_id)
            valid.append({**record, "amount": amount})
        self._logger.info("Processed %d records, skipped %d", len(valid), len(records) - len(valid))
        return valid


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

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            name = func.__name__
            logger.info("Starting %s", name)
            start = time.perf_counter()
            try:
                result = func(*args, **kwargs)
            except Exception:
                logger.exception("Failed %s", name)  # = logger.error(..., exc_info=True)
                raise  # vyjimku NEpolykame, jen ji zalogujeme
            logger.info("Finished %s in %.3f s", name, time.perf_counter() - start)
            return result

        return wrapper

    return decorator


class RunContextAdapter(logging.LoggerAdapter):
    """Adapter, ktery pred kazdou zpravu prida ``[run_id=...]`` (jako job run ID v Databricks).

    Examples
    --------
    >>> log = RunContextAdapter(logging.getLogger("job"), {"run_id": "42"})
    >>> log.info("Loaded %d rows", 10)   # -> "[run_id=42] Loaded 10 rows"   # doctest: +SKIP
    """

    def process(self, msg: Any, kwargs: MutableMapping[str, Any]) -> tuple[Any, MutableMapping[str, Any]]:
        """Upravi zpravu pred predanim loggeru. ``self.extra`` je slovnik z konstruktoru."""
        return f"[run_id={self.extra['run_id']}] {msg}", kwargs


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
    return RunContextAdapter(logging.getLogger(name), {"run_id": run_id})
