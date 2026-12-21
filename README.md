# SoulDown 2.0

**Music is Your Soul, Download It.**

SoulDown is a cross-platform desktop application for analysing media links and managing local audio/video downloads.

## Features

- Native desktop interface built with PySide6.
- Link analysis powered by yt-dlp, including playlist expansion.
- Background downloads with progress reporting, cancellation and retry.
- Audio extraction (MP3, M4A, WAV) and MP4 video downloads through FFmpeg.
- Configurable download folder, local library view and session activity history.
- Queue and download settings are kept separate from the UI layer.

## Requirements

- Python 3.10+
- FFmpeg available on PATH (required for audio conversion and video merging).

## Run from source

```bash
git clone https://github.com/S3RGI09/SoulDown-v2.0.git
cd SoulDown-v2.0
python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -e .
python -m souldown
```

## Tests

```bash
python -m pytest -q
```

Downloads are performed by yt-dlp and depend on the target site's availability and terms. Only download content you have the right to save. SoulDown is licensed under GNU AGPL-3.0.
