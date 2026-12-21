"""Small, deterministic queue state manager."""

from __future__ import annotations

from threading import RLock

from .models import DownloadItem, DownloadState


_ALLOWED: dict[DownloadState, set[DownloadState]] = {
    DownloadState.QUEUED: {DownloadState.ANALYZING, DownloadState.CANCELLED},
    DownloadState.ANALYZING: {DownloadState.DOWNLOADING, DownloadState.FAILED, DownloadState.CANCELLED},
    DownloadState.DOWNLOADING: {DownloadState.PROCESSING, DownloadState.COMPLETED, DownloadState.FAILED, DownloadState.CANCELLED},
    DownloadState.PROCESSING: {DownloadState.COMPLETED, DownloadState.FAILED, DownloadState.CANCELLED},
    DownloadState.COMPLETED: set(),
    DownloadState.FAILED: {DownloadState.QUEUED},
    DownloadState.CANCELLED: {DownloadState.QUEUED},
}


class QueueManager:
    """Thread-safe in-memory queue; persistence is handled separately."""

    def __init__(self) -> None:
        self._items: list[DownloadItem] = []
        self._lock = RLock()

    def add(self, item: DownloadItem) -> None:
        with self._lock:
            if any(existing.id == item.id for existing in self._items):
                raise ValueError(f"Duplicate queue item id: {item.id}")
            self._items.append(item)

    def items(self) -> list[DownloadItem]:
        with self._lock:
            return list(self._items)

    def get(self, item_id: str) -> DownloadItem:
        with self._lock:
            for item in self._items:
                if item.id == item_id:
                    return item
        raise KeyError(item_id)

    def transition(self, item_id: str, state: DownloadState) -> DownloadItem:
        with self._lock:
            item = self.get(item_id)
            if state not in _ALLOWED[item.state]:
                raise ValueError(f"Invalid download transition: {item.state.value} -> {state.value}")
            item.state = state
            if state in {DownloadState.QUEUED, DownloadState.CANCELLED, DownloadState.FAILED}:
                if state != DownloadState.QUEUED:
                    item.progress = 0.0
            return item

    def update_progress(self, item_id: str, progress: float) -> DownloadItem:
        if not 0.0 <= progress <= 100.0:
            raise ValueError("Progress must be between 0 and 100")
        with self._lock:
            item = self.get(item_id)
            if item.state != DownloadState.DOWNLOADING:
                raise ValueError("Progress can only change while downloading")
            item.progress = progress
            return item

    def remove(self, item_id: str) -> None:
        with self._lock:
            item = self.get(item_id)
            if item.state in {DownloadState.ANALYZING, DownloadState.DOWNLOADING, DownloadState.PROCESSING}:
                raise ValueError("Cannot remove an active download")
            self._items.remove(item)
