from urllib.request import urlopen

from bs4 import BeautifulSoup

from src.config import REQUEST_TIMEOUT
from src.standards import normalize_url


def parse_links(url: str) -> set[str]:
    links = set()
    with urlopen(url, timeout=REQUEST_TIMEOUT) as response:
        response_url = response.geturl() if hasattr(response, "geturl") else url
        soup = BeautifulSoup(response, "html.parser")
        for anchor in soup.find_all("a"):
            link = anchor.get("href")
            if not isinstance(link, str):
                continue
            link = link.strip()
            if not link or link.startswith("#"):
                continue
            normalized_url = normalize_url(link, response_url or url)
            if normalized_url:
                links.add(normalized_url)
    return links


def parse_homepage(homepage: str) -> set[str]:
    normalized_homepage = normalize_url(homepage)
    return {url for url in parse_links(homepage) if url != normalized_homepage}
