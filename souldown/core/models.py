"""Typed models shared by the download engine and UI."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any
from uuid import uuid4


class MediaKind(str, Enum):
    AUDIO = "audio"
    VIDEO = "video"


class DownloadState(str, Enum):
    QUEUED = "queued"
    ANALYZING = "analyzing"
    DOWNLOADING = "downloading"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass(slots=True)
class DownloadOptions:
    kind: MediaKind = MediaKind.AUDIO
    audio_format: str = "mp3"
    audio_quality: str = "192"
    video_quality: str = "1080"
    embed_thumbnail: bool = True
    embed_metadata: bool = True
    output_dir: Path = Path.home() / "Music" / "SoulDown"


@dataclass(slots=True)
class DownloadItem:
    url: str
    options: DownloadOptions = field(default_factory=DownloadOptions)
    id: str = field(default_factory=lambda: str(uuid4()))
    title: str = ""
    artist: str = ""
    thumbnail: str = ""
    duration: int | None = None
    state: DownloadState = DownloadState.QUEUED
    progress: float = 0.0
    file_path: str = ""
    error: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)
