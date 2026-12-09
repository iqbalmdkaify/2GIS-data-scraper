# 2GIS Data Scraper

Scrapes business listings from [2GIS](https://2gis.ru) by city and search query. Uses Selenium to drive Chrome through paginated search results and BeautifulSoup to extract structured data, outputting to CSV.

Extracted fields: `page`, `title`, `type`, `address`, `rating`.

---

## Requirements

- Python 3.11 (3.11.5 or newer)
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Google Chrome (latest)

ChromeDriver is managed automatically by Selenium — no manual download required.

---

## Setup

```bash
git clone https://github.com/iqbalmdkaify/2GIS-data-scraper.git
cd 2GIS-data-scraper

uv venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
uv sync                            # installs pinned dependencies from uv.lock
mkdir -p tmp                       # debug snapshot folder (not created automatically yet)
```

---

## Usage

```
python main.py <city_name> <query_string> [options]
```

### Arguments

| Argument | Type | Description |
|---|---|---|
| `city_name` | positional | City to search in (e.g. `moscow`) |
| `query_string` | positional | Search term (e.g. `coffee`) |
| `-o`, `--output_path` | optional | Output CSV path. Default: `./data/raw.csv` |
| `-d`, `--dry_run` | flag | Run without opening a browser; logs each step instead |
| `-l`, `--log` | optional | Log level: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`. Default: `INFO`. Invalid values fall back to `INFO` with a warning |

### Examples

```bash
# Basic
python main.py moscow coffee

# Custom output path
python main.py novosibirsk hotel -o ./data/hotels.csv

# With debug logging
python main.py almaty restaurant -l DEBUG

# Dry run (no browser)
python main.py moscow coffee -d
```

---

## Output

Results are written to `./data/raw.csv` (or the path set via `-o`), one row per business. A raw HTML snapshot of the current page is saved to `./tmp/temp.txt` during the run for debugging (overwritten on each page).

Example output:

| page | title | type | address | rating |
|---|---|---|---|---|
| 1 | Shokolad | Cafe | ul. Lenina 12 | 4.7 |
| 1 | Coffee House | Coffee shop | pr. Mira 5 | 4.3 |

---

## License

[Apache License 2.0](LICENSE.md)
