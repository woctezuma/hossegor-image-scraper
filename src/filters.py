from urllib.parse import urlsplit

from src.checkers import (
    is_dummy_url,
    is_image,
    is_interface,
    is_internal_url,
    is_page_url,
    is_same_site,
)
from src.standards import normalize_url, remove_query_parameter, simplify_url


def _normalize_link(url: str, base_url: str | None) -> str:
    if base_url is not None:
        return normalize_url(url, base_url)
    stripped_url = url.strip()
    if not stripped_url or stripped_url.startswith(("#", "//")):
        return ""
    try:
        has_scheme = bool(urlsplit(stripped_url).scheme)
    except ValueError:
        return ""
    return normalize_url(stripped_url) if has_scheme else stripped_url


def filter_categories(links: set[str], base_url: str | None = None) -> set[str]:
    categories = set()
    normalized_homepage = normalize_url(base_url) if base_url is not None else ""
    for link in links:
        url = _normalize_link(link, base_url)
        if (
            not url
            or url == normalized_homepage
            or is_dummy_url(url)
            or is_interface(url)
            or is_image(url)
            or not is_page_url(url)
        ):
            continue
        if base_url is not None and not is_internal_url(url, base_url):
            continue
        categories.add(
            url if base_url is not None or urlsplit(url).scheme else simplify_url(url),
        )
    return categories


def filter_downloads(links: set[str], base_url: str | None = None) -> set[str]:
    downloads = set()
    for link in links:
        url = _normalize_link(link, base_url)
        if not url or not is_interface(url):
            continue
        if base_url is not None and not is_internal_url(url, base_url):
            continue
        downloads.add(url)
    return downloads


def filter_images(links: set[str], base_url: str | None = None) -> set[str]:
    images = set()
    for link in links:
        url = _normalize_link(link, base_url)
        if not url or not is_image(url):
            continue
        if base_url is not None and not is_same_site(url, base_url):
            continue
        images.add(remove_query_parameter(url, "itok"))
    return images
