from src.checkers import is_image, is_internal_url, is_same_site
from src.filters import filter_categories, filter_images
from src.standards import normalize_url, relative_url


def test_normalize_url_resolves_relative_and_removes_tracking() -> None:
    assert (
        normalize_url(
            "/category/page?utm_source=news&id=1#top",
            "http://example.com/",
        )
        == "http://example.com/category/page?id=1"
    )


def test_normalize_url_rejects_non_http_schemes() -> None:
    assert normalize_url("mailto:user@example.com") == ""
    assert normalize_url("javascript:void(0)", "http://example.com/") == ""


def test_normalize_url_quotes_unicode_paths() -> None:
    assert (
        normalize_url("/café", "http://example.com/") == "http://example.com/caf%C3%A9"
    )


def test_image_checker_requires_an_image_extension() -> None:
    assert is_image("https://example.com/image.PNG?size=2")
    assert not is_image("http://example.com/page")
    assert not is_image("http://example.com/photos.xml")


def test_filters_reject_external_urls_and_normalize_internal_images() -> None:
    links = {
        "http://example.com/category/page",
        "http://external.test/category/page",
        "http://external.test/image.jpg",
        "/image.jpg?itok=abc",
    }
    homepage = "http://example.com/"
    assert filter_categories(links, homepage) == {"http://example.com/category/page"}
    assert filter_images(links, homepage) == {"http://example.com/image.jpg"}


def test_site_checkers_reject_lookalike_hosts() -> None:
    homepage = "http://example.com/"
    assert is_internal_url("http://example.com/page", homepage)
    assert not is_internal_url("http://example.com.evil.test/page", homepage)
    assert is_same_site("http://images.example.com/image.jpg", homepage)
    assert not is_same_site(
        "http://images.example.com.evil.test/image.jpg",
        homepage,
    )


def test_relative_url_preserves_legacy_storage_format() -> None:
    homepage = "http://example.com/"
    assert (
        relative_url(
            "http://example.com/category/page",
            homepage,
            remove_leading_slash=True,
        )
        == "category/page"
    )
    assert (
        relative_url(
            "http://example.com/dsbinterface/download/1",
            homepage,
        )
        == "/dsbinterface/download/1"
    )
    assert (
        relative_url(
            "https://example.com/category/page",
            homepage,
        )
        == "https://example.com/category/page"
    )
