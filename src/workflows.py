import logging
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from urllib.error import HTTPError, URLError

from tqdm import tqdm

from src.config import (
    CATEGORY_FNAME,
    DISPLAY_THRESHOLD,
    DOWNLOAD_FNAME,
    IMAGE_FNAME,
    LOG_LEVEL,
    MAIN_CATEGORY_FNAME,
    MAX_RETRIES,
    REQUEST_DELAY,
    RETRY_BACKOFF,
    SAVE_INTERVAL,
)
from src.disk import load, save
from src.filters import filter_categories, filter_downloads, filter_images
from src.parsers import parse_homepage, parse_links
from src.standards import normalize_url, relative_url, standardize_url

logging.basicConfig(level=LOG_LEVEL, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

FETCH_ERRORS = (HTTPError, URLError, TimeoutError, ConnectionError, UnicodeError)


@dataclass
class CrawlState:
    main_categories: set[str]
    categories: set[str]
    downloads: set[str]
    images: set[str]


def _data_paths(data_dir: str | Path | None) -> dict[str, Path]:
    if data_dir is None:
        return {
            "main_categories": Path(MAIN_CATEGORY_FNAME),
            "categories": Path(CATEGORY_FNAME),
            "downloads": Path(DOWNLOAD_FNAME),
            "images": Path(IMAGE_FNAME),
        }
    folder = Path(data_dir)
    return {
        "main_categories": folder / "main_categories.json",
        "categories": folder / "categories.json",
        "downloads": folder / "downloads.json",
        "images": folder / "images.json",
    }


def _load_state(paths: dict[str, Path], homepage: str) -> CrawlState:
    return CrawlState(
        main_categories=filter_categories(load(paths["main_categories"]), homepage),
        categories=filter_categories(load(paths["categories"]), homepage),
        downloads=filter_downloads(load(paths["downloads"]), homepage),
        images=filter_images(load(paths["images"]), homepage),
    )


def _save_state(paths: dict[str, Path], homepage: str, state: CrawlState) -> None:
    save(
        {
            relative_url(url, homepage, remove_leading_slash=True)
            for url in state.main_categories
        },
        paths["main_categories"],
    )
    save(
        {
            relative_url(url, homepage, remove_leading_slash=True)
            for url in state.categories
        },
        paths["categories"],
    )
    save(
        {relative_url(url, homepage) for url in state.downloads},
        paths["downloads"],
    )
    save(state.images, paths["images"])


def _fetch_with_retries(url: str, parser: Callable[[str], set[str]]) -> set[str]:
    for attempt in range(MAX_RETRIES + 1):
        try:
            return parser(url)
        except UnicodeEncodeError:
            standardized_url = standardize_url(url)
            if standardized_url == url or attempt >= MAX_RETRIES:
                raise
            url = standardized_url
        except (HTTPError, URLError, TimeoutError, ConnectionError):
            if attempt >= MAX_RETRIES:
                raise
            logger.warning(
                "Failed to fetch %s; retrying (%d/%d)",
                url,
                attempt + 1,
                MAX_RETRIES,
            )
            time.sleep(RETRY_BACKOFF * (attempt + 1))
    return set()


def run_workflow(homepage: str, data_dir: str | Path | None = None) -> set[str]:
    normalized_homepage = normalize_url(homepage)
    if not normalized_homepage:
        msg = f"Invalid homepage URL: {homepage}"
        raise ValueError(msg)

    paths = _data_paths(data_dir)
    state = _load_state(paths, normalized_homepage)
    try:
        homepage_links = _fetch_with_retries(normalized_homepage, parse_homepage)
    except FETCH_ERRORS:
        logger.exception("Failed to fetch homepage %s", normalized_homepage)
        return set()

    new_links = (
        filter_categories(homepage_links, normalized_homepage)
        .union(state.categories)
        .difference(state.main_categories)
    )
    state.categories.update(new_links)
    failed_urls = set()
    successful_since_save = 0

    for url in tqdm(sorted(new_links)):
        if len(new_links) < DISPLAY_THRESHOLD:
            logger.info("Processing: %s", url)
        try:
            links = _fetch_with_retries(url, parse_links)
        except FETCH_ERRORS:
            failed_urls.add(url)
            logger.exception("Failed to fetch %s", url)
            continue

        state.categories.update(filter_categories(links, normalized_homepage))
        state.downloads.update(filter_downloads(links, normalized_homepage))
        state.images.update(filter_images(links, normalized_homepage))
        state.main_categories.add(url)
        successful_since_save += 1
        if successful_since_save >= SAVE_INTERVAL:
            _save_state(paths, normalized_homepage, state)
            successful_since_save = 0
        time.sleep(REQUEST_DELAY)

    _save_state(paths, normalized_homepage, state)
    return (state.categories - state.main_categories) - failed_urls
