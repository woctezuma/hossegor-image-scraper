import logging
import time
from urllib.error import HTTPError, URLError

from tqdm import tqdm

from src.config import (
    CATEGORY_FNAME,
    DISPLAY_THRESHOLD,
    DOWNLOAD_FNAME,
    IMAGE_FNAME,
    LOG_LEVEL,
    MAIN_CATEGORY_FNAME,
    REQUEST_DELAY,
)
from src.disk import load, save
from src.filters import filter_categories, filter_downloads, filter_images
from src.parsers import parse_homepage, parse_links
from src.standards import HTTP_SEPARATOR, standardize_url

logging.basicConfig(level=LOG_LEVEL, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def run_workflow(homepage: str) -> set[str]:
    main_category_urls = load(MAIN_CATEGORY_FNAME)
    category_urls = load(CATEGORY_FNAME)
    download_urls = load(DOWNLOAD_FNAME)
    image_urls = load(IMAGE_FNAME)

    new_links = (
        parse_homepage(homepage).union(category_urls).difference(main_category_urls)
    )

    for url_suffix in tqdm(new_links):
        if len(new_links) < DISPLAY_THRESHOLD:
            logger.info("Processing: %s", url_suffix)

        url = f"{homepage}{HTTP_SEPARATOR}{url_suffix}"
        try:
            links = parse_links(url)
        except UnicodeEncodeError:
            logger.warning(
                "UnicodeEncodeError for %s, retrying with standardized URL",
                url,
            )
            links = parse_links(standardize_url(url))
        except (HTTPError, URLError, TimeoutError, ConnectionError):
            logger.exception("Failed to fetch %s", url)
            continue

        category_urls.update(filter_categories(links))
        download_urls.update(filter_downloads(links))
        image_urls.update(filter_images(links))

        time.sleep(REQUEST_DELAY)

    main_category_urls.update(new_links)

    save(main_category_urls, MAIN_CATEGORY_FNAME)
    save(category_urls, CATEGORY_FNAME)
    save(download_urls, DOWNLOAD_FNAME)
    save(image_urls, IMAGE_FNAME)

    return new_links
