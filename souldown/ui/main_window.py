"""Main SoulDown window — UI foundation for the 2.0 rebuild."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox,
    QPushButton, QComboBox, QStackedWidget, QVBoxLayout, QWidget,
)

from .theme import APP_STYLE


class MainWindow(QMainWindow):
    """Dark, album-art-led interface with a compact navigation rail."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("SoulDown 2.0")
        self.setMinimumSize(980, 680)
        self.resize(1180, 780)
        self.setStyleSheet(APP_STYLE)
        self._build_ui()

    def _build_ui(self) -> None:
        root = QWidget()
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(218)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(18, 24, 18, 18)
        side.setSpacing(10)

        brand = QLabel("♫  SoulDown")
        brand.setObjectName("brand")
        side.addWidget(brand)
        version = QLabel("MUSIC IS YOUR SOUL")
        version.setObjectName("eyebrow")
        side.addWidget(version)
        side.addSpacing(28)

        self.pages = QStackedWidget()
        self.nav_buttons: list[QPushButton] = []
        page_specs = [
            ("⌂   Inicio", self._home_page()),
            ("♫   Biblioteca", self._placeholder_page("Tu biblioteca", "Aquí encontrarás tu música descargada.")),
            ("◷   Historial", self._placeholder_page("Historial", "Tus descargas recientes aparecerán aquí.")),
            ("⚙   Configuración", self._placeholder_page("Configuración", "Preferencias de descarga y almacenamiento.")),
        ]
        for index, (label, page) in enumerate(page_specs):
            button = QPushButton(label)
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.clicked.connect(lambda checked=False, i=index: self._navigate(i))
            self.nav_buttons.append(button)
            side.addWidget(button)
            self.pages.addWidget(page)

        side.addStretch(1)
        footer = QLabel("SOULDown 2.0 · PREVIEW")
        footer.setObjectName("sidebarFooter")
        side.addWidget(footer)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(34, 28, 34, 28)
        content_layout.addWidget(self.pages)

        root_layout.addWidget(sidebar)
        root_layout.addWidget(content, 1)
        self.setCentralWidget(root)
        self._navigate(0)

    def _navigate(self, index: int) -> None:
        self.pages.setCurrentIndex(index)
        for i, button in enumerate(self.nav_buttons):
            button.setChecked(i == index)

    def _home_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(18)

        heading = QLabel("Descubre. Descarga. Disfruta.")
        heading.setObjectName("pageTitle")
        subtitle = QLabel("Pega un enlace para preparar tu descarga.")
        subtitle.setObjectName("muted")
        layout.addWidget(heading)
        layout.addWidget(subtitle)

        entry = QFrame()
        entry.setObjectName("entryCard")
        entry_layout = QVBoxLayout(entry)
        entry_layout.setContentsMargins(20, 18, 20, 18)
        entry_layout.setSpacing(12)
        entry_layout.addWidget(QLabel("ENLACE"))
        row = QHBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Pega aquí un enlace de vídeo o playlist…")
        self.url_input.setClearButtonEnabled(True)
        self.analyze_button = QPushButton("Analizar enlace  →")
        self.analyze_button.setObjectName("primaryButton")
        self.analyze_button.clicked.connect(self._analyze_link)
        row.addWidget(self.url_input, 1)
        row.addWidget(self.analyze_button)
        entry_layout.addLayout(row)
        layout.addWidget(entry)

        section_row = QHBoxLayout()
        section_title = QLabel("Tu espacio de descargas")
        section_title.setObjectName("sectionTitle")
        section_row.addWidget(section_title)
        section_row.addStretch(1)
        eyebrow = QLabel("PREPARADO PARA TU MÚSICA")
        eyebrow.setObjectName("eyebrow")
        section_row.addWidget(eyebrow)
        layout.addLayout(section_row)

        feature = QFrame()
        feature.setObjectName("featureCard")
        feature_layout = QHBoxLayout(feature)
        feature_layout.setContentsMargins(22, 22, 22, 22)
        feature_layout.setSpacing(22)
        artwork = QFrame()
        artwork.setObjectName("artworkPlaceholder")
        artwork.setFixedSize(168, 168)
        art_layout = QVBoxLayout(artwork)
        art_layout.addStretch(1)
        art_icon = QLabel("♫")
        art_icon.setAlignment(Qt.AlignCenter)
        art_icon.setObjectName("artworkIcon")
        art_layout.addWidget(art_icon)
        art_caption = QLabel("SOULDOWN")
        art_caption.setAlignment(Qt.AlignCenter)
        art_caption.setObjectName("artworkCaption")
        art_layout.addWidget(art_caption)
        art_layout.addStretch(1)
        feature_layout.addWidget(artwork)

        details = QVBoxLayout()
        tag = QLabel("UNA EXPERIENCIA MÁS SENCILLA")
        tag.setObjectName("eyebrow")
        details.addWidget(tag)
        title = QLabel("Todo empieza con un enlace.")
        title.setObjectName("featureTitle")
        details.addWidget(title)
        description = QLabel(
            "SoulDown analizará el contenido y te permitirá elegir formato y calidad "
            "antes de añadirlo a la cola. Las carátulas y los metadatos se mostrarán "
            "cuando estén disponibles."
        )
        description.setObjectName("muted")
        description.setWordWrap(True)
        details.addWidget(description)
        details.addStretch(1)
        options = QHBoxLayout()
        self.format_combo = QComboBox()
        self.format_combo.addItems(["Audio · MP3", "Audio · M4A", "Vídeo · MP4"])
        self.quality_combo = QComboBox()
        self.quality_combo.addItems(["Calidad alta", "Calidad media", "Calidad baja"])
        options.addWidget(self.format_combo)
        options.addWidget(self.quality_combo)
        details.addLayout(options)
        feature_layout.addLayout(details, 1)
        layout.addWidget(feature)

        queue_header = QHBoxLayout()
        queue_title = QLabel("Cola de descargas")
        queue_title.setObjectName("sectionTitle")
        queue_header.addWidget(queue_title)
        queue_header.addStretch(1)
        self.queue_count = QLabel("0 elementos")
        self.queue_count.setObjectName("muted")
        queue_header.addWidget(self.queue_count)
        layout.addLayout(queue_header)

        empty_queue = QFrame()
        empty_queue.setObjectName("emptyState")
        empty_layout = QVBoxLayout(empty_queue)
        empty_layout.setContentsMargins(18, 24, 18, 24)
        empty = QLabel("✧")
        empty.setObjectName("emptyIcon")
        empty.setAlignment(Qt.AlignCenter)
        empty_layout.addWidget(empty)
        message = QLabel("Tu cola está tranquila por ahora")
        message.setObjectName("emptyTitle")
        message.setAlignment(Qt.AlignCenter)
        empty_layout.addWidget(message)
        hint = QLabel("Analiza un enlace para añadir tu primera descarga.")
        hint.setObjectName("muted")
        hint.setAlignment(Qt.AlignCenter)
        empty_layout.addWidget(hint)
        layout.addWidget(empty_queue)
        layout.addStretch(1)
        return page

    @staticmethod
    def _placeholder_page(title: str, description: str) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addStretch(1)
        heading = QLabel(title)
        heading.setObjectName("pageTitle")
        layout.addWidget(heading)
        text = QLabel(description)
        text.setObjectName("muted")
        layout.addWidget(text)
        layout.addStretch(1)
        return page

    def _analyze_link(self) -> None:
        value = self.url_input.text().strip()
        if not value:
            QMessageBox.information(self, "Falta un enlace", "Pega un enlace para poder analizarlo.")
            self.url_input.setFocus()
            return
        QMessageBox.information(
            self,
            "Motor en desarrollo",
            "La nueva interfaz ya está preparada. La integración del motor de análisis y descarga "
            "se implementará en la siguiente fase.",
        )
