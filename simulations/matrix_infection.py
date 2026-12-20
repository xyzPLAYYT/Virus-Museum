"""Exhibit 06: Matrix Infection — falling green digital rain and terminal feed."""

from __future__ import annotations

import random
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPainter

from simulations.base import BaseSimulation, VirusMetadata

CHARS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ$#@%&*<>"
TERMINAL_LINES = [
    "> Scanning fictional memory sector 0x004F...",
    "> Injecting harmless neon glyph stream...",
    "> Containment firewall integrity: 100%",
    "> Decoding emerald matrix cascade...",
    "> Synthetic payload velocity nominal.",
    "> Museum exhibit telemetry synchronized.",
]


class MatrixInfectionSimulation(BaseSimulation):
    metadata = VirusMetadata(
        virus_id="matrix_infection",
        index=6,
        name="Matrix Infection",
        icon_file="matrix_infection.png",
        threat_class="Code Cascade",
        danger_rating=5,
        accent_color="#00ff88",
        personality="Calm, hypnotic, philosophically cryptic.",
        short_description="Falling green digital characters with terminal messages and infection meter.",
        description=(
            "Transforms the viewport into a hypnotic emerald code waterfall paired "
            "with scrolling fictional terminal logs and an animated infection meter."
        ),
        backstory=(
            "A permanent exhibit honoring classic cyberpunk aesthetics, Matrix "
            "Infection visualizes digital propagation using pure typographic motion."
        ),
        signature_effect="Digital character rain + scrolling terminal overlay",
    )

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._cols = 42
        self._drops: list[float] = []
        self._speeds: list[float] = []
        self._messages: list[str] = []
        self._msg_timer = 0.0
        self.reset_state()

    def reset_state(self) -> None:
        self._drops = [random.uniform(-28, 28) for _ in range(self._cols)]
        self._speeds = [random.uniform(10.0, 22.0) for _ in range(self._cols)]
        self._messages = [TERMINAL_LINES[0]]
        self._msg_timer = 0.0

    def on_milestone(self, percent: int) -> None:
        self.logger.system(
            f"Emerald glyph stream reached {percent}% synthetic saturation.",
            source=self.metadata.virus_id,
        )

    def step(self, dt: float) -> None:
        for i in range(self._cols):
            self._drops[i] += self._speeds[i] * dt
            if self._drops[i] > 36:
                self._drops[i] = random.uniform(-12, 0)
                self._speeds[i] = random.uniform(10.0, 22.0)

        self._msg_timer += dt
        if self._msg_timer >= 1.6:
            self._msg_timer = 0.0
            self._messages.append(random.choice(TERMINAL_LINES))
            self._messages = self._messages[-5:]

    def render(self, painter: QPainter, width: int, height: int) -> None:
        painter.fillRect(0, 0, width, height, QColor("#030a06"))
        font_size = 14
        painter.setFont(QFont("Consolas", font_size, QFont.Weight.Bold))
        col_w = max(14, width // self._cols)

        for i in range(self._cols):
            x = i * col_w + 4
            head = int(self._drops[i])
            for k in range(14):
                row = head - k
                y = row * 16
                if y < 0 or y > height:
                    continue
                ch = CHARS[(i * 7 + k * 13 + int(self._elapsed * 8)) % len(CHARS)]
                if k == 0:
                    painter.setPen(QColor("#d9ffe9"))
                else:
                    alpha = max(25, 240 - k * 18)
                    painter.setPen(QColor(0, 255, 110, alpha))
                painter.drawText(x, y, ch)

        # Terminal message overlay box
        box_w = min(460, width - 36)
        box_h = 128
        bx, by = 18, height - box_h - 18
        painter.fillRect(bx, by, box_w, box_h, QColor(4, 14, 9, 220))
        painter.setPen(QColor("#00ff88"))
        painter.drawRect(bx, by, box_w, box_h)
        painter.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        painter.drawText(bx + 12, by + 22, f"MATRIX INFECTION // {self._progress:5.1f}%")
        painter.setFont(QFont("Consolas", 9))
        for idx, line in enumerate(self._messages):
            painter.setPen(QColor("#86efac") if idx == len(self._messages) - 1 else QColor("#3d9e6b"))
            painter.drawText(bx + 12, by + 44 + idx * 17, line)
