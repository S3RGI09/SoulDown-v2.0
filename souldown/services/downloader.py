"""yt-dlp adapter with cancellation, metadata extraction and safe defaults."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from shutil import which
from threading import Event
from typing import Any, Callable
from urllib.parse import urlparse

from yt_dlp import YoutubeDL

from ..core.models import DownloadItem, DownloadState, MediaKind


ProgressCallback = Callable[[float, str], None]


class DownloadCancelled(Exception):
    """Raised when a user cancels a download."""


class DownloadError(RuntimeError):
    """A user-displayable download failure."""


@dataclass(slots=True)
class MediaInfo:
    title: str
    uploader: str
    thumbnail: str
    duration: int | None
    is_playlist: bool
    entries: list[dict[str, Any]]


def validate_url(url: str) -> str:
    """Accept only explicit HTTP(S) URLs with a hostname."""
    candidate = url.strip()
    parsed = urlparse(candidate)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Enter a valid URL starting with https:// or http://.")
    return candidate


class Downloader:
    """Thin yt-dlp service. It never owns UI objects or blocks the UI thread."""

    def analyze(self, url: str) -> MediaInfo:
        url = validate_url(url)
        options = {
            "quiet": True,
            "no_warnings": True,
            "skip_download": True,
            "extract_flat": False,
            "noplaylist": False,
            "socket_timeout": 20,
            "retries": 2,
        }
        try:
            with YoutubeDL(options) as ydl:
                info = ydl.extract_info(url, download=False)
        except Exception as exc:
            raise DownloadError(f"Could not analyse this link: {exc}") from exc

        entries = [entry for entry in (info.get("entries") or []) if entry]
        return MediaInfo(
            title=info.get("title") or "Untitled media",
            uploader=info.get("uploader") or info.get("channel") or "",
            thumbnail=info.get("thumbnail") or "",
            duration=info.get("duration"),
            is_playlist=bool(info.get("_type") in {"playlist", "multi_video"} or entries),
            entries=entries,
        )

    def download(
        self,
        item: DownloadItem,
        cancel_event: Event | None = None,
        progress_callback: ProgressCallback | None = None,
    ) -> Path:
        url = validate_url(item.url)
        cancel_event = cancel_event or Event()
        output_dir = Path(item.options.output_dir).expanduser()
        output_dir.mkdir(parents=True, exist_ok=True)
        if not which("ffmpeg"):
            raise DownloadError(
                "FFmpeg is not installed or is not available on PATH. "
                "Install it to convert audio, merge video or embed artwork."
            )

        completed_files: list[Path] = []

        def hook(data: dict[str, Any]) -> None:
            if cancel_event.is_set():
                raise DownloadCancelled("Download cancelled by the user.")
            status = data.get("status")
            if status == "downloading" and progress_callback:
                total = data.get("total_bytes") or data.get("total_bytes_estimate")
                downloaded = data.get("downloaded_bytes", 0)
                percent = (downloaded / total * 100.0) if total else 0.0
                progress_callback(min(percent, 99.5), str(data.get("_speed_str") or ""))
            elif status == "finished":
                filename = data.get("filename")
                if filename:
                    completed_files.append(Path(filename))
                if progress_callback:
                    progress_callback(99.5, "Processing media…")

        def postprocessor_hook(data: dict[str, Any]) -> None:
            if cancel_event.is_set():
                raise DownloadCancelled("Download cancelled by the user.")
            info = data.get("info_dict") or {}
            filename = info.get("filepath") or info.get("_filename")
            if filename and data.get("status") == "finished":
                completed_files.append(Path(filename))

        common: dict[str, Any] = {
            "outtmpl": str(output_dir / "%(title).180B.%(ext)s"),
            "windowsfilenames": True,
            "trim_file_name": 180,
            "ignoreerrors": False,
            "continuedl": True,
            "overwrites": False,
            "retries": 3,
            "fragment_retries": 3,
            "socket_timeout": 30,
            "progress_hooks": [hook],
            "postprocessor_hooks": [postprocessor_hook],
            "quiet": True,
            "no_warnings": True,
            "noplaylist": False,
        }

        if item.options.kind == MediaKind.AUDIO:
            common.update({
                "format": "bestaudio/best",
                "postprocessors": [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": item.options.audio_format,
                    "preferredquality": item.options.audio_quality,
                }],
            })
            if item.options.embed_metadata:
                common["postprocessors"].append({"key": "FFmpegMetadata"})
            if item.options.embed_thumbnail:
                common["writethumbnail"] = True
                common["postprocessors"].append({"key": "EmbedThumbnail"})
        else:
            common.update({
                "format": f"bestvideo[height<={item.options.video_quality}]+bestaudio/best[height<={item.options.video_quality}]",
                "merge_output_format": "mp4",
            })
            if item.options.embed_metadata:
                common["postprocessors"] = [{"key": "FFmpegMetadata"}]
            if item.options.embed_thumbnail:
                common["writethumbnail"] = True
                common.setdefault("postprocessors", []).append({"key": "EmbedThumbnail"})

        try:
            if cancel_event.is_set():
                raise DownloadCancelled("Descarga cancelada por el usuario.")
            with YoutubeDL(common) as ydl:
                ydl.extract_info(url, download=True)
                if cancel_event.is_set():
                    raise DownloadCancelled("Descarga cancelada por el usuario.")
                existing = [path for path in completed_files if path.exists()]
                if not existing:
                    raise DownloadError("yt-dlp finished without reporting the generated file path.")
                final_path = existing[-1]
                if progress_callback:
                    progress_callback(100.0, "Completed")
                return final_path
        except DownloadCancelled:
            raise
        except Exception as exc:
            raise DownloadError(f"The download could not be completed: {exc}") from exc
