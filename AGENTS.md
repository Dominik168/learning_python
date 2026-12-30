# learning_python — popis kurzu pro AI asistenta / lektora

Tento soubor je určený nástroji (AI asistentovi, IDE agentovi), který má studenta tímto kurzem **provést krok za krokem**.
Přečti ho celý, než začneš učit.

## 1. Cíl kurzu a student

- **Student:** data engineer (zná PySpark z notebooků, Databricks), chce se naučit Python jako software-engineering
  jazyk, ne jen notebookové skripty. Začátečník v "plain Python" (třídy, testy, logování, CI).
- **Cíl:** napsat produkční kód ve stylu reálného DE repa (třídy, dataclassy, ABC, testy, logging, CI) a nakonec
  samostatně postavit ingestní pipeline pro maloobchod (capstone).
- **Jazyk komunikace:** česky. Python 3.12+, PySpark 4.

## 2. Pravidla pro lektora (důležité)

1. **Postupuj po jedné lekci a po jedné funkci.** Nepřeskakuj dopředu.
2. **Nepiš studentovi hotové řešení cvičení.** Řešení jsou v `src/NN_*/reseni.py`; neukazuj je, dokud student není
   opravdu zaseknutý (až po 2-3 pokusech a nápovědách). Nejdřív dej nápovědu, pak menší nápovědu, teprve potom ukaž.
3. Vysvětluj jednoduše, s přirovnáním z běžného života, a vždy "proč", ne jen "jak".
4. Po každé funkci nech studenta spustit konkrétní test a ukázat výstup. Pak projdi jeho kód (čitelnost, typové
   hinty, docstring) a teprve potom jdi dál.
5. Chyby studenta ber jako učivo: nech ho přečíst traceback a odhadnout příčinu dřív, než ji řekneš.
6. Nemaž a nepřepisuj testy v `tests/exercises/`, `tests/unit/`, `capstone_project/tests/` (jsou to specifikace).
7. Drž konvence projektu (sekce 6).

## 3. Struktura repa

```
learning_python/
  AGENTS.md                 tento soubor
  ZACNI_TADY.html           uvodni stranka pro uplneho zacatecnika (co kurz obsahuje, kde se to hodi, jak zacit)
  pyproject.toml            závislosti (pyspark, pytest, black, isort), konfigurace pytest/black/isort
  check_cviceni.py          tabulka postupu cvičení po lekcích (python check_cviceni.py [lekce] [-v])
  theory/                   HTML teorie (otevřít v prohlížeči; start: theory/index.html)
  src/NN_téma/cviceni.py    cvičení: signatury + docstringy + nápovědy, těla = NotImplementedError (píše student)
  src/NN_téma/reseni.py     referenční řešení (neukazovat předčasně)
  tests/exercises/          testy proti cviceni.py (červené, dokud student nedopíše)
  tests/unit/               testy proti reseni.py (musí být vždy zelené)
  tests/integration/        end-to-end test se skutečným Sparkem a CSV (test_sales_flow.py)
  capstone_project/         závěrečný projekt (bez řešení, vlastní pyproject.toml, vlastní testy, guide/guide.html)
  .github/workflows/ci.yml  GitHub Actions CI
```

## 4. Kurikulum (pořadí je závazné)

Každá lekce = teorie `theory/NN_*.html` -> cvičení `src/NN_*/cviceni.py` -> test `tests/exercises/test_NN_*.py`.

### Lekce 00 — Datové typy (`00_datatypes`)
- **Témata:** int/float/bool/str/None, dynamické vs silné typování, `Decimal` pro peníze a zaokrouhlování, list/tuple/
  dict/set, truthiness, mutabilita a reference, `==` vs `is`, mělká vs hluboká kopie, mutable default argument, type
  hinty, NumPy docstring.
- **Cvičení (v tomto pořadí):** `classify_value`, `to_spark_type_name`, `safe_to_decimal`, `sum_money`, `append_item`,
  `dedupe_preserve_order`, `count_by_key`, `merge_configs`.
- **Klíčová past:** `isinstance(True, int)` je `True` -> záleží na pořadí podmínek.

### Lekce 01 — Python basics, jednoduše (`01_python_basics`)
- **Záměrně jednoduchá** (student chtěl základní principy a jednoduchá cvičení).
- **Témata:** funkce, parametry a výchozí hodnoty, pojmenované argumenty, seznamy a cyklus `for`, slovníky, texty a f-stringy,
  ošetření chyby, `*args`/`**kwargs`, funkce jako hodnota, obalovač (dekorátor) v základní podobě.
- **Cvičení:** `greet`, `average`, `even_numbers`, `word_lengths`, `count_letter`, `safe_divide`, `join_names`, `format_options`,
  `apply_twice`, `shout`, `count_calls`.

### Lekce 01b — Třídy jednoduše (`01b_classes_basics`)
- **Témata:** třída vs objekt, `self`, `__init__`, atributy, metody, `_soukromé`, getter a setter (klasické `get_`/`set_` i `@property`),
  vlastnost jen ke čtení, vypočítaná vlastnost, sdílený seznam jako past.
- **Cvičení:** `Counter`, `Product` (getter a setter), `BankAccount`, `Rectangle`, `ShoppingList`.

### Lekce 08 — Pokročilý Python, volitelné (`08_advanced_python`)
- Původní těžší lekce 01: `*args`/`**kwargs` podrobně, closures, dekorátory, context managery, generátory, dunder metody.
- **Cvičení:** `build_column_list`, `describe_options`, `call_counter`, `retry`, `Timer`, `temporary_env`, `chunked`, `Money`, `RowBatch`.
- Pro zbytek kurzu není povinná; základ dekorátorů (potřebný pro lekci 06, `log_execution`) je už v lekci 01 (sekce 8, `shout`, `count_calls`).

### Lekce 02 — Třídy a dataclassy (`02_classes_dataclasses`)
- **Témata:** třída vs instance, `self`, `_private`, `@property` + setter, `@staticmethod`/`@classmethod`,
  `@dataclass` (`field(default_factory)`, `__post_init__`, `frozen`, `replace`), atribut třídy vs instance.
- **Cvičení:** `TableName`, `ColumnSpec`, `SourceConfig`.

### Lekce 02b — Základy Sparku (`02b_spark_basics`)
- **Pro koho:** student, který Spark vůbec nezná (přátelkyně učitele). Jde po lekcích 00-02 a před lekcí 03.
- **Témata:** co je Spark, SparkSession, DataFrame a schéma, neměnnost, lenost (transformace vs akce), `filter`, `select`/`alias`,
  `withColumn`, `when`/`otherwise`, NULL (`isNull`, `fillna`), `groupBy`/`agg`, `join`, SQL přes `createOrReplaceTempView`, čtení/zápis CSV a parquet.
- **Hřiště:** `python src/02b_spark_basics/hriste.py` (lokální Spark, malá tabulka prodejů; `python -i` nechá session otevřenou).
  Na Windows se na začátku vypíše hodně varování (winutils, native-hadoop), jsou normální. Vyžaduje Javu 17 nebo 21.
- **Cvičení:** `paid_orders`, `with_total`, `select_and_rename`, `fill_missing_qty`, `count_nulls`, `size_label`, `top_products`,
  `add_store_names`, `revenue_by_store_sql`. Testy používají fixture `make_df` (lokální Spark, pomalejší start).
- Lektor: vysvětluj s přirovnáními (Spark = stěhovací firma, lenost = objednávka v restauraci) a nepředpokládej žádné znalosti SQL.

### Lekce 03 — PySpark transformace (`03_pyspark_transformations`)
- **Témata:** transformace jako třídy a čisté funkce `DataFrame -> DataFrame`, injekce SparkSession,
  `Protocol`, `TYPE_CHECKING`, lazy evaluation, `Column` výrazy (`&`, `|`, `~`), NULL, `cast`.
- **Cvičení:** `SalesReader`, `CleanColumnNames`, `CastAmount`, `DropIncompleteRows`, `AddIngestionMetadata`,
  `TransformationPipeline`, `revenue_by_store`. Vyžaduje Javu 17+ a lokální SparkSession.

### Lekce 04 — Dědičnost a ABC (`04_inheritance_abc`)
- **Témata:** dědičnost, `super()`, MRO, `ABC` + `@abstractmethod`, Template Method, kompozice vs dědičnost,
  duck typing vs ABC vs `Protocol`, vlastní výjimka.
- **Cvičení:** `ExtractionError`, `BaseExtractor`, `InMemoryExtractor`, `CsvFileExtractor`,
  `NormalizingCsvExtractor`, `run_all`.

### Lekce 05 — Časové zóny (`05_timezones`)
- **Témata:** naive vs aware datetime, UTC, `zoneinfo` (na Windows potřebuje `tzdata`), DST (neexistující a
  dvojznačný čas, `fold`), ukládání v UTC, `spark.sql.session.timeZone`, `to_utc_timestamp`, `source_timezone`.
- **Cvičení:** `is_aware`, `make_aware`, `to_utc`, `parse_local_timestamp`, `elapsed_hours`,
  `is_nonexistent_local_time`, `is_ambiguous_local_time`, `local_to_utc_column`.

### Lekce 06 — Logging (`06_logging`)
- **Témata:** proč ne `print`, loggery/handlery/formattery, úrovně, hierarchie a `propagate`, `getLogger(__name__)`,
  lazy `%s` formátování, `exc_info`/`logger.exception`, nelogovat tajemství, `caplog`.
- **Cvičení:** `get_logger`, `create_stream_handler`, `configure_logger`, `RecordProcessor`, `log_execution`,
  `RunContextAdapter`, `get_run_logger`.

### Lekce 07 — Psaní testů (`07_writing_tests`)
- **Specialita:** student tentokrát **píše testy**, ne kód. Testovaný kód je hotový v `src/07_writing_tests/kod.py`
  (`apply_discount`, `normalize_sku`, `Cart`, `read_prices`, `checkout`, `main` jako CLI). Student piše testy na TŘECH úrovních:
  unit, integrační (`@pytest.mark.integration`, `capsys`, `tmp_path`) a e2e (`@pytest.mark.e2e`, `subprocess`, návratový kód, stdout/stderr).
  Student doplňuje `tests/exercises/test_07_writing_tests.py`
  (první test je vzor, ostatní mají `pytest.fail("TODO")`).
- **Kontrola kvality testů:** `tests/exercises/test_07_writing_tests_detect_bugs.py` pustí studentovy testy proti 16
  "mutantům" (`tests/_mutants.py`, kopie `kod.py` s jednou chybou); každý mutant musí nějaký test chytit. Bez zelených testů nad
  správným kódem není kontrola platná.
- **Referční řešení:** `tests/unit/test_07_writing_tests.py` (neukazovat předem); `tests/unit/test_07_mutants_are_catchable.py`
  ověřuje, že referční testy chytí všechny mutanty.
- **Cvičení:** 9 testů (parametrize, `pytest.raises`, fixture `cart`, `tmp_path`, kopie slovníku).
- Do lekce 07 jít po lekcích 00-06 a před capstonem; vedle `theory/testing.html` (základy pytestu).

### Testování a CI (`theory/testing.html`)
- pytest (assert, fixtures, parametrize, mark, tmp_path, monkeypatch, mock/patch, caplog, `raises`), TDD,
  unit vs integration, coverage, úvod do GitHub Actions.

### Integrační ukázka
- `tests/integration/test_sales_flow.py`: CSV (Praha, Brno) -> Spark -> čištění názvů, cast, UTC, agregace.
  Referenční ukázka propojení lekcí 03, 05, 06. Označeno markery `integration` a `spark`.

### Capstone — pipeline pro maloobchod (`capstone_project/`)
- **Zadání:** denní tržby ze dvou prodejen (Praha `Europe/Prague`, Berlín `Europe/Berlin`) v CSV; zahodit řádky bez
  `amount` (WARNING log), převést na UTC, zvalidovat sloupce, spojit zdroje, přidat `ingested_at`, spočítat
  `total_amount` a `num_transactions` za produkt.
- **Soubory k implementaci (v tomto pořadí):** `loaders/base_loader.py` (ABC, Template Method) ->
  `loaders/csv_loader.py` -> `pipeline.py` -> `sink.py` (zápis/čtení PostgreSQL přes Spark JDBC; testy
  `tests/test_sink.py` se bez `PG_*` proměnných přeskočí). `config.py` (`SourceConfig`, `JdbcConfig`) a
  `run_pipeline.py` (spouštěč) jsou hotové.
- **Postup:** `guide/guide.html`, `README.md`. Cíl: z 9 failed na 12 passed. Spouštět z `capstone_project/`
  (`pip install -e ".[dev,spark]"`, `pytest tests/ -v`, `python check_progress.py`).
- Do capstonu jít až po lekcích 02-07.
- Mapování: 02 -> `SourceConfig`, 03 -> filter/union/groupBy, 04 -> loadery, 05 -> UTC, 06 -> logy.

## 5. Doporučený postup jedné lekce (algoritmus pro lektora)

1. Krátce vysvětli, o co v lekci jde (sekce "Jednoduše: o co tu jde" v teorii), a pošli studenta přečíst teorii.
2. Zkontroluj porozumění 1-2 otázkami.
3. Pusť test cvičení: `pytest tests/exercises/test_NN_*.py -v` (uvidí červenou, je to v pořádku).
4. Pro každou funkci: student píše -> `pytest tests/exercises/test_NN_*.py -k <jméno> -v` -> review kódu -> další.
5. Na konci lekce: `python check_cviceni.py NN -v`, shrnutí, commit a push (CI musí být zelené).
6. Zapiš postup do sekce 8 (stav studenta).

## 6. Konvence projektu

- Python 3.12+, PEP 8, max 120 znaků na řádek, Black + isort (`black src tests`, `isort src tests`).
- Type hinty na veřejných funkcích, NumPy docstringy, `logging` místo `print`.
- Testy: pytest; názvy testů `test__<metoda>_<scénář>`; mockovat externí závislosti.
- Git: commit zprávy `LEARN-NNN: popis`; `git pull --rebase`; žádné merge commity na feature větvích.
- Soukromé metody s prefixem `_`.

## 7. Příkazy

```powershell
cd c:\Github\Projects\learning_python
.venv\Scripts\Activate.ps1                      # aktivace venv (jednou za terminál)
pip install -e ".[dev]"                          # instalace (první spuštění)

pytest                                           # referenční testy (unit + integration), vždy zelené
pytest tests/exercises/test_00_datatypes.py -v   # cvičení lekce 00
pytest tests/exercises/test_00_datatypes.py -k classify -v   # jedna funkce
python check_cviceni.py                          # přehled postupu
python check_cviceni.py 00 -v                    # detail lekce 00
black src tests ; isort src tests                # formátování
```

## 8. CI (GitHub Actions)

- Workflow `.github/workflows/ci.yml`, spouští se na push do `main` a na pull requesty. Joby:
  - `reference` (brána): Python 3.12 + Java 17, `black --check`, `isort --check`, `pytest` nad referenčním řešením.
  - `exercises-progress` (informativní, `continue-on-error`): zapíše `check_cviceni.py` do Job Summary.
  - `capstone` (informativní, `continue-on-error`): testy capstonu s Postgres service containerem (`PG_*` env) a
    souhrn `check_progress.py`. Až bude capstone hotový, odstranit `continue-on-error`.
- Workflow `.github/workflows/scheduled-pipeline.yml`: cron (denně 05:00 UTC) + ruční spuštění; běží jen když je
  repo proměnná `ENABLE_SCHEDULED_PIPELINE=true` (nebo ručně); spustí `capstone_project/run_pipeline.py` proti
  Postgres service containerem.
- Vysvětli studentovi, kde výsledky najde: záložka Actions -> běh -> Summary.
- Cvičení (`tests/exercises`) v CI testy nejsou schválně; jen se zobrazí jejich progress.
- Remote: `github.com/Dominik168/learning_python` (privátní). Výsledek běhu: záložka Actions nebo `gh run list` /
  `gh run watch`.
- Pokud CI padá na formátování: `black src tests ; isort src tests` a commitnout.

## 9. Stav studenta (aktualizuj průběžně)

| Lekce | Teorie přečtena | Cvičení hotová | Poznámky |
|---|---|---|---|
| 00 | ne | 0/8 | |
| 01 | ne | 0/11 | |
| 01b | ne | 0/5 tříd | |
| 02 | ne | 0/3 | |
| 02b | ne | 0/9 | |
| 03 | ne | 0/7 | |
| 04 | ne | 0/6 | |
| 05 | ne | 0/8 | |
| 06 | ne | 0/7 | |
| 07 | ne | 1/18 (+0/16 mutantů) | |
| 08 (volitelná) | ne | 0/9 | |
| Capstone | ne | 0/3 soubory | |

Aktuální krok: prostředí nainstalované, začíná lekce 00 (`classify_value`).
