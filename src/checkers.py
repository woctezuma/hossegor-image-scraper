from pathlib import PurePosixPath
from urllib.parse import urlsplit

from src.standards import HTTP_SCHEMES, HTTP_SEPARATOR, normalize_url

HTTP_PREFIX = "http"
INTERFACE_PREFIX = "/dsbinterface/"
IMAGE_EXTENSIONS = (
    ".avif",
    ".bmp",
    ".gif",
    ".jpeg",
    ".jpg",
    ".png",
    ".svg",
    ".tif",
    ".tiff",
    ".webp",
)
PAGE_EXTENSIONS = frozenset({"", ".asp", ".aspx", ".htm", ".html", ".php"})


def is_interface(url: str) -> bool:
    try:
        return urlsplit(url).path.startswith(INTERFACE_PREFIX)
    except ValueError:
        return False


def is_image(url: str) -> bool:
    try:
        parts = urlsplit(url)
        return parts.scheme.lower() in HTTP_SCHEMES and parts.path.lower().endswith(
            IMAGE_EXTENSIONS,
        )
    except ValueError:
        return False


def is_page_url(url: str) -> bool:
    try:
        return PurePosixPath(urlsplit(url).path).suffix.lower() in PAGE_EXTENSIONS
    except ValueError:
        return False


def is_dummy_url(url: str) -> bool:
    return not url or url == HTTP_SEPARATOR


def is_internal_url(url: str, base_url: str) -> bool:
    normalized_url = normalize_url(url)
    normalized_base_url = normalize_url(base_url)
    if not normalized_url or not normalized_base_url:
        return False
    return urlsplit(normalized_url).netloc == urlsplit(normalized_base_url).netloc


def is_same_site(url: str, base_url: str) -> bool:
    normalized_url = normalize_url(url)
    normalized_base_url = normalize_url(base_url)
    if not normalized_url or not normalized_base_url:
        return False
    parts = urlsplit(normalized_url)
    base_parts = urlsplit(normalized_base_url)
    hostname = parts.hostname or ""
    base_hostname = base_parts.hostname or ""
    return parts.port == base_parts.port and (
        hostname == base_hostname or hostname.endswith(f".{base_hostname}")
    )
