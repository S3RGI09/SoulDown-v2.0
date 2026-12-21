"""SoulDown desktop visual system: restrained graphite, slate and electric blue."""
APP_STYLE = """
* { font-family: "Inter", "Segoe UI", "Noto Sans", sans-serif; font-size: 13px; }
QMainWindow, QWidget { background: #0b0e14; color: #e8edf5; }
QFrame#sidebar { background: #0e131c; border-right: 1px solid #202938; }
QLabel#brand { color: #f7f9fc; font-size: 25px; font-weight: 800; letter-spacing: -0.8px; }
QLabel#eyebrow { color: #7caeff; font-size: 10px; font-weight: 750; letter-spacing: 1.7px; }
QLabel#sidebarFooter { color: #596679; font-size: 10px; letter-spacing: 1px; }
QPushButton#navButton { color: #9aa7b8; background: transparent; border: 1px solid transparent; border-radius: 8px; text-align: left; padding: 12px 13px; font-size: 13px; font-weight: 600; }
QPushButton#navButton:hover { background: #171f2c; color: #f5f7fb; }
QPushButton#navButton:checked { background: #18263a; color: #ffffff; border: 1px solid #263d5b; }
QLabel#pageTitle { color: #f5f7fb; font-size: 31px; font-weight: 780; letter-spacing: -0.9px; }
QLabel#sectionTitle { color: #eaf0f8; font-size: 17px; font-weight: 720; }
QLabel#muted { color: #8794a7; font-size: 12px; }
QFrame#entryCard, QFrame#featureCard, QFrame#optionsCard { background: #111925; border: 1px solid #253246; border-radius: 12px; }
QFrame#queueItem { background: #111925; border: 1px solid #202d40; border-radius: 10px; }
QLineEdit, QComboBox { color: #edf3fb; background: #0c121c; border: 1px solid #2a394e; border-radius: 8px; padding: 11px 12px; min-height: 20px; selection-background-color: #285d9c; }
QLineEdit:hover, QComboBox:hover { border-color: #405673; }
QLineEdit:focus, QComboBox:focus { border: 1px solid #5799ed; }
QComboBox QAbstractItemView { background: #111925; color: #eaf1fb; selection-background-color: #244b79; border: 1px solid #2a394e; padding: 5px; }
QPushButton { color: #cbd5e2; background: #1a2534; border: 1px solid #304057; border-radius: 8px; padding: 9px 13px; font-weight: 600; }
QPushButton:hover { background: #223248; color: white; border-color: #435b7a; }
QPushButton:pressed { background: #172335; }
QPushButton:disabled { color: #596679; background: #121923; border-color: #202a39; }
QPushButton#primaryButton { color: white; background: #286fc0; border: 1px solid #4389d9; border-radius: 8px; padding: 11px 17px; font-weight: 750; }
QPushButton#primaryButton:hover { background: #347fce; border-color: #68a6ed; }
QLabel#featureTitle { color: #f0f4fa; font-size: 20px; font-weight: 720; }
QLabel#coverPlaceholder { color: #a5c9f8; font-size: 38px; font-weight: 700; background: #172b45; border: 1px solid #345477; border-radius: 10px; }
QLabel#miniCover { color: #9fc5f5; font-size: 23px; background: #1a2a3e; border-radius: 8px; padding: 7px; }
QLabel#queueTitle { color: #eaf0f8; font-weight: 650; }
QLabel#emptyStateText { color: #8492a5; background: #111925; border: 1px dashed #34445a; border-radius: 10px; padding: 24px; }
QLabel#historyItem { color: #b7c3d2; background: #111925; border: 1px solid #202d40; border-radius: 8px; padding: 12px; }
QProgressBar { color: #eaf1fb; background: #0c121c; border: 1px solid #2a394e; border-radius: 5px; text-align: center; min-height: 8px; max-height: 8px; }
QProgressBar::chunk { background: #4a91df; border-radius: 4px; }
QCheckBox { color: #aab7c8; spacing: 7px; }
QScrollArea { border: none; background: transparent; }
QScrollBar:vertical { background: transparent; width: 9px; margin: 2px; }
QScrollBar::handle:vertical { background: #34445a; border-radius: 4px; min-height: 28px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
"""
