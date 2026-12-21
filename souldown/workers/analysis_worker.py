"""Background worker for media analysis."""
from __future__ import annotations
from PySide6.QtCore import QObject, Signal, Slot
from ..services.downloader import Downloader, MediaInfo

class AnalysisWorker(QObject):
    succeeded = Signal(object)
    failed = Signal(str)
    finished = Signal()

    def __init__(self, url: str) -> None:
        super().__init__()
        self.url = url

    @Slot()
    def run(self) -> None:
        try:
            self.succeeded.emit(Downloader().analyze(self.url))
        except Exception as exc:
            self.failed.emit(str(exc))
        finally:
            self.finished.emit()
