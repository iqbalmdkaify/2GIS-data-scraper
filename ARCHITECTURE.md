# Architecture Overview

## High-level flow

```
CLI args
   │
   ▼
main.py  ──►  Runner
                │
                ├──► Executor        (browser session + navigation)
                │    or NoOpExecutor (--dry_run)
                │       │
                │       └── page_source (HTML string)
                │
                ├──► Parser          (HTML → ColumnData)
                │
                └──► IO Handler      (ColumnData → CSV, HTML → snapshot)
```

1. `main.py` parses CLI arguments, initialises the logger, builds `IOHandler` and either `Executor` or `NoOpExecutor` (with `--dry_run`), and injects them into `Runner`.
2. `Runner` calls the executor to open a session and navigate to the search URL.
3. For each page, `Runner` reads `executor.page_source`, saves it as a debug snapshot through `IO Handler`, and passes it to `Parser`.
4. `Parser` extracts one entry per result card and returns a `ColumnData` object.
5. `Runner` passes `ColumnData` and the page number to `IO Handler`, which appends one CSV row per result card.
6. `Runner` instructs the executor to scroll and click to the next page, then repeats from step 3.

If `for_page` is passed to `Runner.run()`, only that page is parsed and written.

---

## Layer responsibilities

### `executor/`
Owns all Selenium interactions. No business logic lives here — only browser primitives.

- `ExecutorProtocol` — the contract `Runner` depends on; real and fake executors implement it
- `Executor` — Chrome implementation; `Options`/`Service` are injectable and default to `get_default_chrome_options()` / `get_default_chrome_service()`
- `NoOpExecutor` — dry-run executor that logs each action instead of opening a browser
- `create_session` / `quit_session` — Chrome WebDriver lifecycle
- `navigate`, `find`, `click_element`, `scroll_into_view`, `wait` — browser actions
- `XPATHS` — all DOM locators in one place; update here when the 2GIS UI changes

### `parser/`
Pure transformation layer. Receives an HTML string, returns structured data. No I/O, no Selenium.

- `get_structured_data(html_content)` → `ColumnData`
- `extract_address_val(card)` — reads the address from a result card using CSS selectors; handles both layouts (businesses with branches and single-location businesses)
- `_SELECTORS` — all CSS class names in one place; update here when the 2GIS markup changes

### `io_handler/`
Owns all file system writes.

- `IOHandlerProtocol` — the contract `Runner` depends on
- `write_csv_headers` — initialises the output CSV with `page, title, type, address, rating`
- `write_to_csv` — appends one page of results, tagging each row with its page number
- `write_snapshot` — writes raw page source to `tmp/temp.txt` for debugging

### `ioconfig/`
File locations and path helpers.

- `OUTPUT_FILE_LOC` — default CSV path (`data/raw.csv`); `data/` is created on import
- `TMP_FILE_LOC` — debug snapshot path (`tmp/temp.txt`)
- `normalize_path` — validates a path and normalises its case on Windows

### `runner/`
Orchestrator. Depends only on `ExecutorProtocol` and `IOHandlerProtocol`, so fakes can be injected in tests. Calls the layers above in the correct order. Contains pagination logic and error handling, but no parsing, no direct Selenium calls, no file I/O of its own.

### `utils/`
Shared infrastructure with no layer affiliation.

- `cli_parser` — argument definitions (`city_name`, `query_string`, `-o`, `-d/--dry_run`, `-l`)
- `loggers` — `basicConfig` wrapper; an invalid `-l` value warns on stderr and falls back to `INFO`
- `types` — `ColumnData`, `DataList`, `StrOrNull` type aliases
- `utils` — `build_search_query` URL builder

---

## Data types

```
StrOrNull   = str | Literal["null"]
DataList    = list[StrOrNull]

ColumnData:
    title:   DataList
    type:    DataList
    address: DataList
    rating:  DataList
```

The `page` column is not part of `ColumnData`; `IO Handler` adds it when writing each row.

---

## Repository layout

```
2GIS-data-scraper/
├── main.py                  # Entry point
├── executor/
│   ├── executor.py          # Executor, NoOpExecutor, ExecutorProtocol + XPATHS
│   └── __init__.py
├── parser/
│   ├── bs_parser.py         # BeautifulSoup parsing + _SELECTORS
│   └── __init__.py
├── io_handler/
│   ├── handler.py           # CSV + snapshot writes, IOHandlerProtocol
│   └── __init__.py
├── ioconfig/
│   ├── config.py            # Output/snapshot paths + normalize_path
│   └── __init__.py
├── runner/
│   ├── runner.py            # Orchestration + pagination loop
│   └── __init__.py
├── utils/
│   ├── cli_parser.py
│   ├── loggers.py
│   ├── types.py
│   ├── utils.py
│   └── __init__.py
├── tests/
│   ├── fakes.py             # FakeExecutor / FakeIOHandler for dry-run tests
│   ├── fixtures/            # Saved 2GIS result pages (page_1.html, page_2.html)
│   ├── test_parser.py
│   └── test_runner.py
├── data/                    # Git-ignored
│   └── raw.csv              # Scrape output (default path)
├── tmp/                     # Git-ignored
│   └── temp.txt             # Debug page-source snapshot (overwritten each page)
├── pyproject.toml           # Dependencies + Ruff config
├── uv.lock
└── README.md
```

---

## Selector maintenance

Two dictionaries own all target-site selectors. When the 2GIS UI changes class names or DOM structure, these are the only files that need updating:

| Dictionary | File | Used by |
|---|---|---|
| `_SELECTORS` | `parser/bs_parser.py` | BeautifulSoup (CSS classes) |
| `XPATHS` | `executor/executor.py` | Selenium (DOM locators) |
