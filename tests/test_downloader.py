import pytest

from souldown.services.downloader import validate_url


@pytest.mark.parametrize("url", [
    "https://www.youtube.com/watch?v=example",
    "http://example.org/media",
])
def test_validate_http_urls(url):
    assert validate_url(url) == url


@pytest.mark.parametrize("url", [
    "",
    "youtube.com/watch?v=example",
    "file:///etc/passwd",
    "javascript:alert(1)",
])
def test_reject_invalid_urls(url):
    with pytest.raises(ValueError):
        validate_url(url)
