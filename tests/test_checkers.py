from src.checkers import is_dummy_url, is_image, is_interface


def test_is_interface_true() -> None:
    assert is_interface("/dsbinterface/page") is True


def test_is_interface_false() -> None:
    assert is_interface("/other/page") is False


def test_is_image_true() -> None:
    assert is_image("http://example.com/img.jpg") is True


def test_is_image_false() -> None:
    assert is_image("/local/path") is False


def test_is_dummy_url_true() -> None:
    assert is_dummy_url("/") is True


def test_is_dummy_url_false() -> None:
    assert is_dummy_url("/page") is False
