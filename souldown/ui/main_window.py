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
from ..services.downloader import Downloader, MediaInfo
from ..workers.analysis_worker import AnalysisWorker
from ..workers.download_worker import DownloadWorker
from .theme import APP_STYLE


def _named(widget: QWidget, name: str) -> QWidget:
    widget.setObjectName(name)
    return widget


def _duration(seconds: int | None) -> str:
    if not seconds:
        return "Duración desconocida"
    minutes, secs = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes}:{secs:02d}"


class MainWindow(QMainWindow):
    """Desktop UI. All network and download work runs outside the GUI thread."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("SoulDown")
        self.setMinimumSize(980, 680)
        self.resize(1240, 820)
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
        self._download_thread: QThread | None = None
        self._build_ui()
        self._refresh_queue()
        self._refresh_library()

    def _build_ui(self) -> None:
        root = QWidget()
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        sidebar = QFrame(objectName="sidebar")
        sidebar.setFixedWidth(224)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(20, 26, 20, 20)
        side.setSpacing(9)
        brand = QLabel("◉  SoulDown", objectName="brand")
        side.addWidget(brand)
        side.addWidget(QLabel("MUSIC IS YOUR SOUL", objectName="eyebrow"))
        side.addSpacing(30)

        self.pages = QStackedWidget()
        self.nav_buttons: list[QPushButton] = []
        for index, (label, page) in enumerate([
            ("⌂   Inicio", self._home_page()),
            ("♫   Biblioteca", self._library_page()),
            ("◷   Historial", self._history_page()),
            ("⚙   Configuración", self._settings_page()),
        ]):
            button = QPushButton(label, objectName="navButton")
            button.setCheckable(True)
            button.clicked.connect(lambda checked=False, i=index: self._navigate(i))
            self.nav_buttons.append(button)
            side.addWidget(button)
            self.pages.addWidget(page)
        side.addStretch(1)
        side.addWidget(QLabel("SOULDown 2.0  •  DESKTOP", objectName="sidebarFooter"))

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
        layout.addWidget(QLabel("Tu música, a tu manera.", objectName="pageTitle"))
        layout.addWidget(QLabel("Pega un enlace, elige cómo guardarlo y deja que SoulDown haga el resto.", objectName="muted"))

        entry = QFrame(objectName="entryCard")
        el = QVBoxLayout(entry)
        el.setContentsMargins(20, 18, 20, 18)
        el.setSpacing(11)
        el.addWidget(QLabel("AÑADIR CONTENIDO", objectName="eyebrow"))
        row = QHBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://…  Pega un enlace de vídeo, audio o playlist")
        self.url_input.setClearButtonEnabled(True)
        self.url_input.returnPressed.connect(self._analyze_link)
        self.analyze_button = QPushButton("Analizar enlace  →", objectName="primaryButton")
        self.analyze_button.clicked.connect(self._analyze_link)
        row.addWidget(self.url_input, 1)
        row.addWidget(self.analyze_button)
        el.addLayout(row)
        layout.addWidget(entry)

        options = QFrame(objectName="optionsCard")
        ol = QHBoxLayout(options)
        ol.setContentsMargins(18, 12, 18, 12)
        ol.addWidget(QLabel("FORMATO", objectName="eyebrow"))
        self.format_combo = QComboBox()
        self.format_combo.addItems(["MP3 · Audio", "M4A · Audio", "WAV · Audio", "MP4 · Vídeo"])
        self.format_combo.setMinimumWidth(150)
        ol.addWidget(self.format_combo)
        ol.addSpacing(12)
        ol.addWidget(QLabel("CALIDAD", objectName="eyebrow"))
        self.quality_combo = QComboBox()
        self.quality_combo.addItems(["Máxima", "Alta", "Media", "Baja"])
        self.quality_combo.setMinimumWidth(130)
        ol.addWidget(self.quality_combo)
        ol.addStretch(1)
        self.metadata_check = QCheckBox("Incluir metadatos y carátula")
        self.metadata_check.setChecked(True)
        ol.addWidget(self.metadata_check)
        layout.addWidget(options)

        feature = QFrame(objectName="featureCard")
        fl = QHBoxLayout(feature)
        fl.setContentsMargins(22, 18, 22, 18)
        fl.setSpacing(18)
        self.cover = QLabel("♫", objectName="coverPlaceholder")
        self.cover.setFixedSize(88, 88)
        self.cover.setAlignment(Qt.AlignCenter)
        fl.addWidget(self.cover)
        info = QVBoxLayout()
        info.addWidget(QLabel("FLUJO DE TRABAJO", objectName="eyebrow"))
        info.addWidget(QLabel("De enlace a biblioteca.", objectName="featureTitle"))
        info.addWidget(QLabel("Análisis, descarga y organización en un único lugar. Los trabajos se ejecutan en segundo plano.", objectName="muted"))
        fl.addLayout(info, 1)
        layout.addWidget(feature)

        header = QHBoxLayout()
        header.addWidget(QLabel("Cola de descargas", objectName="sectionTitle"))
        header.addStretch(1)
        self.queue_count = QLabel("0 elementos", objectName="muted")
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
        layout.addWidget(QLabel("Biblioteca", objectName="pageTitle"))
        layout.addWidget(QLabel("Tu colección local de archivos descargados.", objectName="muted"))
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
        layout.addWidget(QLabel("Historial", objectName="pageTitle"))
        layout.addWidget(QLabel("Actividad de esta sesión.", objectName="muted"))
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
        layout.addWidget(QLabel("Configuración", objectName="pageTitle"))
        layout.addWidget(QLabel("Ajusta dónde y cómo se guarda tu música.", objectName="muted"))
        card = QFrame(objectName="entryCard")
        form = QVBoxLayout(card)
        form.setContentsMargins(20, 20, 20, 20)
        form.addWidget(QLabel("CARPETA DE DESCARGAS", objectName="eyebrow"))
        row = QHBoxLayout()
        self.output_label = QLineEdit(str(self.output_dir))
        self.output_label.setReadOnly(True)
        browse = QPushButton("Elegir carpeta")
        browse.clicked.connect(self._choose_output)
        row.addWidget(self.output_label, 1)
        row.addWidget(browse)
        form.addLayout(row)
        save = QPushButton("Guardar preferencias", objectName="primaryButton")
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
        is_video = "Vídeo" in selected
        fmt = selected.split(" · ")[0].lower()
        quality = self.quality_combo.currentIndex()
        audio_quality = ["320", "256", "192", "128"][quality]
        video_quality = ["2160", "1080", "720", "480"][quality]
        return DownloadOptions(
            kind=MediaKind.VIDEO if is_video else MediaKind.AUDIO,
            audio_format=fmt if not is_video else "mp3",
            audio_quality=audio_quality,
            video_quality=video_quality,
            embed_thumbnail=self.metadata_check.isChecked() and not is_video,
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
        self.analyze_button.setText("Analizando…")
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
        self._analysis_thread.start()

    def _analysis_done(self) -> None:
        self.analyze_button.setEnabled(True)
        self.analyze_button.setText("Analizar enlace  →")
        self._analysis_thread = None

    def _analysis_succeeded(self, info: MediaInfo) -> None:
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
                    entry_url = source_url.rstrip("/") + "/" + str(entry_url).lstrip("/")
                item = DownloadItem(url=str(entry_url), options=options, title=entry.get("title") or "Sin título",
                                    artist=entry.get("uploader") or info.uploader,
                                    thumbnail=entry.get("thumbnail") or "", duration=entry.get("duration"))
                self.queue.append(item)
                added += 1
            if not added:
                QMessageBox.warning(self, "Playlist vacía", "No se han encontrado elementos descargables en esta playlist.")
            else:
                self._add_history(f"Playlist añadida: {info.title} ({added} elementos)")
        else:
            item = DownloadItem(url=source_url, options=options, title=info.title, artist=info.uploader,
                                thumbnail=info.thumbnail, duration=info.duration)
            self.queue.append(item)
            self._add_history(f"Analizado: {info.title}")
        self.url_input.clear()
        self._refresh_queue()
        self._start_next_download()

    def _analysis_failed(self, message: str) -> None:
        QMessageBox.warning(self, "No se pudo analizar", message)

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
            self._add_history(f"Completado: {item.title}")
            self._refresh_library()

    def _download_failed(self, item_id: str, message: str) -> None:
        item = self._find_item(item_id)
        if item:
            item.state = DownloadState.FAILED
            item.error = message
            self._add_history(f"Error: {item.title} — {message}")

    def _download_cancelled(self, item_id: str) -> None:
        item = self._find_item(item_id)
        if item:
            item.state = DownloadState.CANCELLED
            self._add_history(f"Cancelado: {item.title}")

    def _download_thread_finished(self) -> None:
        self._download_thread = None
        self._active_item = None
        self._refresh_queue()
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
        self.queue_count.setText(f"{count} elemento" if count == 1 else f"{count} elementos")
        if not count:
            empty = QLabel("Tu cola está vacía. Analiza un enlace para empezar.")
            empty.setObjectName("emptyStateText")
            empty.setAlignment(Qt.AlignCenter)
            self.queue_layout.addWidget(empty)
            return
        for item in self.queue:
            card = QFrame(objectName="queueItem")
            row = QHBoxLayout(card)
            row.setContentsMargins(14, 11, 14, 11)
            art = QLabel("♫")
            art.setObjectName("miniCover")
            art.setFixedSize(48, 48)
            art.setAlignment(Qt.AlignCenter)
            row.addWidget(art)
            details = QVBoxLayout()
            title = QLabel(item.title or "Preparando…")
            title.setObjectName("queueTitle")
            title.setWordWrap(True)
            details.addWidget(title)
            status = {
                DownloadState.QUEUED: "En cola",
                DownloadState.ANALYZING: "Analizando",
                DownloadState.DOWNLOADING: f"Descargando · {item.progress:.0f}%",
                DownloadState.PROCESSING: "Procesando",
                DownloadState.COMPLETED: "Completado",
                DownloadState.FAILED: "Error",
                DownloadState.CANCELLED: "Cancelado",
            }.get(item.state, "En cola")
            sub = QLabel(f"{item.artist}  •  {_duration(item.duration)}  •  {status}")
            sub.setObjectName("muted")
            details.addWidget(sub)
            row.addLayout(details, 1)
            if item.state in {DownloadState.DOWNLOADING, DownloadState.PROCESSING}:
                progress = QProgressBar()
                progress.setRange(0, 100)
                progress.setValue(int(item.progress))
                progress.setFixedWidth(120)
                row.addWidget(progress)
                cancel = QPushButton("Cancelar")
                cancel.clicked.connect(lambda checked=False, iid=item.id: self._cancel_download(iid))
                row.addWidget(cancel)
            elif item.state == DownloadState.FAILED:
                retry = QPushButton("Reintentar")
                retry.clicked.connect(lambda checked=False, target=item: self._retry(target))
                row.addWidget(retry)
            elif item.state == DownloadState.COMPLETED:
                open_btn = QPushButton("Abrir")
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
        label = QLabel(message, objectName="historyItem")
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
            self.library_list.addWidget(QLabel("Todavía no hay archivos en tu biblioteca.", objectName="emptyStateText"))
        for path in files[:500]:
            row = QFrame(objectName="queueItem")
            line = QHBoxLayout(row)
            line.addWidget(QLabel("♫", objectName="miniCover"))
            label = QLabel(path.name, objectName="queueTitle")
            label.setWordWrap(True)
            line.addWidget(label, 1)
            open_btn = QPushButton("Abrir")
            open_btn.clicked.connect(lambda checked=False, p=path: QDesktopServices.openUrl(QUrl.fromLocalFile(str(p))))
            line.addWidget(open_btn)
            self.library_list.addWidget(row)

    def _choose_output(self) -> None:
        selected = QFileDialog.getExistingDirectory(self, "Carpeta de descargas", str(self.output_dir))
        if selected:
            self.output_dir = Path(selected)
            self.output_label.setText(selected)

    def _save_settings(self) -> None:
        self.settings.save({"output_dir": str(self.output_dir)})
        QMessageBox.information(self, "Preferencias guardadas", "La carpeta de descargas se ha guardado correctamente.")

    def closeEvent(self, event) -> None:
        active = self._active_item
        if active and active.id in self._cancel_events:
            self._cancel_events[active.id].set()
        if self._download_thread and self._download_thread.isRunning():
            self._download_thread.quit()
            self._download_thread.wait(3000)
        if self._analysis_thread and self._analysis_thread.isRunning():
            self._analysis_thread.quit()
            self._analysis_thread.wait(3000)
        super().closeEvent(event)
