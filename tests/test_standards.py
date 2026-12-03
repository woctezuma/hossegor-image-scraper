from src.standards import HTTP_SEPARATOR, simplify_url, standardize_url


def test_http_separator() -> None:
    assert HTTP_SEPARATOR == "/"


def test_simplify_url_removes_leading_slash() -> None:
    assert simplify_url("/page") == "page"


def test_simplify_url_no_leading_slash() -> None:
    assert simplify_url("page") == "page"


def test_standardize_url_replaces_accented_e() -> None:
    assert standardize_url("h\u00e9llo") == "hello"


def test_standardize_url_replaces_degree_sign() -> None:
    assert standardize_url("10\u00b0") == "10%C2%B0"
