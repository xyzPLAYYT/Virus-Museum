"""Exhibit 12: The Final Virus — cinematic mashup of all previous exhibits."""

from __future__ import annotations

import math
import random
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPen

from simulations.base import BaseSimulation, VirusMetadata

CHARS = "01XYZ$#@*"


class FinalVirusSimulation(BaseSimulation):
    metadata = VirusMetadata(
        virus_id="final_virus",
        index=12,
        name="The Final Virus",
        icon_file="final_virus.png",
        threat_class="Apex Simulation",
        danger_rating=10,
        accent_color="#ff2e63",
        personality="Grandiose, cinematic, orchestrates the full museum finale.",
        short_description="A dramatic finale blending pixels, matrix rain, popups, glitches, and heat.",
        description=(
            "Combines signature visual motifs from every exhibit in the Virus Museum "
            "into a timed multi-phase finale with an instant emergency stop button."
        ),
        backstory=(
            "The centerpiece of the Digital Plague Laboratory, The Final Virus is "
            "pure theater—celebrating visual computing art under 100% safe containment."
        ),
        signature_effect="Multi-phase cinematic convergence of all 11 exhibits",
    )

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._duration = 28.0
        self._drops: list[float] = [random.uniform(-20, 20) for _ in range(32)]
        self._popups: list[tuple[float, float, str]] = []
        self._popup_timer = 0.0

    def reset_state(self) -> None:
        self._drops = [random.uniform(-20, 20) for _ in range(32)]
        self._popups.clear()
        self._popup_timer = 0.0
        self.reality_intensity.emit(0.0)

    def on_milestone(self, percent: int) -> None:
        if percent == 25:
            self.logger.warn("Finale Phase II: Matrix + Pixel convergence active.", source=self.metadata.virus_id)
            self.sound_engine.play("glitch")
        elif percent == 50:
            self.logger.error("Finale Phase III: Thermal & Ghost swarm engaged.", source=self.metadata.virus_id)
            self.sound_engine.play("warning_alarm")
        elif percent == 75:
            self.logger.critical("Finale Phase IV: Reality core crescendo — emergency stop armed.", source=self.metadata.virus_id)

    def step(self, dt: float) -> None:
        for i in range(len(self._drops)):
            self._drops[i] += dt * (12.0 + (i % 5) * 3.0)
            if self._drops[i] > 32:
                self._drops[i] = random.uniform(-10, 0)

        self._popup_timer += dt
        if self._popup_timer >= 1.1 and len(self._popups) < 6:
            self._popup_timer = 0.0
            self._popups.append(
                (
                    random.uniform(0.08, 0.72),
                    random.uniform(0.14, 0.72),
                    random.choice(["PIXEL SURGE", "LOOP ECHO", "PHANTOM", "HEAT ALERT", "ZOMBIE NODE"]),
                )
            )

        # Gentle UI distortion during final crescendo
        if self._progress > 55.0:
            intensity = ((self._progress - 55.0) / 45.0) * (0.3 if self.reduce_flicker else 0.75)
            self.reality_intensity.emit(intensity)
        else:
            self.reality_intensity.emit(0.0)

    def render(self, painter: QPainter, width: int, height: int) -> None:
        p = self._progress / 100.0
        # Background thermal shift
        grad = QLinearGradient(0, 0, width, height)
        grad.setColorAt(0.0, QColor(int(12 + 120 * p), 8, 18))
        grad.setColorAt(1.0, QColor(6, int(18 + 30 * (1 - p)), 16))
        painter.fillRect(0, 0, width, height, grad)

        # Layer 1: Spreading neon pixel blocks
        block = 36
        for i in range(18):
            bx = int(((i * 97 + int(self._elapsed * 40)) % max(1, width // block)) * block)
            by = int(((i * 53 + int(self._elapsed * 22)) % max(1, height // block)) * block)
            col = QColor("#00ff88") if i % 2 == 0 else QColor("#ff2e63")
            col.setAlpha(45)
            painter.fillRect(bx, by, block - 2, block - 2, col)

        # Layer 2: Matrix rain streaks
        painter.setFont(QFont("Consolas", 12, QFont.Weight.Bold))
        col_w = max(18, width // len(self._drops))
        for i, head in enumerate(self._drops):
            x = i * col_w + 4
            for k in range(6):
                y = int((head - k) * 16)
                if 0 <= y <= height:
                    painter.setPen(QColor(0, 255, 136, max(25, 160 - k * 25)))
                    painter.drawText(x, y, CHARS[(i + k + int(self._elapsed * 6)) % len(CHARS)])

        # Layer 3: Contained floating popup cards
        for rx, ry, label in self._popups:
            px, py = int(rx * width), int(ry * height)
            painter.fillRect(px, py, 148, 52, QColor(14, 18, 24, 210))
            painter.setPen(QPen(QColor("#ff2e63"), 1))
            painter.drawRect(px, py, 148, 52)
            painter.fillRect(px + 1, py + 1, 146, 16, QColor("#ff2e63"))
            painter.setPen(QColor("#0a0e12"))
            painter.setFont(QFont("Consolas", 7, QFont.Weight.Bold))
            painter.drawText(px + 6, py + 13, label)
            painter.setPen(QColor("#d5e6ed"))
            painter.drawText(px + 8, py + 38, "SANDBOX FINALE")

        # Layer 4: Center apex pulsing core
        cx, cy = width // 2, height // 2
        pulse = 1.0 + 0.14 * math.sin(self._elapsed * 6.0)
        r = int(min(width, height) * 0.16 * pulse)
        painter.setPen(QPen(QColor("#ff2e63"), 4))
        painter.drawEllipse(cx - r, cy - r, r * 2, r * 2)
        painter.setPen(QPen(QColor("#00ff88"), 2))
        painter.drawEllipse(cx - int(r * 0.7), cy - int(r * 0.7), int(r * 1.4), int(r * 1.4))

        # Chromatic title
        painter.setFont(QFont("Consolas", max(18, int(height * 0.055)), QFont.Weight.Bold))
        painter.setPen(QColor(255, 46, 99, 215))
        painter.drawText(-3, cy - 16, width, 36, Qt.AlignmentFlag.AlignCenter, "THE FINAL VIRUS")
        painter.setPen(QColor("#e8fff4"))
        painter.drawText(0, cy - 18, width, 36, Qt.AlignmentFlag.AlignCenter, "THE FINAL VIRUS")

        # Status ribbon
        phase = "CONVERGENCE" if p < 0.35 else ("ESCALATION" if p < 0.7 else "CRESCENDO")
        painter.fillRect(14, 14, width - 28, 32, QColor(8, 12, 16, 225))
        painter.setPen(QColor("#ff2e63"))
        painter.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        painter.drawText(26, 34, f"FINALE PHASE: {phase}  |  PROGRESS: {self._progress:5.1f}%  |  USE EMERGENCY STOP ANYTIME")
