"""About & Safety Guarantee view."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QPixmap
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from core.settings import get_asset_path


class AboutView(QWidget):
    """Information and safety statement for the Virus Museum."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 22, 28, 22)
        root.setSpacing(16)

        header = QHBoxLayout()
        logo = QLabel()
        logo_path = get_asset_path("icons", "museum_logo.png")
        if logo_path.exists():
            logo.setPixmap(
                QPixmap(str(logo_path)).scaled(
                    68, 68, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
                )
            )
        tcol = QVBoxLayout()
        title = QLabel("VIRUS MUSEUM — A Collection of Digital Nightmares")
        title.setFont(QFont("Consolas", 17, QFont.Weight.Bold))
        title.setStyleSheet("color: #00ff88;")
        sub = QLabel("Version 1.0  •  Fictional Cybersecurity Research & Visual Art Showcase")
        sub.setStyleSheet("color: #8ba3b0; font-size: 12px;")
        tcol.addWidget(title)
        tcol.addWidget(sub)
        header.addWidget(logo)
        header.addLayout(tcol, 1)
        root.addLayout(header)

        safety = QFrame()
        safety.setProperty("class", "panel")
        sv = QVBoxLayout(safety)
        sv.setContentsMargins(20, 18, 20, 18)
        sv.setSpacing(8)
        s_hdr = QLabel("100% SAFE SIMULATION GUARANTEE")
        s_hdr.setStyleSheet("color: #00ff88; font-size: 12px; font-weight: bold;")
        s_body = QLabel(
            "Every exhibit inside VIRUS MUSEUM is purely fictional and rendered inside the "
            "application's own window using Qt QPainter graphics.\n\n"
            "• Never modifies Windows files, system settings, or the registry\n"
            "• Never encrypts, deletes, scans, or accesses personal user files\n"
            "• Never executes external shell commands or disables security tools\n"
            "• Never controls the real mouse cursor or keyboard\n"
            "• Never creates overlays outside this window or startup persistence\n"
            "• Global Emergency Stop (Ctrl+Shift+Esc) instantly halts all effects"
        )
        s_body.setWordWrap(True)
        s_body.setStyleSheet("color: #cddde5; font-size: 12px; line-height: 1.5;")
        sv.addWidget(s_hdr)
        sv.addWidget(s_body)
        root.addWidget(safety)

        tech = QFrame()
        tech.setProperty("class", "panel")
        tv = QVBoxLayout(tech)
        tv.setContentsMargins(20, 18, 20, 18)
        tv.setSpacing(6)
        t_hdr = QLabel("ARCHITECTURE & TECHNOLOGY")
        t_hdr.setStyleSheet("color: #38bdf8; font-size: 12px; font-weight: bold;")
        t_body = QLabel(
            "Built with Python 3.14-compatible libraries: PySide6 (Qt 6 widgets, QPainter, "
            "QTimer, QSoundEffect), NumPy (pixel grid & audio synthesis), and Pillow (asset icons).\n"
            "Includes 12 modular simulation files, a centralized SimulationManager, persistent JSON "
            "settings, and a terminal-style ResearchLogger."
        )
        t_body.setWordWrap(True)
        t_body.setStyleSheet("color: #b5cad5; font-size: 12px;")
        tv.addWidget(t_hdr)
        tv.addWidget(t_body)
        root.addWidget(tech)
        root.addStretch(1)
