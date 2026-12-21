"""Centralized visual theme for SoulDown."""

APP_STYLE = """
QMainWindow, QWidget {
    background: #080d17;
    color: #e8eefb;
    font-family: "Inter", "Segoe UI", "Noto Sans", sans-serif;
    font-size: 13px;
}
QFrame#sidebar { background: #0b1220; border-right: 1px solid #1b2a43; }
QLabel#brand { color: #f2f6ff; font-size: 23px; font-weight: 750; }
QLabel#eyebrow { color: #5798ff; font-size: 10px; font-weight: 700; letter-spacing: 2px; }
QLabel#sidebarFooter { color: #65748d; font-size: 10px; letter-spacing: 1px; }
QPushButton#navButton {
    color: #9eacc4; background: transparent; border: 0; border-radius: 9px;
    text-align: left; padding: 13px 12px; font-size: 14px;
}
QPushButton#navButton:hover { background: #111f35; color: #eaf2ff; }
QPushButton#navButton:checked {
    background: #142c50; color: #ffffff; border-left: 3px solid #3988ff;
}
QLabel#pageTitle { color: #f4f7ff; font-size: 29px; font-weight: 750; }
QLabel#sectionTitle { color: #eaf0fc; font-size: 17px; font-weight: 700; }
QLabel#muted { color: #8797b1; font-size: 13px; }
QFrame#entryCard, QFrame#featureCard, QFrame#emptyState {
    background: #0e1829; border: 1px solid #1b2c47; border-radius: 13px;
}
QLineEdit, QComboBox {
    color: #eaf1ff; background: #091321; border: 1px solid #263b5d;
    border-radius: 8px; padding: 11px 12px; min-height: 20px;
}
QLineEdit:focus, QComboBox:focus { border: 1px solid #3988ff; }
QComboBox QAbstractItemView {
    background: #101c30; color: #eaf1ff; selection-background-color: #1b4c8c;
    border: 1px solid #263b5d;
}
QPushButton#primaryButton {
    color: white; background: #1768d8; border: 1px solid #3187ff;
    border-radius: 8px; padding: 11px 17px; font-weight: 700;
}
QPushButton#primaryButton:hover { background: #247cf0; }
QFrame#artworkPlaceholder {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #102b55, stop:0.55 #14203d, stop:1 #281a48);
    border: 1px solid #294c80; border-radius: 12px;
}
QLabel#artworkIcon { color: #66a8ff; font-size: 64px; font-weight: 700; }
QLabel#artworkCaption { color: #9bbdf0; font-size: 10px; letter-spacing: 3px; }
QLabel#featureTitle { color: #f0f5ff; font-size: 22px; font-weight: 700; }
QLabel#emptyIcon { color: #4a82ca; font-size: 28px; }
QLabel#emptyTitle { color: #dce7fa; font-size: 15px; font-weight: 650; }
"""
