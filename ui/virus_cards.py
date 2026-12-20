"""Grid of 12 clickable virus exhibit cards with search and threat filter."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QPixmap
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from core.settings import get_asset_path
from core.simulation_manager import SimulationManager
from simulations.base import VirusMetadata


class VirusCard(QFrame):
    """Individual exhibit card for the Virus Collection grid."""

    clicked = Signal(str)

    def __init__(self, meta: VirusMetadata, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.meta = meta
        self.setProperty("class", "virusCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(8)

        # Header with icon + metadata
        top = QHBoxLayout()
        top.setSpacing(12)
        icon_lbl = QLabel()
        icon_path = get_asset_path("icons", meta.icon_file)
        if icon_path.exists():
            icon_lbl.setPixmap(
                QPixmap(str(icon_path)).scaled(
                    52, 52, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
                )
            )
        top.addWidget(icon_lbl)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        name_lbl = QLabel(f"{meta.index:02d}. {meta.name}")
        name_lbl.setFont(QFont("Consolas", 12, QFont.Weight.Bold))
        name_lbl.setStyleSheet(f"color: {meta.accent_color};")
        cls_lbl = QLabel(meta.threat_class.upper())
        cls_lbl.setStyleSheet("color: #7c95a3; font-size: 10px;")
        title_col.addWidget(name_lbl)
        title_col.addWidget(cls_lbl)
        top.addLayout(title_col, 1)
        layout.addLayout(top)

        desc = QLabel(meta.short_description)
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #b7cbd4; font-size: 11px;")
        desc.setMinimumHeight(38)
        layout.addWidget(desc)

        # Footer rating + open button
        footer = QHBoxLayout()
        dots = "■" * meta.danger_rating + "□" * (10 - meta.danger_rating)
        rate_color = "#ff4655" if meta.danger_rating >= 8 else ("#fbbf24" if meta.danger_rating >= 6 else "#00ff88")
        rate_lbl = QLabel(f"DANGER {meta.danger_rating}/10  {dots}")
        rate_lbl.setStyleSheet(f"color: {rate_color}; font-size: 10px;")
        open_btn = QPushButton("ENTER")
        open_btn.setProperty("class", "primaryBtn")
        open_btn.setFixedWidth(74)
        open_btn.clicked.connect(lambda: self.clicked.emit(self.meta.virus_id))
        footer.addWidget(rate_lbl)
        footer.addStretch(1)
        footer.addWidget(open_btn)
        layout.addLayout(footer)

    def mousePressEvent(self, event) -> None:  # type: ignore[override]
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.meta.virus_id)
        super().mousePressEvent(event)


class VirusCollectionView(QWidget):
    """Scrollable grid showing all 12 fictional virus exhibits."""

    open_virus = Signal(str)

    def __init__(self, manager: SimulationManager, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.manager = manager

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 22, 28, 18)
        root.setSpacing(16)

        header = QHBoxLayout()
        title_col = QVBoxLayout()
        title = QLabel("Virus Collection")
        title.setFont(QFont("Consolas", 19, QFont.Weight.Bold))
        title.setStyleSheet("color: #00ff88;")
        sub = QLabel("Select any specimen card to launch its isolated visual simulation chamber.")
        sub.setStyleSheet("color: #8ba3b0; font-size: 12px;")
        title_col.addWidget(title)
        title_col.addWidget(sub)
        header.addLayout(title_col, 1)

        self._search = QLineEdit()
        self._search.setPlaceholderText("Search exhibits...")
        self._search.setFixedWidth(210)
        self._search.textChanged.connect(self._rebuild_grid)

        self._filter = QComboBox()
        self._filter.addItems(["All Ratings", "Moderate (1-5)", "High (6-7)", "Apex (8-10)"])
        self._filter.setFixedWidth(150)
        self._filter.currentIndexChanged.connect(self._rebuild_grid)

        header.addWidget(self._search)
        header.addWidget(self._filter)
        root.addLayout(header)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self._container = QWidget()
        self._grid = QGridLayout(self._container)
        self._grid.setSpacing(14)
        self._grid.setContentsMargins(0, 4, 4, 12)
        scroll.setWidget(self._container)
        root.addWidget(scroll, 1)

        self._rebuild_grid()

    def _rebuild_grid(self) -> None:
        while self._grid.count():
            item = self._grid.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()

        query = self._search.text().strip().lower()
        tier = self._filter.currentIndex()
        items = self.manager.get_all_metadata()

        filtered: list[VirusMetadata] = []
        for meta in items:
            if query and query not in meta.name.lower() and query not in meta.threat_class.lower() and query not in meta.short_description.lower():
                continue
            if tier == 1 and not (1 <= meta.danger_rating <= 5):
                continue
            if tier == 2 and not (6 <= meta.danger_rating <= 7):
                continue
            if tier == 3 and not (8 <= meta.danger_rating <= 10):
                continue
            filtered.append(meta)

        cols = 3
        for idx, meta in enumerate(filtered):
            card = VirusCard(meta)
            card.clicked.connect(self.open_virus.emit)
            self._grid.addWidget(card, idx // cols, idx % cols)

        self._grid.setRowStretch((len(filtered) // cols) + 1, 1)
