# SoulDown 2.0

**Music is Your Soul, Download It.**

SoulDown 2.0 is a from-scratch rebuild of the original desktop downloader. The goal is a calmer, more intuitive and substantially more reliable experience while preserving its dark, blue-accented identity.

## Current development status

The `v2.0` branch now contains the modular desktop shell and the first download-engine foundations:

- PySide6 application entry point and modular package layout.
- Dark navy / blue visual system and navigation for Home, Library, History and Settings.
- Typed download models and a validated queue state machine.
- yt-dlp adapter with URL validation, retry settings, progress callbacks and cancellation hooks.
- Audio extraction and video merge configuration through FFmpeg.
- Atomic JSON settings storage.
- Initial unit tests and a Windows/Linux/macOS CI test matrix.

**Still in development:** the download engine is not yet wired into the visible queue UI; playlist result handling, thumbnail edge cases, persistence of queue history, and packaged application releases still need dedicated integration and platform testing.

## Requirements

- Python 3.10 or newer
- FFmpeg available on PATH for audio conversion, video merging and thumbnail embedding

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

## Tests

```bash
python -m pytest -q
```

The GitHub Actions workflow runs the test suite on Ubuntu, Windows and macOS with Python 3.10–3.12.

SoulDown is licensed under GNU AGPL-3.0. See [LICENSE](LICENSE).
