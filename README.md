# SoulDown 2.0

**Music is Your Soul, Download It.**

SoulDown 2.0 is a from-scratch rebuild of the original desktop downloader. The goal is a calmer, more intuitive and substantially more reliable experience while preserving its dark, blue-accented identity.

## Current development status

The `v2.0` branch contains the first desktop-shell implementation:

- New PySide6 application entry point and package structure.
- Dark navy / blue visual system.
- Navigation for Home, Library, History and Settings.
- Link input, format and quality selectors.
- A dedicated download-queue empty state.
- Packaging metadata for installation as a Python application.

**Important:** this is an early UI foundation. The actual yt-dlp analysis/download pipeline, album-art retrieval, persistent queue, and platform packaging are not connected yet. Controls that depend on the download engine are intentionally marked as in development rather than pretending to work.

## Product goals

- Windows, Linux and macOS support.
- Album-art-led interface with simple navigation.
- Reliable queue, cancellation and recovery.
- Clear error messages and useful logs.
- Audio/video downloads with metadata where available.
- No UI freezes while downloads are running.

## Requirements

- Python 3.10 or newer
- pip

## Run from source

```bash
python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows PowerShell
.venv\\Scripts\\Activate.ps1

python -m pip install -r requirements.txt
python -m souldown
```

## Development

```bash
python -m pytest
```

SoulDown is licensed under GNU AGPL-3.0. See [LICENSE](LICENSE).
