"""Central dark cybersecurity lab theme and QSS stylesheet."""

PALETTE = {
    "bg_root": "#070b0f",
    "bg_sidebar": "#0a1016",
    "bg_panel": "#10171f",
    "bg_panel_alt": "#141d26",
    "border": "#1f2e3a",
    "border_glow": "#00ff88",
    "text_primary": "#e6f2ef",
    "text_secondary": "#8ba3b0",
    "text_muted": "#546b78",
    "neon_green": "#00ff88",
    "muted_red": "#ff4655",
    "amber": "#fbbf24",
    "cyan": "#38bdf8",
}

DARK_LAB_QSS = """
* {
    font-family: "Consolas", "Cascadia Mono", "Courier New", monospace;
    color: #e6f2ef;
}

QMainWindow, QWidget#rootWindow {
    background-color: #070b0f;
}

QFrame#sidebar {
    background-color: #0a1016;
    border-right: 1px solid #1f2e3a;
}

QPushButton.navBtn {
    background-color: transparent;
    color: #8ba3b0;
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 10px 14px;
    text-align: left;
    font-size: 13px;
}

QPushButton.navBtn:hover {
    background-color: #121c25;
    color: #e6f2ef;
    border: 1px solid #243847;
}

QPushButton.navBtn[active="true"] {
    background-color: #0f241c;
    color: #00ff88;
    border: 1px solid #00ff88;
    font-weight: bold;
}

QFrame.panel {
    background-color: #10171f;
    border: 1px solid #1f2e3a;
    border-radius: 10px;
}

QFrame.statCard {
    background-color: #10171f;
    border: 1px solid #213440;
    border-radius: 10px;
}

QFrame.virusCard {
    background-color: #10171f;
    border: 1px solid #1f2e3a;
    border-radius: 10px;
}

QFrame.virusCard:hover {
    background-color: #141f2a;
    border: 1px solid #00ff88;
}

QPushButton.primaryBtn {
    background-color: #0d2b1f;
    color: #00ff88;
    border: 1px solid #00ff88;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: bold;
    font-size: 12px;
}

QPushButton.primaryBtn:hover {
    background-color: #00ff88;
    color: #070b0f;
}

QPushButton.primaryBtn:disabled {
    background-color: #121a21;
    color: #4a5f6c;
    border-color: #243440;
}

QPushButton.warnBtn {
    background-color: #29200d;
    color: #fbbf24;
    border: 1px solid #fbbf24;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: bold;
    font-size: 12px;
}

QPushButton.warnBtn:hover {
    background-color: #fbbf24;
    color: #070b0f;
}

QPushButton.warnBtn:disabled {
    background-color: #121a21;
    color: #4a5f6c;
    border-color: #243440;
}

QPushButton.dangerBtn {
    background-color: #2a1015;
    color: #ff4655;
    border: 1px solid #ff4655;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: bold;
    font-size: 12px;
}

QPushButton.dangerBtn:hover {
    background-color: #ff4655;
    color: #070b0f;
}

QPushButton.dangerBtn:disabled {
    background-color: #121a21;
    color: #4a5f6c;
    border-color: #243440;
}

QPushButton.emergencyBtn {
    background-color: #3a0c14;
    color: #ff5c6c;
    border: 2px solid #ff4655;
    border-radius: 6px;
    padding: 10px 14px;
    font-weight: bold;
    font-size: 12px;
}

QPushButton.emergencyBtn:hover {
    background-color: #ff4655;
    color: #070b0f;
}

QLineEdit, QComboBox {
    background-color: #0b1117;
    border: 1px solid #243642;
    border-radius: 6px;
    padding: 7px 10px;
    color: #e6f2ef;
    font-size: 12px;
}

QLineEdit:focus, QComboBox:focus {
    border: 1px solid #00ff88;
}

QProgressBar {
    background-color: #0a1016;
    border: 1px solid #22323d;
    border-radius: 5px;
    text-align: center;
    height: 16px;
    font-size: 11px;
    color: #e6f2ef;
}

QProgressBar::chunk {
    background-color: #00ff88;
    border-radius: 4px;
}

QSlider::groove:horizontal {
    height: 6px;
    background: #1c2a35;
    border-radius: 3px;
}

QSlider::sub-page:horizontal {
    background: #00ff88;
    border-radius: 3px;
}

QSlider::handle:horizontal {
    background: #e6f2ef;
    border: 2px solid #00ff88;
    width: 14px;
    margin: -5px 0;
    border-radius: 7px;
}

QTextEdit#terminalOutput {
    background-color: #060a0e;
    border: 1px solid #1e2e39;
    border-radius: 8px;
    padding: 10px;
    font-size: 12px;
}

QScrollArea {
    border: none;
    background-color: transparent;
}

QScrollBar:vertical {
    background: #0a1016;
    width: 10px;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background: #243847;
    border-radius: 5px;
    min-height: 24px;
}

QScrollBar::handle:vertical:hover {
    background: #00ff88;
}
"""
