# Hossegor Image Scraper

A Python web scraper that crawls [Dick's Sand Bar](http://dicks-sand-bar.com) in Hossegor and collects image, download, and category links into JSON files.

## How it works

The scraper starts from the homepage, extracts links, and recursively visits new category pages. It classifies links into three buckets:

- **Images** — same-site links with image file extensions (stored in `data/images.json`)
- **Downloads** — same-site interface links under `/dsbinterface/` (stored in `data/downloads.json`)
- **Categories** — same-site HTML-like pages to crawl (stored in `data/categories.json`)

URLs are resolved relative to the page being parsed, normalized, and stripped of fragments and tracking parameters. External links, non-HTTP schemes, and non-page resources are not crawled. Visited pages are tracked in `data/main_categories.json`; failed pages remain pending so a later run can retry them. The loop continues until no new links are discovered.

Existing relative category and download paths in the JSON files remain supported. New state is written using that same format, while image URLs remain absolute.

## Setup

```bash
pip install -e '.[dev]'
```

## Usage

```bash
python main.py
```

Use a different output directory without changing the source configuration:

```bash
python main.py --data-dir /path/to/data
```

The homepage can also be overridden:

```bash
python main.py --homepage https://dicks-sand-bar.com --data-dir /path/to/data
```

## Configuration

Settings such as request timeout, delay between requests, retry count, retry backoff, checkpoint interval, and log level can be adjusted in `src/config.py`. Data is written through atomic file replacement, with periodic checkpoints during a crawl. The default data directory is resolved relative to the project rather than the caller's current working directory.

## Tests

```bash
pytest -q
```

## Project structure

```
main.py              Entry point and command-line options
src/
  config.py          Constants and configuration
  workflows.py       Crawling, retries, and checkpoints
  parsers.py         HTML parsing and URL resolution
  filters.py         Link classification and scope checks
  checkers.py        URL predicates
  standards.py       URL normalization and storage helpers
  disk.py            Atomic JSON load/save
data/                Collected links (JSON)
tests/               Unit and workflow tests
```
