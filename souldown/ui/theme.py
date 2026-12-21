"""Centralized, restrained dark theme for SoulDown."""
APP_STYLE = """
* { font-family: "Inter", "Segoe UI", "Noto Sans", sans-serif; font-size: 13px; }
QMainWindow, QWidget { background: #0a0f19; color: #e8edf7; }
QFrame#sidebar { background: #0c1422; border-right: 1px solid #1d2a3e; }
QLabel#brand { color: #f5f8ff; font-size: 23px; font-weight: 800; }
QLabel#eyebrow { color: #6ca8ff; font-size: 10px; font-weight: 750; letter-spacing: 1.5px; }
QLabel#sidebarFooter { color: #66758c; font-size: 10px; letter-spacing: 1px; }
QPushButton#navButton { color: #98a7bd; background: transparent; border: 0; border-radius: 9px; text-align: left; padding: 13px 12px; font-size: 14px; }
QPushButton#navButton:hover { background: #142238; color: #f2f6ff; }
QPushButton#navButton:checked { background: #172d4b; color: #ffffff; border-left: 3px solid #4b96ff; }
QLabel#pageTitle { color: #f4f7ff; font-size: 30px; font-weight: 780; }
QLabel#sectionTitle { color: #eaf0fb; font-size: 17px; font-weight: 720; }
QLabel#muted { color: #8d9bb0; font-size: 12px; }
QFrame#entryCard, QFrame#featureCard, QFrame#optionsCard { background: #101b2c; border: 1px solid #20314a; border-radius: 14px; }
QFrame#queueItem { background: #101a2a; border: 1px solid #1d2c43; border-radius: 11px; }
QLineEdit, QComboBox { color: #edf3ff; background: #0b1422; border: 1px solid #2a3d59; border-radius: 8px; padding: 11px 12px; min-height: 20px; selection-background-color: #245c9e; }
QLineEdit:focus, QComboBox:focus { border: 1px solid #4b96ff; }
QComboBox QAbstractItemView { background: #101c30; color: #eaf1ff; selection-background-color: #245c9e; border: 1px solid #2a3d59; }
QPushButton { color: #cbd6e7; background: #18263a; border: 1px solid #2a3d59; border-radius: 8px; padding: 9px 13px; }
QPushButton:hover { background: #203653; color: white; }
QPushButton:disabled { color: #66758c; background: #121c2b; }
QPushButton#primaryButton { color: white; background: #246fd0; border: 1px solid #3989f2; border-radius: 8px; padding: 11px 17px; font-weight: 750; }
QPushButton#primaryButton:hover { background: #3184eb; }
QLabel#featureTitle { color: #f0f5ff; font-size: 20px; font-weight: 720; }
QLabel#coverPlaceholder { color: #86baff; font-size: 38px; font-weight: 700; background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #17365e,stop:1 #282044); border: 1px solid #34527b; border-radius: 12px; }
QLabel#miniCover { color: #80b4ff; font-size: 23px; background: #1a2c46; border-radius: 8px; padding: 7px; }
QLabel#queueTitle { color: #eaf1fc; font-weight: 650; }
QLabel#emptyStateText { color: #8190a7; background: #101a2a; border: 1px dashed #2a3b54; border-radius: 12px; padding: 24px; }
QLabel#historyItem { color: #b7c5d9; background: #101a2a; border: 1px solid #1d2c43; border-radius: 8px; padding: 12px; }
QProgressBar { color: #eaf1fc; background: #0b1422; border: 1px solid #273b56; border-radius: 5px; text-align: center; min-height: 9px; max-height: 9px; }
QProgressBar::chunk { background: #3989f2; border-radius: 4px; }
QCheckBox { color: #aab8cc; spacing: 7px; }
QScrollArea { border: none; background: transparent; }
"""
