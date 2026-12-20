"""Exhibit 11: Reality Breaker — distorts canvas AND gently wobbles the museum UI."""

from __future__ import annotations

import math
import random
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen

from simulations.base import BaseSimulation, VirusMetadata

SCRAMBLED_PHRASES = [
    "REALITY CHECK: FAILED",
    "INTERFACE MATRIX SHIFTING",
    "IS THIS STILL A MUSEUM?",
    "V1RU5 MU53UM // D35YNC",
    "GRAVITY.EXE NOT FOUND",
    "CONTAINMENT HOLDING... MOSTLY",
]


class RealityBreakerSimulation(BaseSimulation):
    metadata = VirusMetadata(
        virus_id="reality_breaker",
        index=11,
        name="Reality Breaker",
        icon_file="reality_breaker.png",
        threat_class="Meta Distortion",
        danger_rating=9,
        accent_color="#f43f5e",
        personality="Meta-aware, surreal, bends the rules of the exhibit.",
        short_description="Shakes, rotates, and scrambles both the canvas and the museum interface itself.",
        description=(
            "Sends controlled visual tremor signals to the main Virus Museum UI so "
            "titles temporarily scramble and panels subtly shake while the canvas "
            "fractures with rotating geometric shards."
        ),
        backstory=(
            "Locked behind virtual glass in Wing C, Reality Breaker is the museum's "
            "most self-aware exhibit—always reminding visitors that the lab interface "
            "itself is part of the show."
        ),
        signature_effect="Live UI text scramble + viewport shake & rotating shards",
    )

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._phrase = SCRAMBLED_PHRASES[0]
        self._phrase_timer = 0.0
        self._angle = 0.0

    def reset_state(self) -> None:
        self._phrase = SCRAMBLED_PHRASES[0]
        self._phrase_timer = 0.0
        self._angle = 0.0
        self.reality_intensity.emit(0.0)

    def on_milestone(self, percent: int) -> None:
        self.logger.critical(
            f"Meta-layer distortion pulse emitted to museum UI ({percent}%).",
            source=self.metadata.virus_id,
        )
        self.sound_engine.play("glitch")

    def step(self, dt: float) -> None:
        self._angle += dt * 42.0
        self._phrase_timer += dt
        if self._phrase_timer >= 0.9:
            self._phrase_timer = 0.0
            self._phrase = random.choice(SCRAMBLED_PHRASES)

        intensity = 0.25 + 0.75 * math.sin((self._progress / 100.0) * math.pi)
        if self.reduce_flicker:
            intensity *= 0.35
        self.reality_intensity.emit(intensity)

    def render(self, painter: QPainter, width: int, height: int) -> None:
        painter.fillRect(0, 0, width, height, QColor("#0a060b"))
        cx, cy = width / 2.0, height / 2.0

        # Rotating shattered geometric panels
        for layer in range(5):
            painter.save()
            painter.translate(cx, cy)
            direction = 1 if layer % 2 == 0 else -1
            painter.rotate(self._angle * direction * (0.4 + layer * 0.2))
            size = int(min(width, height) * (0.18 + layer * 0.11))
            col = QColor("#f43f5e") if layer % 2 == 0 else QColor("#00ff88")
            col.setAlpha(155 - layer * 20)
            painter.setPen(QPen(col, 2))
            painter.drawRect(-size // 2, -size // 2, size, size)
            painter.restore()

        # Subtle viewport jitter text
        jx = int(math.sin(self._elapsed * 25.0) * (5 if self.reduce_flicker else 11))
        jy = int(math.cos(self._elapsed * 19.0) * (3 if self.reduce_flicker else 7))
        painter.setFont(QFont("Consolas", max(14, int(height * 0.045)), QFont.Weight.Bold))
        painter.setPen(QColor(244, 63, 94, 200))
        painter.drawText(jx - 3, int(cy) - 18 + jy, width, 40, Qt.AlignmentFlag.AlignCenter, self._phrase)
        painter.setPen(QColor(0, 255, 136, 235))
        painter.drawText(jx + 2, int(cy) - 20 + jy, width, 40, Qt.AlignmentFlag.AlignCenter, self._phrase)

        painter.setPen(QColor("#fda4af"))
        painter.setFont(QFont("Consolas", 9))
        painter.drawText(16, height - 16, "CONTAINMENT: UI DISTORTION IS PURELY VISUAL & REVERSIBLE")
