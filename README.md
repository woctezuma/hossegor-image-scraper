# Hossegor Image Scraper

A Python web scraper that crawls [Dick's Sand Bar](http://dicks-sand-bar.com) in Hossegor and collects image, download, and category links into JSON files.

## How it works

The scraper starts from the homepage, extracts all links, and recursively visits new category pages. It classifies links into three buckets:

- **Images** — direct links to image files (stored in `data/images.json`)
- **Downloads** — interface links under `/dsbinterface/` (stored in `data/downloads.json`)
- **Categories** — other internal pages to crawl (stored in `data/categories.json`)

Visited pages are tracked in `data/main_categories.json` to avoid re-crawling. The loop continues until no new links are discovered.

## Setup

```bash
pip install -e .
```

## Usage

```bash
python main.py
```

## Configuration

Settings such as request timeout, delay between requests, and log level can be adjusted in `src/config.py`.

## Project structure

```
main.py              Entry point
src/
  config.py          Constants and configuration
  workflows.py       Main crawling loop
  parsers.py         HTML parsing
  filters.py         Link classification
  checkers.py        URL predicates
  standards.py       URL normalization helpers
  disk.py            JSON load/save
data/                Collected links (JSON)
tests/               Unit tests
```
