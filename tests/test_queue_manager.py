import pytest

from souldown.core.models import DownloadItem, DownloadState
from souldown.core.queue_manager import QueueManager


def test_add_and_transition_item():
    queue = QueueManager()
    item = DownloadItem(url="https://example.com/audio")
    queue.add(item)
    queue.transition(item.id, DownloadState.ANALYZING)
    queue.transition(item.id, DownloadState.DOWNLOADING)
    queue.update_progress(item.id, 42.5)
    assert queue.get(item.id).progress == 42.5


def test_reject_invalid_transition():
    queue = QueueManager()
    item = DownloadItem(url="https://example.com/audio")
    queue.add(item)
    with pytest.raises(ValueError):
        queue.transition(item.id, DownloadState.COMPLETED)


def test_cannot_remove_active_item():
    queue = QueueManager()
    item = DownloadItem(url="https://example.com/audio")
    queue.add(item)
    queue.transition(item.id, DownloadState.ANALYZING)
    with pytest.raises(ValueError):
        queue.remove(item.id)
