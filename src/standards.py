from urllib.parse import parse_qsl, quote, urlencode, urljoin, urlsplit, urlunsplit

HTTP_SEPARATOR = "/"
HTTP_SCHEMES = frozenset({"http", "https"})
TRACKING_QUERY_PARAMETERS = frozenset({"fbclid", "gclid"})


def simplify_url(url: str) -> str:
    return url.removeprefix(HTTP_SEPARATOR)


def standardize_url(url: str) -> str:
    return url.replace("é", "e").replace("°", "%C2%B0")


def _is_tracking_parameter(name: str) -> bool:
    normalized_name = name.lower()
    return (
        normalized_name.startswith("utm_")
        or normalized_name in TRACKING_QUERY_PARAMETERS
    )


def normalize_url(url: str, base_url: str | None = None) -> str:
    try:
        absolute_url = urljoin(base_url or "", url.strip())
        parts = urlsplit(absolute_url)
        scheme = parts.scheme.lower()
        if scheme not in HTTP_SCHEMES or not parts.hostname:
            return ""
        if parts.username is not None or parts.password is not None:
            return ""
        hostname = parts.hostname.lower()
        if not hostname.isascii():
            hostname = hostname.encode("idna").decode("ascii")
        if ":" in hostname:
            hostname = f"[{hostname}]"
        port = parts.port
        default_port = 80 if scheme == "http" else 443
        if port is not None and port != default_port:
            hostname = f"{hostname}:{port}"
        path = quote(parts.path or HTTP_SEPARATOR, safe="/%:@!$&'()*+,;=-._~")
        query = urlencode(
            [
                (key, value)
                for key, value in parse_qsl(parts.query, keep_blank_values=True)
                if not _is_tracking_parameter(key)
            ],
        )
        return urlunsplit((scheme, hostname, path, query, ""))
    except (UnicodeError, ValueError):
        return ""


def remove_query_parameter(url: str, name: str) -> str:
    parts = urlsplit(url)
    query = urlencode(
        [
            (key, value)
            for key, value in parse_qsl(parts.query, keep_blank_values=True)
            if key.lower() != name.lower()
        ],
    )
    return urlunsplit((parts.scheme, parts.netloc, parts.path, query, parts.fragment))


def relative_url(url: str, base_url: str, *, remove_leading_slash: bool = False) -> str:
    parts = urlsplit(url)
    base_parts = urlsplit(base_url)
    if parts.scheme != base_parts.scheme or parts.netloc != base_parts.netloc:
        return url
    path = parts.path.lstrip(HTTP_SEPARATOR) if remove_leading_slash else parts.path
    return urlunsplit(("", "", path, parts.query, ""))
