"""SoulDown desktop application — polished UI and fully wired download workflow."""
from __future__ import annotations

from pathlib import Path
from threading import Event

from PySide6.QtCore import Qt, QThread, QTimer
from PySide6.QtGui import QDesktopServices, QPixmap
from PySide6.QtCore import QUrl
from PySide6.QtWidgets import (
    QFileDialog, QFrame, QHBoxLayout, QLabel, QLineEdit, QMainWindow,
    QMessageBox, QPushButton, QComboBox, QStackedWidget, QVBoxLayout,
    QWidget, QProgressBar, QScrollArea, QCheckBox,
)

from ..core.models import DownloadItem, DownloadOptions, DownloadState, MediaKind
from ..core.settings import SettingsStore
from ..services.downloader import Downloader, MediumInfo
from ..workers.analysis_worker import AnalysisWorker
from ..workers.download_worker import DownloadWorker
from .theme import APP_STYLE


def _named(widget: QWidget, name: str) -> QWidget:
    widget.setObjectName(name)
    return widget


def _duration(seconds: int | None) -> str:
    if not seconds:
        return "Unknown duration"
    minutes, secs = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes}:{secs:02d}"


class MainWindow(QMainWindow):
    """Desktop UI. All network and download work runs outside the GUI thread."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("SoulDown")
        self.setMinimumSize(1040, 700)
        self.resize(1360, 900)
        self.setStyleSheet(APP_STYLE)
        self.settings = SettingsStore()
        self.preferences = self.settings.load()
        self.output_dir = Path(self.preferences.get("output_dir", str(Path.home() / "Music" / "SoulDown")))
        self.queue: list[DownloadItem] = []
        self._threads: list[QThread] = []
        self._workers: list[object] = []
        self._cancel_events: dict[str, Event] = {}
        self._active_item: DownloadItem | None = None
        self._analysis_thread: QThread | None = None
        self._closing = False
        self._download_thread: QThread | None = None
        self._build_ui()
        self._refresh_queue()
        self._refresh_library()

    def _build_ui(self) -> None:
        root = QWidget()
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        sidebar = _named(QFrame(), "sidebar")
        sidebar.setFixedWidth(224)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(20, 26, 20, 20)
        side.setSpacing(9)
        brand = _named(QLabel("◉  SoulDown"), "brand")
        side.addWidget(brand)
        side.addWidget(_named(QLabel("MUSIC IS YOUR SOUL"), "eyebrow"))
        side.addSpacing(30)

        self.pages = QStackedWidget()
        self.nav_buttons: list[QPushButton] = []
        for index, (label, page) in enumerate([
            ("⌂   Home", self._home_page()),
            ("♫   Library", self._library_page()),
            ("◷   Activity", self._history_page()),
            ("⚙   Settings", self._settings_page()),
        ]):
            button = _named(QPushButton(label), "navButton")
            button.setCheckable(True)
            button.clicked.connect(lambda checked=False, i=index: self._navigate(i))
            self.nav_buttons.append(button)
            side.addWidget(button)
            self.pages.addWidget(page)
        side.addStretch(1)
        side.addWidget(_named(QLabel("SOULDown 2.0  •  DESKTOP"), "sidebarFooter"))

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(34, 30, 34, 28)
        content_layout.addWidget(self.pages)
        root_layout.addWidget(sidebar)
        root_layout.addWidget(content, 1)
        self.setCentralWidget(root)
        self._navigate(0)

    def _home_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(18)
        layout.addWidget(_named(QLabel("Your music. Your library. Your rules."), "pageTitle"))
        layout.addWidget(_named(QLabel("Paste a media link, choose your format and let SoulDown handle the rest."), "muted"))

        entry = _named(QFrame(), "entryCard")
        el = QVBoxLayout(entry)
        el.setContentsMargins(20, 18, 20, 18)
        el.setSpacing(11)
        el.addWidget(_named(QLabel("ADD MEDIA"), "eyebrow"))
        row = QHBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://…  Paste a video, audio or playlist URL")
        self.url_input.setClearButtonEnabled(True)
        self.url_input.returnPressed.connect(self._analyze_link)
        self.analyze_button = _named(QPushButton("Analyse link  →"), "primaryButton")
        self.analyze_button.clicked.connect(self._analyze_link)
        row.addWidget(self.url_input, 1)
        row.addWidget(self.analyze_button)
        el.addLayout(row)
        layout.addWidget(entry)

        options = _named(QFrame(), "optionsCard")
        ol = QHBoxLayout(options)
        ol.setContentsMargins(18, 12, 18, 12)
        ol.addWidget(_named(QLabel("FORMAT"), "eyebrow"))
        self.format_combo = QComboBox()
        self.format_combo.addItems(["MP3 · Audio", "M4A · Audio", "WAV · Audio", "MP4 · Video"])
        self.format_combo.setMinimumWidth(150)
        ol.addWidget(self.format_combo)
        ol.addSpacing(12)
        ol.addWidget(_named(QLabel("QUALITY"), "eyebrow"))
        self.quality_combo = QComboBox()
        self.quality_combo.addItems(["Best", "High", "Medium", "Low"])
        self.quality_combo.setMinimumWidth(130)
        ol.addWidget(self.quality_combo)
        ol.addStretch(1)
        self.metadata_check = QCheckBox("Embed metadata and artwork")
        self.metadata_check.setChecked(True)
        ol.addWidget(self.metadata_check)
        layout.addWidget(options)

        feature = _named(QFrame(), "featureCard")
        fl = QHBoxLayout(feature)
        fl.setContentsMargins(22, 18, 22, 18)
        fl.setSpacing(18)
        self.cover = _named(QLabel("♫"), "coverPlaceholder")
        self.cover.setFixedSize(88, 88)
        self.cover.setAlignment(Qt.AlignCenter)
        fl.addWidget(self.cover)
        info = QVBoxLayout()
        info.addWidget(_named(QLabel("WORKFLOW"), "eyebrow"))
        info.addWidget(_named(QLabel("From link to library."), "featureTitle"))
        info.addWidget(_named(QLabel("Analyse, download and organise media in one place. Tasks run in the background."), "muted"))
        fl.addLayout(info, 1)
        layout.addWidget(feature)

        header = QHBoxLayout()
        header.addWidget(_named(QLabel("Download queue"), "sectionTitle"))
        header.addStretch(1)
        self.queue_count = _named(QLabel("0 items"), "muted")
        header.addWidget(self.queue_count)
        layout.addLayout(header)

        self.queue_scroll = QScrollArea()
        self.queue_scroll.setWidgetResizable(True)
        self.queue_scroll.setFrameShape(QFrame.NoFrame)
        self.queue_container = QWidget()
        self.queue_layout = QVBoxLayout(self.queue_container)
        self.queue_layout.setContentsMargins(0, 0, 0, 0)
        self.queue_layout.setSpacing(9)
        self.queue_scroll.setWidget(self.queue_container)
        layout.addWidget(self.queue_scroll, 1)
        return page

    def _library_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(_named(QLabel("Library"), "pageTitle"))
        layout.addWidget(_named(QLabel("Your local collection of downloaded media."), "muted"))
        self.library_list = QVBoxLayout()
        self.library_list.setSpacing(8)
        holder = QWidget()
        holder.setLayout(self.library_list)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(holder)
        scroll.setFrameShape(QFrame.NoFrame)
        layout.addWidget(scroll, 1)
        return page

    def _history_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(_named(QLabel("Activity"), "pageTitle"))
        layout.addWidget(_named(QLabel("Recent activity from this session."), "muted"))
        self.history_list = QVBoxLayout()
        self.history_list.setSpacing(8)
        holder = QWidget()
        holder.setLayout(self.history_list)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(holder)
        scroll.setFrameShape(QFrame.NoFrame)
        layout.addWidget(scroll, 1)
        return page

    def _settings_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(_named(QLabel("Settings"), "pageTitle"))
        layout.addWidget(_named(QLabel("Choose where and how SoulDown stores your media."), "muted"))
        card = _named(QFrame(), "entryCard")
        form = QVBoxLayout(card)
        form.setContentsMargins(20, 20, 20, 20)
        form.addWidget(_named(QLabel("DOWNLOAD LOCATION"), "eyebrow"))
        row = QHBoxLayout()
        self.output_label = QLineEdit(str(self.output_dir))
        self.output_label.setReadOnly(True)
        browse = QPushButton("Browse…")
        browse.clicked.connect(self._choose_output)
        row.addWidget(self.output_label, 1)
        row.addWidget(browse)
        form.addLayout(row)
        save = _named(QPushButton("Save preferences"), "primaryButton")
        save.clicked.connect(self._save_settings)
        form.addWidget(save, alignment=Qt.AlignLeft)
        layout.addWidget(card)
        layout.addStretch(1)
        return page

    def _navigate(self, index: int) -> None:
        self.pages.setCurrentIndex(index)
        for i, button in enumerate(self.nav_buttons):
            button.setChecked(i == index)
        if index == 1:
            self._refresh_library()

    def _options(self) -> DownloadOptions:
        selected = self.format_combo.currentText()
        is_video = "Video" in selected
        fmt = selected.split(" · ")[0].lower()
        quality = self.quality_combo.currentIndex()
        audio_quality = ["320", "256", "192", "128"][quality]
        video_quality = ["2160", "1080", "720", "480"][quality]
        return DownloadOptions(
            kind=MediaKind.VIDEO if is_video else MediaKind.AUDIO,
            audio_format=fmt if not is_video else "mp3",
            audio_quality=audio_quality,
            video_quality=video_quality,
            embed_thumbnail=self.metadata_check.isChecked() and (is_video or fmt != "wav"),
            embed_metadata=self.metadata_check.isChecked(),
            output_dir=self.output_dir,
        )

    def _analyze_link(self) -> None:
        url = self.url_input.text().strip()
        if not url:
            self.url_input.setFocus()
            return
        if self._analysis_thread and self._analysis_thread.isRunning():
            return
        self.analyze_button.setEnabled(False)
        self.analyze_button.setText("Analysing…")
        self._analysis_thread = QThread(self)
        self._analysis_worker = AnalysisWorker(url)
        self._analysis_worker.moveToThread(self._analysis_thread)
        self._analysis_thread.started.connect(self._analysis_worker.run)
        self._analysis_worker.succeeded.connect(self._analysis_succeeded)
        self._analysis_worker.failed.connect(self._analysis_failed)
        self._analysis_worker.finished.connect(self._analysis_thread.quit)
        self._analysis_worker.finished.connect(self._analysis_worker.deleteLater)
        self._analysis_thread.finished.connect(self._analysis_thread.deleteLater)
        self._analysis_thread.finished.connect(self._analysis_done)
        self._analysis_thread.finished.connect(self._finish_close_if_ready)
        self._analysis_thread.start()

    def _analysis_done(self) -> None:
        self.analyze_button.setEnabled(True)
        self.analyze_button.setText("Analyse link  →")
        self._analysis_thread = None

    def _analysis_succeeded(self, info: MediumInfo) -> None:
        source_url = self.url_input.text().strip()
        options = self._options()
        if info.is_playlist and info.entries:
            entries = info.entries[:100]
            added = 0
            for entry in entries:
                entry_url = entry.get("webpage_url") or entry.get("url")
                if not entry_url:
                    continue
                if not str(entry_url).startswith(("http://", "https://")):
                    # Some extractors return bare IDs instead of canonical URLs.
                    # Only normalise IDs when the source is recognisably YouTube.
                    source_host = QUrl(source_url).host().lower()
                    entry_id = entry.get("id") or str(entry_url)
                    if source_host.endswith(("youtube.com", "youtu.be")) and entry_id:
                        entry_url = "https://www.youtube.com/watch?v=" + str(entry_id)
                    else:
                        continue
                item = DownloadItem(url=str(entry_url), options=options, title=entry.get("title") or "Untitled",
                                    artist=entry.get("uploader") or info.uploader,
                                    thumbnail=entry.get("thumbnail") or "", duration=entry.get("duration"))
                self.queue.append(item)
                added += 1
            if not added:
                QMessageBox.warning(self, "Empty playlist", "No downloadable entries were found in this playlist.")
            else:
                self._add_history(f"Playlist added: {info.title} ({added} items)")
        else:
            item = DownloadItem(url=source_url, options=options, title=info.title, artist=info.uploader,
                                thumbnail=info.thumbnail, duration=info.duration)
            self.queue.append(item)
            self._add_history(f"Analysed: {info.title}")
        self.url_input.clear()
        self._refresh_queue()
        self._start_next_download()

    def _analysis_failed(self, message: str) -> None:
        QMessageBox.warning(self, "Analysis failed", message)

    def _start_next_download(self) -> None:
        if self._download_thread and self._download_thread.isRunning():
            return
        item = next((candidate for candidate in self.queue if candidate.state == DownloadState.QUEUED), None)
        if item is None:
            self._refresh_queue()
            return
        self._active_item = item
        item.state = DownloadState.DOWNLOADING
        cancel = Event()
        self._cancel_events[item.id] = cancel
        thread = QThread(self)
        worker = DownloadWorker(item, cancel)
        worker.moveToThread(thread)
        thread.started.connect(worker.run)
        worker.progress.connect(self._download_progress)
        worker.completed.connect(self._download_completed)
        worker.failed.connect(self._download_failed)
        worker.cancelled.connect(self._download_cancelled)
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(thread.deleteLater)
        thread.finished.connect(self._download_thread_finished)
        thread.finished.connect(self._finish_close_if_ready)
        self._download_thread, self._download_worker = thread, worker
        self._refresh_queue()
        thread.start()

    def _download_progress(self, item_id: str, percent: float, detail: str) -> None:
        item = self._find_item(item_id)
        if item:
            item.progress = percent
            item.metadata["detail"] = detail
            self._refresh_queue()

    def _download_completed(self, item_id: str, path: str) -> None:
        item = self._find_item(item_id)
        if item:
            item.state = DownloadState.COMPLETED
            item.progress = 100
            item.file_path = path
            self._add_history(f"Completed: {item.title}")
            self._refresh_library()

    def _download_failed(self, item_id: str, message: str) -> None:
        item = self._find_item(item_id)
        if item:
            item.state = DownloadState.FAILED
            item.error = message
            self._add_history(f"Failed: {item.title} — {message}")

    def _download_cancelled(self, item_id: str) -> None:
        item = self._find_item(item_id)
        if item:
            item.state = DownloadState.CANCELLED
            self._add_history(f"Cancelled: {item.title}")

    def _download_thread_finished(self) -> None:
        self._download_thread = None
        self._active_item = None
        self._refresh_queue()
        if self._closing:
            QTimer.singleShot(0, self.close)
        else:
            QTimer.singleShot(250, self._start_next_download)

    def _find_item(self, item_id: str) -> DownloadItem | None:
        return next((item for item in self.queue if item.id == item_id), None)

    def _refresh_queue(self) -> None:
        if not hasattr(self, "queue_layout"):
            return
        while self.queue_layout.count():
            child = self.queue_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        count = len(self.queue)
        self.queue_count.setText(f"{count} item" if count == 1 else f"{count} items")
        if not count:
            empty = QLabel("Your queue is empty. Analyse a link to get started.")
            empty.setObjectName("emptyStateText")
            empty.setAlignment(Qt.AlignCenter)
            self.queue_layout.addWidget(empty)
            return
        for item in self.queue:
            card = _named(QFrame(), "queueItem")
            row = QHBoxLayout(card)
            row.setContentsMargins(14, 11, 14, 11)
            art = QLabel("♫")
            art.setObjectName("miniCover")
            art.setFixedSize(48, 48)
            art.setAlignment(Qt.AlignCenter)
            row.addWidget(art)
            details = QVBoxLayout()
            title = QLabel(item.title or "Preparing…")
            title.setObjectName("queueTitle")
            title.setWordWrap(True)
            details.addWidget(title)
            status = {
                DownloadState.QUEUED: "Queued",
                DownloadState.ANALYZING: "Analysing",
                DownloadState.DOWNLOADING: f"Downloading · {item.progress:.0f}%",
                DownloadState.PROCESSING: "Processing",
                DownloadState.COMPLETED: "Completed",
                DownloadState.FAILED: "Failed",
                DownloadState.CANCELLED: "Cancelled",
            }.get(item.state, "Queued")
            sub = QLabel(f"{item.artist}  •  {_duration(item.duration)}  •  {status}")
            sub.setObjectName("muted")
            if item.error:
                sub.setToolTip(item.error)
            details.addWidget(sub)
            row.addLayout(details, 1)
            if item.state in {DownloadState.DOWNLOADING, DownloadState.PROCESSING}:
                progress = QProgressBar()
                progress.setRange(0, 100)
                progress.setValue(int(item.progress))
                progress.setFixedWidth(120)
                row.addWidget(progress)
                cancel = QPushButton("Cancel")
                cancel.clicked.connect(lambda checked=False, iid=item.id: self._cancel_download(iid))
                row.addWidget(cancel)
            elif item.state in {DownloadState.FAILED, DownloadState.CANCELLED}:
                retry = QPushButton("Retry")
                retry.clicked.connect(lambda checked=False, target=item: self._retry(target))
                row.addWidget(retry)
            elif item.state == DownloadState.COMPLETED:
                open_btn = QPushButton("Open")
                open_btn.clicked.connect(lambda checked=False, p=item.file_path: QDesktopServices.openUrl(QUrl.fromLocalFile(p)) if p else None)
                row.addWidget(open_btn)
            self.queue_layout.addWidget(card)
        self.queue_layout.addStretch(1)

    def _cancel_download(self, item_id: str) -> None:
        event = self._cancel_events.get(item_id)
        if event:
            event.set()

    def _retry(self, item: DownloadItem) -> None:
        item.state = DownloadState.QUEUED
        item.progress = 0
        item.error = ""
        self._refresh_queue()
        self._start_next_download()

    def _add_history(self, message: str) -> None:
        if not hasattr(self, "history_list"):
            return
        label = _named(QLabel(message), "historyItem")
        label.setWordWrap(True)
        self.history_list.insertWidget(0, label)

    def _refresh_library(self) -> None:
        if not hasattr(self, "library_list"):
            return
        while self.library_list.count():
            child = self.library_list.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        self.output_dir.mkdir(parents=True, exist_ok=True)
        files = sorted((p for p in self.output_dir.rglob("*") if p.is_file() and p.suffix.lower() in
                        {".mp3", ".m4a", ".wav", ".flac", ".mp4", ".mkv", ".webm"}), key=lambda p: p.stat().st_mtime, reverse=True)
        if not files:
            self.library_list.addWidget(_named(QLabel("Your library is empty. Downloaded files will appear here."), "emptyStateText"))
        for path in files[:500]:
            row = _named(QFrame(), "queueItem")
            line = QHBoxLayout(row)
            line.addWidget(_named(QLabel("♫"), "miniCover"))
            label = _named(QLabel(path.name), "queueTitle")
            label.setWordWrap(True)
            line.addWidget(label, 1)
            open_btn = QPushButton("Open")
            open_btn.clicked.connect(lambda checked=False, p=path: QDesktopServices.openUrl(QUrl.fromLocalFile(str(p))))
            line.addWidget(open_btn)
            self.library_list.addWidget(row)

    def _choose_output(self) -> None:
        selected = QFileDialog.getExistingDirectory(self, "Download location", str(self.output_dir))
        if selected:
            self.output_dir = Path(selected)
            self.output_label.setText(selected)

    def _save_settings(self) -> None:
        try:
            self.settings.save({"output_dir": str(self.output_dir)})
        except OSError as exc:
            QMessageBox.warning(self, "Could not save settings", str(exc))
            return
        QMessageBox.information(self, "Settings saved", "Your download location has been saved.")

    def _finish_close_if_ready(self) -> None:
        download_running = self._download_thread and self._download_thread.isRunning()
        analysis_running = self._analysis_thread and self._analysis_thread.isRunning()
        if self._closing and not (download_running or analysis_running):
            QTimer.singleShot(0, self.close)

    def closeEvent(self, event) -> None:
        download_running = self._download_thread and self._download_thread.isRunning()
        analysis_running = self._analysis_thread and self._analysis_thread.isRunning()
        if download_running or analysis_running:
            self._closing = True
            if self._active_item:
                cancel = self._cancel_events.get(self._active_item.id)
                if cancel:
                    cancel.set()
            event.ignore()
            return
        super().closeEvent(event)
