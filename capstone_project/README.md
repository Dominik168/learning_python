# Capstone: Multi-Store Sales Ingestion Pipeline

> **Nevíš, kde začít?** Otevři `guide/guide.html` v prohlížeči — je to
> krok-za-krokem průvodce (bez hotového kódu, jen cíl + nápověda u
> každého kroku), který tenhle README doplňuje.

Tenhle projekt je **na rozdíl od lekcí v `learning_python/src` bez řešení** — dostáváš
zadání, kostru s TODO, ukázková data a **hotové testy**. Tvůj úkol je
naimplementovat kód tak, aby všechny testy prošly. Přesně takhle vypadá
reálná práce: dostaneš spec + existující test suite, musíš to sám/sama
naprogramovat.

## Zadání (přečti si to jako reálný task)

Dvě prodejny (Praha a Berlín) posílají denní tržby jako CSV soubory.
Každý soubor má lokální časové razítko (bez timezone info) — Praha v
`Europe/Prague`, Berlín v `Europe/Berlin`. Někdy chybí cena (`amount`)
u řádku — takový řádek je neplatný a musí se zahodit (s WARNING logem).

**Tvůj úkol:** postav pipeline, co:
1. Načte oba CSV soubory (`data/store_prague.csv`, `data/store_berlin.csv`).
2. Zahodí neplatné řádky (chybějící `amount`), zaloguje kolik.
3. Převede časy na UTC.
4. Zvaliduje, že výsledná data mají očekávané sloupce.
5. Spojí oba zdroje do jednoho DataFrame, přidá sloupec `ingested_at`.
6. Umí spočítat souhrn tržeb (`total_amount`, `num_transactions`) za
   každý produkt napříč OBĚMA prodejnami.

## Architektura — co je připravené, co je tvoje práce

| Soubor | Stav | Co obsahuje |
|---|---|---|
| `config.py` | ✅ HOTOVO | `SourceConfig` dataclass — konfigurace jednoho zdroje |
| `loaders/base_loader.py` | 🚧 TVOJE PRÁCE | `BaseLoader(ABC)` — Template Method kostra |
| `loaders/csv_loader.py` | 🚧 TVOJE PRÁCE | `CsvLoader(BaseLoader)` — čtení CSV, filtrování neplatných řádků |
| `pipeline.py` | 🚧 TVOJE PRÁCE | `run_pipeline()`, `aggregate_sales_by_product()` |
| `tests/` | ✅ HOTOVO (spec) | Testy, co MUSÍ projít — nepřepisuj je |
| `data/*.csv` | ✅ HOTOVO | Ukázková data |

Otevři soubory v pořadí `base_loader.py` → `csv_loader.py` → `pipeline.py`
— každý staví na tom předchozím, přesně jak jsi zvyklý/á z lekcí v `learning_python`.

## Jak se ověřit

```bash
pip install -e ".[dev,spark]"   # potřebuješ i Javu 11/17/21 nainstalovanou lokálně

pytest tests/ -v                          # spustí všechny testy
pytest tests/test_base_loader.py -v       # jen jeden soubor najednou
python3 check_progress.py                  # rychlý přehled, kolik testů prochází
```

Na začátku uvidíš **9 failed, 3 passed** (ty 3 testují věci, co jsou
nezávislé na tvé implementaci). Cíl je dostat se na **12 passed**.

## Nápovědy — kde hledat, když se zaseknu

Každá metoda v `base_loader.py`/`csv_loader.py`/`pipeline.py` má v
docstringu krokovaný postup ("Nápověda — krok za krokem"), co přesně
napsat. Pokud si nejsi jistý/á konceptem, na který nápověda odkazuje,
vrať se do `learning_python/theory`:

- **ABC, Template Method** → lekce `04_inheritance_abc`
- **PySpark transformace (`withColumn`, `filter`, `groupBy`, `union`)** → lekce `03_pyspark_transformations`
- **UTC konverze, `F.to_utc_timestamp`** → lekce `05_timezones`
- **Logging, `logger.warning`** → `06_logging`
- **`@dataclass`, mutable default past** → `00_datatypes`, `01b_classes_basics`

## Databáze (PostgreSQL) — 4. krok

Po `pipeline.py` přibývá `sink.py` (`write_table`, `read_table`): výsledek pipeline se uloží do externí
PostgreSQL přes Spark JDBC. `config.py` obsahuje hotový `JdbcConfig`, `run_pipeline.py` je hotový spouštěc
(`python run_pipeline.py`) a testy jsou v `tests/test_sink.py` (označené `postgres`).

Testy se bez databáze **přeskočí**. Databázi pro lokální práci můžeš mít třemi způsoby:

- **Zdarma v cloudu** (Neon, Supabase) — nejjednodušší, když nemáš Docker; nastav `PG_SSLMODE=require`.
- **Docker:** `docker run -e POSTGRES_PASSWORD=capstone -e POSTGRES_USER=capstone -e POSTGRES_DB=capstone -p 5432:5432 postgres:16`
- **Lokální instalace** PostgreSQL.

Pak nastav proměnné (PowerShell) a spusť testy:

```powershell
$env:PG_HOST="localhost"; $env:PG_DATABASE="capstone"; $env:PG_USER="capstone"; $env:PG_PASSWORD="capstone"
pytest tests/test_sink.py -v
```

Spark si JDBC driver stáhne při prvním startu (potřebuje internet).

## GitHub Actions

V kořeni repa jsou workflow v `.github/workflows/`: `ci.yml` spouští testy capstonu s Postgres service containerem
(informativní, dokud není hotový) a `scheduled-pipeline.yml` spouští `run_pipeline.py` podle rozvrhu — zapneš ho
proměnnou repa `ENABLE_SCHEDULED_PIPELINE=true`, až capstone dokončíš.

## Co dělat, když testy padají na neočekávané chybě

1. Přečti si CELOU chybovou hlášku, ne jen poslední řádek — pytest
   ukáže přesně, na kterém řádku a s jakou hodnotou to spadlo.
2. Zkontroluj, že jsi dodržel/a přesné pořadí kroků v docstringu
   (hlavně u `run()` v `base_loader.py` — pořadí volání tam je klíčové).
3. Spusť JEN ten jeden padající test (`pytest tests/test_x.py::test_y -v`),
   ne celou sadu — je to rychlejší iterace.
4. Přidej si dočasně `print()`/`df.show()` do svého kódu, ať vidíš, co se
   uvnitř skutečně děje — pak to zase smaž, než to považuješ za hotové.

## Až budeš mít 12/12 zelených

Zkus si rozšíření navíc (žádné testy pro to nejsou — je to na tobě
navrhnout i ověřit):
- Přidej třetí zdroj (`data/store_vienna.csv`, timezone `Europe/Vienna`)
  a uprav `run_pipeline` volání v `tests/test_pipeline.py` (nebo si napiš
  vlastní test) — ověř, že tvůj kód škáluje na víc zdrojů beze změny.
- Přidej `TableNameLoader`-styl alternativu — třeba `JsonLoader(BaseLoader)`,
  co čte JSON místo CSV, a napiš k němu vlastní testy.
- Zkus přidat `retry` logiku do `run()` (dekorátor `retry` z lekce `08_advanced_python`)
  — co když `load_source_data()` občas selže?
