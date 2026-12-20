"""Detailed Simulation View with live canvas, metadata, controls, and mini log."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QPixmap
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QSlider,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from core.logger import LEVEL_COLORS, LogEntry, ResearchLogger
from core.settings import get_asset_path
from core.simulation_manager import SimulationManager
from simulations.base import SimulationCanvas, SimulationState


class SimulationView(QWidget):
    """Interactive containment chamber page for a single fictional virus."""

    back_requested = Signal()

    def __init__(
        self,
        manager: SimulationManager,
        logger: ResearchLogger,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.manager = manager
        self.logger = logger
        self._current_id: str | None = None

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 18, 24, 18)
        root.setSpacing(14)

        # Top header bar
        top_bar = QHBoxLayout()
        back_btn = QPushButton("← COLLECTION")
        back_btn.setProperty("class", "primaryBtn")
        back_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        back_btn.clicked.connect(self.back_requested.emit)
        top_bar.addWidget(back_btn)

        self._title_lbl = QLabel("EXHIBIT")
        self._title_lbl.setFont(QFont("Consolas", 16, QFont.Weight.Bold))
        top_bar.addSpacing(10)
        top_bar.addWidget(self._title_lbl)
        top_bar.addStretch(1)

        self._state_badge = QLabel("STANDBY")
        self._state_badge.setStyleSheet(
            "background-color: #101a22; color: #8ba3b0; border: 1px solid #243847; "
            "border-radius: 5px; padding: 5px 12px; font-size: 11px; font-weight: bold;"
        )
        top_bar.addWidget(self._state_badge)
        root.addLayout(top_bar)

        # Middle split: Live canvas (left) + metadata panel (right)
        mid = QHBoxLayout()
        mid.setSpacing(16)

        self.canvas = SimulationCanvas()
        mid.addWidget(self.canvas, 3)

        info = QFrame()
        info.setProperty("class", "panel")
        info.setFixedWidth(295)
        iv = QVBoxLayout(info)
        iv.setContentsMargins(16, 16, 16, 16)
        iv.setSpacing(10)

        head_row = QHBoxLayout()
        self._icon_lbl = QLabel()
        self._class_lbl = QLabel()
        self._class_lbl.setStyleSheet("color: #00ff88; font-size: 11px; font-weight: bold;")
        self._rating_lbl = QLabel()
        self._rating_lbl.setStyleSheet("color: #ff4655; font-size: 11px; font-weight: bold;")
        meta_col = QVBoxLayout()
        meta_col.addWidget(self._class_lbl)
        meta_col.addWidget(self._rating_lbl)
        head_row.addWidget(self._icon_lbl)
        head_row.addLayout(meta_col, 1)
        iv.addLayout(head_row)

        self._personality_lbl = self._add_info_section(iv, "PERSONALITY")
        self._desc_lbl = self._add_info_section(iv, "DESCRIPTION")
        self._backstory_lbl = self._add_info_section(iv, "BACKSTORY")
        self._effect_lbl = self._add_info_section(iv, "SIGNATURE EFFECT")
        iv.addStretch(1)

        safety = QLabel("CONTAINED VISUAL SIMULATION ONLY\nZERO SYSTEM OR FILE ACCESS")
        safety.setAlignment(Qt.AlignmentFlag.AlignCenter)
        safety.setStyleSheet(
            "background-color: #0b1914; color: #00ff88; border: 1px solid #184434; "
            "border-radius: 6px; padding: 6px; font-size: 10px;"
        )
        iv.addWidget(safety)
        mid.addWidget(info)
        root.addLayout(mid, 1)

        # Controls panel
        ctrl = QFrame()
        ctrl.setProperty("class", "panel")
        cv = QVBoxLayout(ctrl)
        cv.setContentsMargins(16, 12, 16, 12)
        cv.setSpacing(10)

        btn_row = QHBoxLayout()
        self._start_btn = QPushButton("▶ START")
        self._start_btn.setProperty("class", "primaryBtn")
        self._start_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._start_btn.clicked.connect(self._on_start)

        self._pause_btn = QPushButton("❚❚ PAUSE")
        self._pause_btn.setProperty("class", "warnBtn")
        self._pause_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._pause_btn.clicked.connect(self._on_pause_resume)

        self._stop_btn = QPushButton("■ STOP")
        self._stop_btn.setProperty("class", "dangerBtn")
        self._stop_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._stop_btn.clicked.connect(self._on_stop)

        self._estop_btn = QPushButton("EMERGENCY STOP")
        self._estop_btn.setProperty("class", "emergencyBtn")
        self._estop_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._estop_btn.clicked.connect(self.manager.emergency_stop_all)

        btn_row.addWidget(self._start_btn)
        btn_row.addWidget(self._pause_btn)
        btn_row.addWidget(self._stop_btn)
        btn_row.addSpacing(12)

        speed_lbl = QLabel("SPEED:")
        speed_lbl.setStyleSheet("color: #8ba3b0; font-size: 11px;")
        self._speed_slider = QSlider(Qt.Orientation.Horizontal)
        self._speed_slider.setRange(25, 300)
        self._speed_slider.setValue(100)
        self._speed_slider.setFixedWidth(130)
        self._speed_slider.valueChanged.connect(self._on_speed_changed)
        self._speed_val = QLabel("1.00x")
        self._speed_val.setFixedWidth(44)
        self._speed_val.setStyleSheet("color: #00ff88; font-size: 11px;")

        btn_row.addWidget(speed_lbl)
        btn_row.addWidget(self._speed_slider)
        btn_row.addWidget(self._speed_val)
        btn_row.addStretch(1)
        btn_row.addWidget(self._estop_btn)
        cv.addLayout(btn_row)

        self._progress = QProgressBar()
        self._progress.setRange(0, 100)
        self._progress.setValue(0)
        self._progress.setFormat("CONTAINMENT CYCLE: %p%")
        cv.addWidget(self._progress)
        root.addWidget(ctrl)

        # Mini live activity log
        self._mini_log = QTextEdit()
        self._mini_log.setObjectName("terminalOutput")
        self._mini_log.setReadOnly(True)
        self._mini_log.setFixedHeight(92)
        root.addWidget(self._mini_log)

        self.manager.state_changed.connect(self._on_state_changed)
        self.manager.progress_updated.connect(self._on_progress_updated)
        self.logger.entry_added.connect(self._on_log_entry)

    def _add_info_section(self, layout: QVBoxLayout, header: str) -> QLabel:
        h = QLabel(header)
        h.setStyleSheet("color: #65808f; font-size: 10px; font-weight: bold;")
        lbl = QLabel()
        lbl.setWordWrap(True)
        lbl.setStyleSheet("color: #cddde5; font-size: 11px;")
        layout.addWidget(h)
        layout.addWidget(lbl)
        return lbl

    def load_virus(self, virus_id: str) -> None:
        self._current_id = virus_id
        sim = self.manager.get_or_create(virus_id)
        meta = sim.metadata

        self._title_lbl.setText(f"#{meta.index:02d} // {meta.name.upper()}")
        self._title_lbl.setStyleSheet(f"color: {meta.accent_color};")
        self._class_lbl.setText(meta.threat_class.upper())
        self._rating_lbl.setText(f"DANGER RATING: {meta.danger_rating} / 10")
        self._personality_lbl.setText(meta.personality)
        self._desc_lbl.setText(meta.description)
        self._backstory_lbl.setText(meta.backstory)
        self._effect_lbl.setText(meta.signature_effect)

        icon_path = get_asset_path("icons", meta.icon_file)
        if icon_path.exists():
            self._icon_lbl.setPixmap(
                QPixmap(str(icon_path)).scaled(
                    56, 56, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
                )
            )
        else:
            self._icon_lbl.clear()

        self._speed_slider.blockSignals(True)
        self._speed_slider.setValue(int(sim.speed * 100))
        self._speed_slider.blockSignals(False)
        self._speed_val.setText(f"{sim.speed:.2f}x")
        self._progress.setValue(int(sim.progress))

        self.canvas.set_simulation(sim)
        self._update_controls(sim.state)
        self._mini_log.clear()
        for entry in self.logger.entries[-20:]:
            if entry.source.lower() == virus_id.lower() or entry.source in ("LAB", "SAFETY"):
                self._append_log(entry)

    def _on_start(self) -> None:
        if self._current_id:
            self.manager.start(self._current_id)

    def _on_pause_resume(self) -> None:
        if not self._current_id:
            return
        sim = self.manager.get_instance(self._current_id)
        if sim is None:
            return
        if sim.state == SimulationState.RUNNING:
            self.manager.pause(self._current_id)
        elif sim.state == SimulationState.PAUSED:
            self.manager.resume(self._current_id)

    def _on_stop(self) -> None:
        if self._current_id:
            self.manager.stop(self._current_id)

    def _on_speed_changed(self, value: int) -> None:
        speed = value / 100.0
        self._speed_val.setText(f"{speed:.2f}x")
        if self._current_id:
            self.manager.set_speed(self._current_id, speed)

    def _on_state_changed(self, virus_id: str, state: str) -> None:
        if virus_id == self._current_id:
            self._update_controls(SimulationState(state))

    def _on_progress_updated(self, virus_id: str, progress: float) -> None:
        if virus_id == self._current_id:
            self._progress.setValue(int(progress))

    def _update_controls(self, state: SimulationState) -> None:
        running = state == SimulationState.RUNNING
        paused = state == SimulationState.PAUSED
        self._start_btn.setEnabled(not running and not paused)
        self._pause_btn.setEnabled(running or paused)
        self._pause_btn.setText("▶ RESUME" if paused else "❚❚ PAUSE")
        self._stop_btn.setEnabled(running or paused)

        if running:
            color, text = "#00ff88", "RUNNING"
        elif paused:
            color, text = "#fbbf24", "PAUSED"
        elif state == SimulationState.STOPPED:
            color, text = "#ff4655", "STOPPED"
        else:
            color, text = "#8ba3b0", "STANDBY"
        self._state_badge.setText(text)
        self._state_badge.setStyleSheet(
            f"background-color: #101a22; color: {color}; border: 1px solid {color}; "
            "border-radius: 5px; padding: 5px 12px; font-size: 11px; font-weight: bold;"
        )

    def _on_log_entry(self, entry: LogEntry) -> None:
        if self._current_id and (entry.source.lower() == self._current_id.lower() or entry.source == "SAFETY"):
            self._append_log(entry)

    def _append_log(self, entry: LogEntry) -> None:
        color = LEVEL_COLORS.get(entry.level, "#e6f2ef")
        html = (
            f'<span style="color:#5c7482">[{entry.timestamp}]</span> '
            f'<span style="color:{color};font-weight:bold">[{entry.level}]</span> '
            f'<span style="color:#dce9ee">{entry.message}</span>'
        )
        self._mini_log.append(html)
