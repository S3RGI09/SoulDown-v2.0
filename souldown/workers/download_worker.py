"""Qt worker wrapper: keeps yt-dlp away from the GUI thread."""

from __future__ import annotations

from threading import Event

from PySide6.QtCore import QObject, Signal, Slot

from ..core.models import DownloadItem
from ..services.downloader import DownloadCancelled, Downloader


class DownloadWorker(QObject):
    progress = Signal(str, float, str)
    completed = Signal(str, str)
    failed = Signal(str, str)
    cancelled = Signal(str)
    finished = Signal()

    def __init__(self, item: DownloadItem, cancel_event: Event | None = None) -> None:
        super().__init__()
        self.item = item
        self.cancel_event = cancel_event or Event()
        self.downloader = Downloader()

    @Slot()
    def run(self) -> None:
        try:
            path = self.downloader.download(
                self.item,
                self.cancel_event,
                lambda percent, detail: self.progress.emit(self.item.id, percent, detail),
            )
            self.completed.emit(self.item.id, str(path))
        except DownloadCancelled:
            self.cancelled.emit(self.item.id)
        except Exception as exc:
            self.failed.emit(self.item.id, str(exc))
        finally:
            self.finished.emit()
