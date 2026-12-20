"""Reusable base classes for all 12 fictional Virus Museum simulations."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional

from PySide6.QtCore import QObject, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QSizePolicy, QWidget

from core.logger import ResearchLogger
from core.settings import SettingsManager
from core.sound_engine import SoundEngine


class SimulationState(str, Enum):
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    STOPPED = "stopped"


@dataclass(frozen=True)
class VirusMetadata:
    """Display and classification data for a fictional virus exhibit."""

    virus_id: str
    index: int
    name: str
    icon_file: str
    threat_class: str
    danger_rating: int  # 1..10 (fictional)
    accent_color: str
    personality: str
    short_description: str
    description: str
    backstory: str
    signature_effect: str


class BaseSimulation(QObject):
    """Base simulation controller driven by QTimer and rendered with QPainter."""

    metadata: VirusMetadata

    state_changed = Signal(str)
    progress_updated = Signal(float)
    frame_ready = Signal()
    completed = Signal()
    reality_intensity = Signal(float)  # Used by Reality Breaker & Final Virus

    def __init__(
        self,
        logger: ResearchLogger,
        sound_engine: SoundEngine,
        settings_manager: SettingsManager,
    ) -> None:
        super().__init__()
        self.logger = logger
        self.sound_engine = sound_engine
        self.settings_manager = settings_manager

        self._state: SimulationState = SimulationState.IDLE
        self._speed: float = 1.0
        self._progress: float = 0.0
        self._elapsed: float = 0.0
        self._duration: float = 22.0  # Seconds for one full containment cycle at 1.0x
        self._completed_once: bool = False
        self._last_log_step: int = -1

        self._timer = QTimer(self)
        self._timer.setTimerType(Qt.TimerType.PreciseTimer)
        self._timer.timeout.connect(self._on_tick)

    @property
    def state(self) -> SimulationState:
        return self._state

    @property
    def speed(self) -> float:
        return self._speed

    @property
    def progress(self) -> float:
        return self._progress

    @property
    def elapsed(self) -> float:
        return self._elapsed

    @property
    def reduce_flicker(self) -> bool:
        return self.settings_manager.settings.reduce_flicker

    def _timer_interval_ms(self) -> int:
        fps = max(15, min(60, self.settings_manager.settings.target_fps))
        return max(16, int(1000 / fps))

    def set_speed(self, speed: float) -> None:
        self._speed = max(0.25, min(3.0, float(speed)))

    def start(self) -> None:
        if self._state == SimulationState.RUNNING:
            return
        self.reset_state()
        self._progress = 0.0
        self._elapsed = 0.0
        self._completed_once = False
        self._last_log_step = -1
        self._state = SimulationState.RUNNING
        self._timer.start(self._timer_interval_ms())
        self.logger.system(
            f"Simulation initialized: {self.metadata.name} ({self.metadata.threat_class}).",
            source=self.metadata.virus_id,
        )
        self.sound_engine.play("sim_start")
        self.state_changed.emit(self._state.value)
        self.progress_updated.emit(self._progress)
        self.frame_ready.emit()

    def pause(self) -> None:
        if self._state != SimulationState.RUNNING:
            return
        self._timer.stop()
        self._state = SimulationState.PAUSED
        self.logger.warn(
            f"Simulation paused at {self._progress:.1f}% progress.",
            source=self.metadata.virus_id,
        )
        self.state_changed.emit(self._state.value)

    def resume(self) -> None:
        if self._state != SimulationState.PAUSED:
            return
        self._state = SimulationState.RUNNING
        self._timer.start(self._timer_interval_ms())
        self.logger.info(
            f"Simulation resumed at {self._speed:.2f}x speed.",
            source=self.metadata.virus_id,
        )
        self.state_changed.emit(self._state.value)

    def stop(self, silent: bool = False) -> None:
        if self._state == SimulationState.IDLE and self._progress == 0.0:
            return
        self._timer.stop()
        self._state = SimulationState.STOPPED
        self.reality_intensity.emit(0.0)
        self.reset_state()
        self._progress = 0.0
        if not silent:
            self.logger.recovery(
                f"Simulation terminated successfully: {self.metadata.name}.",
                source=self.metadata.virus_id,
            )
            self.sound_engine.play("sim_stop")
        self.state_changed.emit(self._state.value)
        self.progress_updated.emit(0.0)
        self.frame_ready.emit()

    def cleanup(self) -> None:
        self._timer.stop()
        self.reality_intensity.emit(0.0)
        self.reset_state()
        if self._state != SimulationState.IDLE:
            self._state = SimulationState.IDLE
            self.state_changed.emit(self._state.value)

    def _on_tick(self) -> None:
        interval_sec = self._timer_interval_ms() / 1000.0
        dt = interval_sec * self._speed
        self._elapsed += dt
        self.settings_manager.settings.total_runtime_seconds += interval_sec

        self._progress = min(100.0, (self._elapsed / self._duration) * 100.0)
        self.progress_updated.emit(self._progress)

        # Trigger step logs at 25%, 50%, 75%
        step = int(self._progress // 25)
        if step in (1, 2, 3) and step > self._last_log_step:
            self._last_log_step = step
            self.on_milestone(step * 25)

        self.step(dt)

        if self._progress >= 100.0 and not self._completed_once:
            self._completed_once = True
            self.completed.emit()

        self.frame_ready.emit()

    def on_milestone(self, percent: int) -> None:
        """Override to emit custom fictional lab log events at 25/50/75%."""
        self.logger.warn(
            f"Simulation intensity increased — telemetry at {percent}%.",
            source=self.metadata.virus_id,
        )

    def reset_state(self) -> None:
        """Reset internal animation state (subclasses override)."""

    def step(self, dt: float) -> None:
        """Advance simulation state by dt seconds (subclasses override)."""

    def render(self, painter: QPainter, width: int, height: int) -> None:
        """Draw current frame onto the contained simulation canvas."""

    def render_idle(self, painter: QPainter, width: int, height: int) -> None:
        """Render a clean standby screen before the simulation starts."""
        grad = QLinearGradient(0, 0, width, height)
        grad.setColorAt(0.0, QColor("#070b0f"))
        grad.setColorAt(1.0, QColor("#0f171d"))
        painter.fillRect(0, 0, width, height, grad)

        # Subtle lab grid
        painter.setPen(QPen(QColor(0, 255, 136, 18), 1))
        grid = 36
        for x in range(0, width, grid):
            painter.drawLine(x, 0, x, height)
        for y in range(0, height, grid):
            painter.drawLine(0, y, width, y)

        accent = QColor(self.metadata.accent_color)
        painter.setPen(QPen(accent, 1))
        painter.setFont(QFont("Consolas", 15, QFont.Weight.Bold))
        painter.drawText(
            0,
            int(height * 0.42),
            width,
            34,
            Qt.AlignmentFlag.AlignCenter,
            f"[ {self.metadata.name.upper()} ]",
        )
        painter.setPen(QColor("#8aa0ad"))
        painter.setFont(QFont("Consolas", 10))
        status_label = "CONTAINMENT STANDBY — PRESS START SIMULATION"
        if self._state == SimulationState.STOPPED:
            status_label = "SIMULATION TERMINATED — PRESS START TO REPLAY"
        painter.drawText(
            0,
            int(height * 0.50),
            width,
            26,
            Qt.AlignmentFlag.AlignCenter,
            status_label,
        )
        painter.setPen(QColor("#4c6470"))
        painter.setFont(QFont("Consolas", 9))
        painter.drawText(
            0,
            int(height * 0.56),
            width,
            22,
            Qt.AlignmentFlag.AlignCenter,
            "HARMLESS VISUAL SIMULATION ONLY — NO SYSTEM ACCESS",
        )


class SimulationCanvas(QWidget):
    """Contained widget that safely renders a single BaseSimulation with QPainter."""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._simulation: Optional[BaseSimulation] = None
        self.setMinimumSize(480, 320)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, True)
        self.setStyleSheet("background-color: #070b0f;")

    def set_simulation(self, sim: Optional[BaseSimulation]) -> None:
        if self._simulation is not None:
            try:
                self._simulation.frame_ready.disconnect(self.update)
            except Exception:
                pass
        self._simulation = sim
        if self._simulation is not None:
            self._simulation.frame_ready.connect(self.update)
        self.update()

    def paintEvent(self, event) -> None:  # type: ignore[override]
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        w, h = self.width(), self.height()

        if self._simulation is None:
            painter.fillRect(0, 0, w, h, QColor("#070b0f"))
            painter.end()
            return

        painter.setClipRect(0, 0, w, h)
        if self._simulation.state in (SimulationState.RUNNING, SimulationState.PAUSED):
            try:
                self._simulation.render(painter, w, h)
            except Exception as exc:
                painter.fillRect(0, 0, w, h, QColor("#12090c"))
                painter.setPen(QColor("#ff4655"))
                painter.setFont(QFont("Consolas", 10))
                painter.drawText(20, 40, f"Render safety fallback: {exc}")
            if self._simulation.state == SimulationState.PAUSED:
                painter.fillRect(0, 0, w, h, QColor(5, 8, 12, 130))
                painter.setPen(QColor("#fbbf24"))
                painter.setFont(QFont("Consolas", 18, QFont.Weight.Bold))
                painter.drawText(0, 0, w, h, Qt.AlignmentFlag.AlignCenter, "PAUSED")
        else:
            self._simulation.render_idle(painter, w, h)

        # Subtle containment border
        painter.setPen(QPen(QColor(0, 255, 136, 70), 2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(1, 1, max(0, w - 2), max(0, h - 2))
        painter.end()
