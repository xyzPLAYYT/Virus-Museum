"""Persistent navigation sidebar with museum logo and emergency stop."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QPixmap
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from core.settings import get_asset_path

NAV_ITEMS = [
    ("dashboard", "  Dashboard"),
    ("collection", "  Virus Collection"),
    ("active", "  Active Simulations"),
    ("logs", "  Research Logs"),
    ("settings", "  Settings"),
    ("about", "  About"),
]


class Sidebar(QFrame):
    """Left navigation bar for the Virus Museum."""

    navigate = Signal(str)
    emergency_stop = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setFixedWidth(240)
        self._buttons: dict[str, QPushButton] = {}
        self._active_badge: QLabel | None = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 18, 16, 16)
        layout.setSpacing(8)

        # Logo Header
        header = QHBoxLayout()
        header.setSpacing(10)
        logo_label = QLabel()
        logo_path = get_asset_path("icons", "museum_logo.png")
        if logo_path.exists():
            pix = QPixmap(str(logo_path)).scaled(
                42,
                42,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            logo_label.setPixmap(pix)
        else:
            logo_label.setText("[VM]")
            logo_label.setStyleSheet("color: #00ff88; font-weight: bold; font-size: 16px;")

        title_col = QVBoxLayout()
        title_col.setSpacing(0)
        title = QLabel("VIRUS MUSEUM")
        title.setFont(QFont("Consolas", 13, QFont.Weight.Bold))
        title.setStyleSheet("color: #00ff88;")
        subtitle = QLabel("DIGITAL LAB // v1.0")
        subtitle.setStyleSheet("color: #617a88; font-size: 10px;")
        title_col.addWidget(title)
        title_col.addWidget(subtitle)
        header.addWidget(logo_label)
        header.addLayout(title_col)
        layout.addLayout(header)

        layout.addSpacing(12)

        section_lbl = QLabel("NAVIGATION")
        section_lbl.setStyleSheet("color: #4f6775; font-size: 10px; font-weight: bold; padding-left: 6px;")
        layout.addWidget(section_lbl)

        for key, label in NAV_ITEMS:
            btn = QPushButton(label)
            btn.setProperty("class", "navBtn")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked=False, k=key: self.navigate.emit(k))
            self._buttons[key] = btn
            layout.addWidget(btn)

        self._active_badge = QLabel("ACTIVE SIMS: 0")
        self._active_badge.setStyleSheet(
            "background-color: #0d161d; color: #8ba3b0; border: 1px solid #1f2e3a; "
            "border-radius: 6px; padding: 6px 10px; font-size: 11px;"
        )
        layout.addSpacing(10)
        layout.addWidget(self._active_badge)

        layout.addStretch(1)

        safety_lbl = QLabel("SANDBOX MODE: SAFE\nNO SYSTEM ACCESS")
        safety_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        safety_lbl.setStyleSheet("color: #4d7a69; font-size: 10px; padding: 6px;")
        layout.addWidget(safety_lbl)

        estop_btn = QPushButton("EMERGENCY STOP ALL")
        estop_btn.setProperty("class", "emergencyBtn")
        estop_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        estop_btn.setToolTip("Immediately halt all running simulations (Ctrl+Shift+Esc)")
        estop_btn.clicked.connect(self.emergency_stop.emit)
        layout.addWidget(estop_btn)

        self.set_active("dashboard")

    def set_active(self, key: str) -> None:
        for k, btn in self._buttons.items():
            btn.setProperty("active", k == key)
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def update_active_count(self, count: int) -> None:
        if self._active_badge is None:
            return
        self._active_badge.setText(f"ACTIVE SIMS: {count}")
        color = "#00ff88" if count > 0 else "#8ba3b0"
        border = "#00ff88" if count > 0 else "#1f2e3a"
        self._active_badge.setStyleSheet(
            f"background-color: #0d161d; color: {color}; border: 1px solid {border}; "
            "border-radius: 6px; padding: 6px 10px; font-size: 11px; font-weight: bold;"
        )
