"""Active Simulations monitor page with quick controls."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from core.simulation_manager import SimulationManager
from simulations.base import SimulationState


class ActiveSimulationsView(QWidget):
    """Displays all currently running or paused simulations with quick controls."""

    open_virus = Signal(str)

    def __init__(self, manager: SimulationManager, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.manager = manager
        self._bars: dict[str, QProgressBar] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 22, 28, 18)
        root.setSpacing(14)

        top = QHBoxLayout()
        col = QVBoxLayout()
        title = QLabel("Active Simulations")
        title.setFont(QFont("Consolas", 19, QFont.Weight.Bold))
        title.setStyleSheet("color: #00ff88;")
        sub = QLabel("Monitor and control every running or paused visual simulation.")
        sub.setStyleSheet("color: #8ba3b0; font-size: 12px;")
        col.addWidget(title)
        col.addWidget(sub)
        top.addLayout(col, 1)

        estop = QPushButton("STOP ALL")
        estop.setProperty("class", "emergencyBtn")
        estop.setCursor(Qt.CursorShape.PointingHandCursor)
        estop.clicked.connect(self.manager.emergency_stop_all)
        top.addWidget(estop)
        root.addLayout(top)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self._container = QWidget()
        self._list = QVBoxLayout(self._container)
        self._list.setSpacing(10)
        self._list.setContentsMargins(0, 4, 4, 4)
        scroll.setWidget(self._container)
        root.addWidget(scroll, 1)

        self.manager.state_changed.connect(lambda *_: self.refresh())
        self.manager.progress_updated.connect(self._on_progress)
        self.refresh()

    def _on_progress(self, virus_id: str, progress: float) -> None:
        bar = self._bars.get(virus_id)
        if bar is not None:
            bar.setValue(int(progress))

    def refresh(self) -> None:
        self._bars.clear()
        while self._list.count():
            item = self._list.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()

        active_ids = self.manager.get_active_ids()
        if not active_ids:
            empty = QFrame()
            empty.setProperty("class", "panel")
            ev = QVBoxLayout(empty)
            ev.setContentsMargins(24, 36, 24, 36)
            lbl = QLabel("No active simulations right now.\nOpen an exhibit from Virus Collection to launch one.")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setStyleSheet("color: #6c8594; font-size: 13px;")
            ev.addWidget(lbl)
            self._list.addWidget(empty)
            self._list.addStretch(1)
            return

        for vid in active_ids:
            sim = self.manager.get_instance(vid)
            if sim is None:
                continue
            meta = sim.metadata
            row_card = QFrame()
            row_card.setProperty("class", "panel")
            hl = QHBoxLayout(row_card)
            hl.setContentsMargins(16, 12, 16, 12)
            hl.setSpacing(14)

            info = QVBoxLayout()
            name = QLabel(f"#{meta.index:02d} {meta.name}")
            name.setFont(QFont("Consolas", 12, QFont.Weight.Bold))
            name.setStyleSheet(f"color: {meta.accent_color};")
            st = QLabel(f"STATE: {sim.state.value.upper()}  |  SPEED: {sim.speed:.2f}x")
            st.setStyleSheet("color: #8ba3b0; font-size: 10px;")
            info.addWidget(name)
            info.addWidget(st)
            hl.addLayout(info)

            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setValue(int(sim.progress))
            bar.setFixedWidth(180)
            self._bars[vid] = bar
            hl.addWidget(bar)

            open_btn = QPushButton("VIEW")
            open_btn.setProperty("class", "primaryBtn")
            open_btn.clicked.connect(lambda checked=False, v=vid: self.open_virus.emit(v))

            pr_btn = QPushButton("RESUME" if sim.state == SimulationState.PAUSED else "PAUSE")
            pr_btn.setProperty("class", "warnBtn")
            if sim.state == SimulationState.PAUSED:
                pr_btn.clicked.connect(lambda checked=False, v=vid: self.manager.resume(v))
            else:
                pr_btn.clicked.connect(lambda checked=False, v=vid: self.manager.pause(v))

            stop_btn = QPushButton("STOP")
            stop_btn.setProperty("class", "dangerBtn")
            stop_btn.clicked.connect(lambda checked=False, v=vid: self.manager.stop(v))

            hl.addWidget(open_btn)
            hl.addWidget(pr_btn)
            hl.addWidget(stop_btn)
            self._list.addWidget(row_card)

        self._list.addStretch(1)
