"""Exhibit 04: Glitch Phantom — RGB color separation, scanlines, and screen distortion."""

from __future__ import annotations

import math
import random
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen

from simulations.base import BaseSimulation, VirusMetadata


class GlitchPhantomSimulation(BaseSimulation):
    metadata = VirusMetadata(
        virus_id="glitch_phantom",
        index=4,
        name="Glitch Phantom",
        icon_file="glitch_phantom.png",
        threat_class="Chromatic Anomaly",
        danger_rating=6,
        accent_color="#a78bfa",
        personality="Elusive, ghostly, flickering between frames.",
        short_description="RGB channel separation, horizontal tearing, and random flicker glitches.",
        description=(
            "Creates dramatic chromatic aberration by offsetting red, green, and cyan "
            "signal layers while slicing random horizontal scan bands across the canvas."
        ),
        backstory=(
            "Born from a fictional VHS signal experiment inside the museum's CRT vault, "
            "Glitch Phantom haunts digital displays with haunting retro interference."
        ),
        signature_effect="RGB split + scanline tearing + signal flicker",
    )

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._slices: list[tuple[int, int, int, str]] = []
        self._glitch_timer = 0.0
        self._offset = 6.0

    def reset_state(self) -> None:
        self._slices.clear()
        self._glitch_timer = 0.0
        self._offset = 6.0

    def on_milestone(self, percent: int) -> None:
        self.logger.warn(
            f"Visual distortion detected — chromatic shift peaking at {percent}%.",
            source=self.metadata.virus_id,
        )
        if percent in (25, 75):
            self.sound_engine.play("glitch")

    def step(self, dt: float) -> None:
        self._glitch_timer += dt
        rate = 0.22 if self.reduce_flicker else 0.07
        if self._glitch_timer >= rate:
            self._glitch_timer = 0.0
            self._offset = random.uniform(4.0, 14.0 if not self.reduce_flicker else 8.0)
            self._slices = [
                (
                    random.randint(0, 100),  # % y
                    random.randint(4, 24),   # height px
                    random.randint(-38, 38), # x shift
                    random.choice(["#ff2e63", "#00fff5", "#00ff88", "#ffffff"]),
                )
                for _ in range(random.randint(4, 9))
            ]

    def render(self, painter: QPainter, width: int, height: int) -> None:
        painter.fillRect(0, 0, width, height, QColor("#07080d"))

        # Subtle background signal flicker
        if not self.reduce_flicker and random.random() < 0.08:
            painter.fillRect(0, 0, width, height, QColor(255, 46, 99, 24))

        cx, cy = width // 2, height // 2
        dx = int(self._offset * math.sin(self._elapsed * 12.0))
        dy = int(self._offset * 0.35 * math.cos(self._elapsed * 9.0))

        # RGB-separated phantom text
        painter.setFont(QFont("Consolas", max(20, int(height * 0.075)), QFont.Weight.Bold))
        for ox, oy, col in [
            (-dx, dy, QColor(255, 46, 99, 190)),
            (dx, -dy, QColor(0, 255, 245, 190)),
            (0, 0, QColor(235, 255, 245, 245)),
        ]:
            painter.setPen(col)
            painter.drawText(
                ox,
                cy - 48 + oy,
                width,
                64,
                Qt.AlignmentFlag.AlignCenter,
                "SIGNAL LOST // PHANTOM",
            )

        # RGB-separated geometric diamond
        r = min(width, height) // 5
        for ox, col in [(-dx, "#ff2e63"), (dx, "#00fff5"), (0, "#00ff88")]:
            painter.setPen(QPen(QColor(col), 3))
            painter.drawLine(cx + ox, cy - r, cx + r + ox, cy)
            painter.drawLine(cx + r + ox, cy, cx + ox, cy + r)
            painter.drawLine(cx + ox, cy + r, cx - r + ox, cy)
            painter.drawLine(cx - r + ox, cy, cx + ox, cy - r)

        # Horizontal glitch tear bars
        for y_pct, h_px, shift, col in self._slices:
            yy = int((y_pct / 100.0) * height)
            c = QColor(col)
            c.setAlpha(65 if self.reduce_flicker else 115)
            painter.fillRect(max(0, shift), yy, width - abs(shift), h_px, c)

        # Scanlines
        painter.setPen(QPen(QColor(255, 255, 255, 12), 1))
        for y in range(0, height, 4):
            painter.drawLine(0, y, width, y)

        painter.setPen(QColor("#a78bfa"))
        painter.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        painter.drawText(16, height - 16, f"CHROMATIC DRIFT: {self._offset:4.1f}px  |  MODE: SANDBOXED")
