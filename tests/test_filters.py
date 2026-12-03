from src.filters import filter_categories, filter_downloads, filter_images


def test_filter_categories_excludes_images_and_interfaces() -> None:
    links = {
        "http://example.com/img.jpg",
        "/dsbinterface/page",
        "/category/page",
        "/",
    }
    result = filter_categories(links)
    assert result == {"category/page"}


def test_filter_downloads_keeps_only_interface_links() -> None:
    links = {
        "http://example.com/img.jpg",
        "/dsbinterface/download",
        "/category/page",
    }
    result = filter_downloads(links)
    assert result == {"/dsbinterface/download"}


def test_filter_images_strips_itok_parameter() -> None:
    links = {
        "http://example.com/img.jpg?itok=abc123",
        "http://example.com/other.jpg",
        "/local/path",
    }
    result = filter_images(links)
    assert result == {
        "http://example.com/img.jpg",
        "http://example.com/other.jpg",
    }
