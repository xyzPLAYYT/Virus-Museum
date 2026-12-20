"""Exhibit 08: Screen Meltdown — simulated thermal overload and warning overlays."""

from __future__ import annotations

import math
import random
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPen

from simulations.base import BaseSimulation, VirusMetadata


class ScreenMeltdownSimulation(BaseSimulation):
    metadata = VirusMetadata(
        virus_id="screen_meltdown",
        index=8,
        name="Screen Meltdown",
        icon_file="screen_meltdown.png",
        threat_class="Thermal Simulation",
        danger_rating=8,
        accent_color="#ff5733",
        personality="Fierce, dramatic, runs dangerously hot in imagination only.",
        short_description="Red warning overlays, rising temperature meter, and fake overheat alerts.",
        description=(
            "Simulates a runaway thermal crisis inside the display viewport with "
            "rising heat waves, crimson warning banners, dripping ember bars, and "
            "an animated temperature gauge. Your real hardware stays cool."
        ),
        backstory=(
            "Modeled after vintage sci-fi reactor consoles, Screen Meltdown turns "
            "system temperature warnings into a theatrical audiovisual experience."
        ),
        signature_effect="Thermal gradient melt + animated overheat gauge",
    )

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._temp = 38.0
        self._drips: list[float] = [random.uniform(0.0, 0.3) for _ in range(28)]

    def reset_state(self) -> None:
        self._temp = 38.0
        self._drips = [random.uniform(0.0, 0.15) for _ in range(28)]

    def on_milestone(self, percent: int) -> None:
        if percent >= 50:
            self.logger.critical(
                f"Fake thermal alert: simulated core at {self._temp:.1f}°C ({percent}%).",
                source=self.metadata.virus_id,
            )
            self.sound_engine.play("warning_alarm")
        else:
            self.logger.warn(
                f"Heat overlay intensifying — simulated temperature {self._temp:.1f}°C.",
                source=self.metadata.virus_id,
            )

    def step(self, dt: float) -> None:
        target = 38.0 + (self._progress / 100.0) * 82.0
        self._temp += (target - self._temp) * min(1.0, dt * 3.0)
        for i in range(len(self._drips)):
            self._drips[i] += dt * (0.04 + 0.08 * (self._progress / 100.0)) * (0.6 + (i % 5) * 0.2)
            if self._drips[i] > 0.85:
                self._drips[i] = random.uniform(0.0, 0.1)

    def render(self, painter: QPainter, width: int, height: int) -> None:
        heat = max(0.0, min(1.0, (self._temp - 38.0) / 82.0))
        grad = QLinearGradient(0, 0, 0, height)
        grad.setColorAt(0.0, QColor(int(40 + 180 * heat), int(12 + 20 * heat), 18))
        grad.setColorAt(0.55, QColor(int(20 + 90 * heat), 10, 14))
        grad.setColorAt(1.0, QColor("#090607"))
        painter.fillRect(0, 0, width, height, grad)

        # Melting vertical heat streaks from top
        col_w = max(14, width / len(self._drips))
        for i, drip in enumerate(self._drips):
            x = int(i * col_w)
            h_px = int(drip * height * (0.4 + 0.6 * heat))
            dgrad = QLinearGradient(0, 0, 0, max(1, h_px))
            dgrad.setColorAt(0.0, QColor(255, 110, 40, int(110 + 90 * heat)))
            dgrad.setColorAt(1.0, QColor(255, 35, 35, 0))
            painter.fillRect(x, 0, int(col_w) + 1, h_px, dgrad)

        # Pulsing warning overlay
        pulse = 0.5 + 0.5 * math.sin(self._elapsed * 7.0)
        if not self.reduce_flicker and heat > 0.35:
            painter.fillRect(0, 0, width, height, QColor(255, 45, 35, int(pulse * 55 * heat)))

        # Center warning card
        cw, ch = min(380, width - 60), 170
        cx, cy = (width - cw) // 2, (height - ch) // 2
        painter.fillRect(cx, cy, cw, ch, QColor(14, 8, 10, 225))
        painter.setPen(QPen(QColor("#ff4655"), 2))
        painter.drawRect(cx, cy, cw, ch)

        painter.setPen(QColor("#ff5733"))
        painter.setFont(QFont("Consolas", 11, QFont.Weight.Bold))
        painter.drawText(cx, cy + 26, cw, 24, Qt.AlignmentFlag.AlignCenter, "▲ FAKE OVERHEAT WARNING ▲")

        painter.setPen(QColor("#ffe4d6"))
        painter.setFont(QFont("Consolas", 30, QFont.Weight.Bold))
        painter.drawText(cx, cy + 54, cw, 48, Qt.AlignmentFlag.AlignCenter, f"{self._temp:5.1f}°C")

        # Thermometer meter bar
        bar_w = cw - 48
        bx, by = cx + 24, cy + 114
        painter.fillRect(bx, by, bar_w, 16, QColor("#2a1618"))
        bgrad = QLinearGradient(bx, 0, bx + bar_w, 0)
        bgrad.setColorAt(0.0, QColor("#fbbf24"))
        bgrad.setColorAt(0.6, QColor("#ff5733"))
        bgrad.setColorAt(1.0, QColor("#ff1e42"))
        painter.fillRect(bx, by, int(bar_w * heat), 16, bgrad)

        painter.setPen(QColor("#d4a5a5"))
        painter.setFont(QFont("Consolas", 8))
        painter.drawText(
            cx,
            cy + 140,
            cw,
            20,
            Qt.AlignmentFlag.AlignCenter,
            "SIMULATED TEMPERATURE ONLY — REAL CPU SAFE",
        )
