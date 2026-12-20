"""Main Dashboard view with laboratory telemetry, featured exhibit, and recents."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QPixmap
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from core.settings import get_asset_path
from core.simulation_manager import SimulationManager


class DashboardView(QWidget):
    """Main landing page for the Digital Plague Laboratory."""

    open_virus = Signal(str)
    open_collection = Signal()

    def __init__(self, manager: SimulationManager, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.manager = manager

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(20)

        # Welcome header
        self.heading = QLabel("Welcome to the Digital Plague Laboratory.")
        self.heading.setFont(QFont("Consolas", 20, QFont.Weight.Bold))
        self.heading.setStyleSheet("color: #00ff88;")
        sub = QLabel(
            "A contained archive of 12 fictional, harmless visual computer virus simulations."
        )
        sub.setStyleSheet("color: #8ba3b0; font-size: 12px;")
        root.addWidget(self.heading)
        root.addWidget(sub)

        # Stats row
        stats_row = QHBoxLayout()
        stats_row.setSpacing(14)
        self._discovered_val = self._build_stat_card(stats_row, "VIRUSES DISCOVERED", "0 / 12", "#00ff88")
        self._completed_val = self._build_stat_card(stats_row, "SIMULATIONS COMPLETED", "0", "#38bdf8")
        self._active_val = self._build_stat_card(stats_row, "CURRENTLY ACTIVE", "0", "#ff4655")
        self._catalog_val = self._build_stat_card(stats_row, "EXHIBIT VAULT", "12 READY", "#fbbf24")
        root.addLayout(stats_row)

        # Featured virus panel
        featured_meta = self.manager.get_metadata("final_virus")
        featured = QFrame()
        featured.setProperty("class", "panel")
        f_layout = QHBoxLayout(featured)
        f_layout.setContentsMargins(22, 20, 22, 20)
        f_layout.setSpacing(20)

        icon_lbl = QLabel()
        icon_path = get_asset_path("icons", featured_meta.icon_file)
        if icon_path.exists():
            icon_lbl.setPixmap(
                QPixmap(str(icon_path)).scaled(
                    96, 96, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
                )
            )
        f_layout.addWidget(icon_lbl)

        f_text = QVBoxLayout()
        f_text.setSpacing(6)
        badge = QLabel("FEATURED EXHIBIT  //  THREAT LEVEL 10 / 10")
        badge.setStyleSheet("color: #ff4655; font-size: 11px; font-weight: bold;")
        f_title = QLabel(featured_meta.name)
        f_title.setFont(QFont("Consolas", 16, QFont.Weight.Bold))
        f_desc = QLabel(featured_meta.description)
        f_desc.setWordWrap(True)
        f_desc.setStyleSheet("color: #b4c7d1; font-size: 12px;")
        f_text.addWidget(badge)
        f_text.addWidget(f_title)
        f_text.addWidget(f_desc)

        btn_row = QHBoxLayout()
        launch_btn = QPushButton("OPEN FEATURED EXHIBIT")
        launch_btn.setProperty("class", "dangerBtn")
        launch_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        launch_btn.clicked.connect(lambda: self.open_virus.emit(featured_meta.virus_id))
        browse_btn = QPushButton("BROWSE ALL 12 VIRUSES")
        browse_btn.setProperty("class", "primaryBtn")
        browse_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        browse_btn.clicked.connect(self.open_collection.emit)
        btn_row.addWidget(launch_btn)
        btn_row.addWidget(browse_btn)
        btn_row.addStretch(1)
        f_text.addLayout(btn_row)
        f_layout.addLayout(f_text, 1)
        root.addWidget(featured)

        # Recently explored section
        rec_header = QLabel("RECENTLY EXPLORED EXHIBITS")
        rec_header.setStyleSheet("color: #8ba3b0; font-size: 12px; font-weight: bold;")
        root.addWidget(rec_header)

        self._recent_grid = QGridLayout()
        self._recent_grid.setSpacing(12)
        root.addLayout(self._recent_grid)
        root.addStretch(1)

        self.refresh()

    def _build_stat_card(self, parent_layout: QHBoxLayout, label: str, initial: str, color: str) -> QLabel:
        card = QFrame()
        card.setProperty("class", "statCard")
        v = QVBoxLayout(card)
        v.setContentsMargins(16, 14, 16, 14)
        v.setSpacing(4)
        lbl = QLabel(label)
        lbl.setStyleSheet("color: #6f8896; font-size: 10px; font-weight: bold;")
        val = QLabel(initial)
        val.setFont(QFont("Consolas", 18, QFont.Weight.Bold))
        val.setStyleSheet(f"color: {color};")
        v.addWidget(lbl)
        v.addWidget(val)
        parent_layout.addWidget(card)
        return val

    def set_distortion_text(self, intensity: float) -> None:
        if intensity > 0.25:
            self.heading.setText("W3lc0m3 t0 th3 D1g1t4l Pl4gu3 L4b0r4t0ry.")
            self.heading.setStyleSheet("color: #f43f5e;")
        else:
            self.heading.setText("Welcome to the Digital Plague Laboratory.")
            self.heading.setStyleSheet("color: #00ff88;")

    def refresh(self) -> None:
        self._discovered_val.setText(f"{self.manager.get_discovered_count()} / 12")
        self._completed_val.setText(str(self.manager.get_completed_count()))
        self._active_val.setText(str(self.manager.get_active_count()))

        # Clear grid
        while self._recent_grid.count():
            item = self._recent_grid.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()

        recents = self.manager.get_recent_metadata()
        if not recents:
            # Show 3 starter suggestions
            recents = [
                self.manager.get_metadata("pixel_plague"),
                self.manager.get_metadata("matrix_infection"),
                self.manager.get_metadata("window_invasion"),
            ]

        for idx, meta in enumerate(recents[:3]):
            card = QFrame()
            card.setProperty("class", "virusCard")
            v = QVBoxLayout(card)
            v.setContentsMargins(14, 12, 14, 12)
            v.setSpacing(6)
            top = QHBoxLayout()
            t_lbl = QLabel(f"#{meta.index:02d} {meta.name}")
            t_lbl.setFont(QFont("Consolas", 11, QFont.Weight.Bold))
            t_lbl.setStyleSheet(f"color: {meta.accent_color};")
            r_lbl = QLabel(f"{meta.danger_rating}/10")
            r_lbl.setStyleSheet("color: #8ba3b0; font-size: 11px;")
            top.addWidget(t_lbl)
            top.addStretch(1)
            top.addWidget(r_lbl)
            desc = QLabel(meta.short_description)
            desc.setWordWrap(True)
            desc.setStyleSheet("color: #93aab6; font-size: 11px;")
            btn = QPushButton("OPEN EXHIBIT")
            btn.setProperty("class", "primaryBtn")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked=False, vid=meta.virus_id: self.open_virus.emit(vid))
            v.addLayout(top)
            v.addWidget(desc)
            v.addWidget(btn)
            self._recent_grid.addWidget(card, 0, idx)
