from pathlib import Path

from PySide6.QtWidgets import QApplication

from souldown.core.models import MediaKind
from souldown.ui import main_window


def test_main_window_starts_with_default_pages(monkeypatch, tmp_path):
    app = QApplication.instance() or QApplication([])
    output_dir = tmp_path / "downloads"

    class FakeSettings:
        def load(self):
            return {"output_dir": str(output_dir)}

        def save(self, values):
            return None

    monkeypatch.setattr(main_window, "SettingsStore", FakeSettings)
    window = main_window.MainWindow()
    try:
        assert window.windowTitle() == "SoulDown"
        assert window.pages.count() == 4
        assert window.output_dir == Path(output_dir)
        assert window.queue_count.text() == "0 items"
        window.format_combo.setCurrentText("MP4 · Video")
        assert window._options().kind is MediaKind.VIDEO
        window.format_combo.setCurrentText("WAV · Audio")
        assert window._options().embed_thumbnail is False
    finally:
        window.close()
        app.processEvents()
