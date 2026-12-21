from pathlib import Path

from souldown.core.models import DownloadItem, DownloadOptions, DownloadState, MediaKind
from souldown.core.settings import SettingsStore
from souldown.services.downloader import validate_url


def test_download_item_has_independent_defaults():
    first = DownloadItem(url="https://example.com/one")
    second = DownloadItem(url="https://example.com/two")
    first.metadata["key"] = "value"
    assert second.metadata == {}
    assert first.id != second.id
    assert first.state is DownloadState.QUEUED


def test_download_options_defaults_are_usable():
    options = DownloadOptions()
    assert options.kind is MediaKind.AUDIO
    assert options.audio_format == "mp3"
    assert options.output_dir == Path.home() / "Music" / "SoulDown"


def test_settings_round_trip_and_corrupt_file_recovery(tmp_path):
    path = tmp_path / "nested" / "settings.json"
    store = SettingsStore(path)
    assert store.load() == {}
    store.save({"output_dir": str(tmp_path / "media"), "theme": "dark"})
    assert store.load() == {"output_dir": str(tmp_path / "media"), "theme": "dark"}
    path.write_text("{broken", encoding="utf-8")
    assert store.load() == {}


def test_validate_url_normalises_whitespace():
    assert validate_url("  https://example.com/media  ") == "https://example.com/media"


def test_validate_url_rejects_non_http_schemes():
    import pytest

    for url in ("", "example.com/media", "file:///etc/passwd", "javascript:alert(1)"):
        with pytest.raises(ValueError):
            validate_url(url)
