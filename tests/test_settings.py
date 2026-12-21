import json

from souldown.core.settings import SettingsStore


def test_settings_round_trip(tmp_path):
    path = tmp_path / "nested" / "settings.json"
    store = SettingsStore(path)
    values = {"theme": "dark", "output_dir": "/tmp/music"}
    store.save(values)
    assert store.load() == values


def test_invalid_settings_are_recovered_as_defaults(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text("{broken", encoding="utf-8")
    assert SettingsStore(path).load() == {}


def test_save_is_valid_json(tmp_path):
    path = tmp_path / "settings.json"
    SettingsStore(path).save({"language": "es"})
    assert json.loads(path.read_text(encoding="utf-8")) == {"language": "es"}
