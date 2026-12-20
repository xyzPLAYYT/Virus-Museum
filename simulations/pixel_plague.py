"""Exhibit 01: Pixel Plague — spreading pixelated color-block corruption."""

from __future__ import annotations

import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QImage, QPainter

from simulations.base import BaseSimulation, VirusMetadata


class PixelPlagueSimulation(BaseSimulation):
    metadata = VirusMetadata(
        virus_id="pixel_plague",
        index=1,
        name="Pixel Plague",
        icon_file="pixel_plague.png",
        threat_class="Visual Pathogen",
        danger_rating=4,
        accent_color="#00ff88",
        personality="Playful, relentless, artistically chaotic.",
        short_description="Spreading neon pixel blocks gradually swallow the display grid.",
        description=(
            "Simulates a contagious grid distortion where rogue pixel clusters "
            "infect neighboring tiles, shifting colors and pixelating the screen."
        ),
        backstory=(
            "Discovered in a fictional 1998 graphics demo archive, Pixel Plague "
            "was originally intended as a screensaver experiment before mutating "
            "into a museum-favorite digital mosaic."
        ),
        signature_effect="NumPy-driven spreading cellular pixelation grid",
    )

    GRID_W = 48
    GRID_H = 30

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._rng = np.random.default_rng()
        self._grid = np.zeros((self.GRID_H, self.GRID_W, 3), dtype=np.uint8)
        self._infected = np.zeros((self.GRID_H, self.GRID_W), dtype=bool)
        self._accumulator = 0.0
        self._color_tick = 0.0
        self._palette = np.array(
            [
                [0, 255, 136],
                [0, 185, 110],
                [255, 70, 85],
                [38, 224, 200],
                [251, 191, 36],
                [22, 34, 42],
                [140, 255, 195],
            ],
            dtype=np.uint8,
        )
        self.reset_state()

    def reset_state(self) -> None:
        self._grid[:] = np.array([10, 15, 20], dtype=np.uint8)
        self._infected[:] = False
        # Seed 3 infection points
        for _ in range(3):
            y = int(self._rng.integers(4, self.GRID_H - 4))
            x = int(self._rng.integers(4, self.GRID_W - 4))
            self._infected[y, x] = True
            self._grid[y, x] = self._palette[int(self._rng.integers(0, len(self._palette)))]
        self._accumulator = 0.0
        self._color_tick = 0.0

    def on_milestone(self, percent: int) -> None:
        infected_pct = float(self._infected.mean() * 100.0)
        self.logger.warn(
            f"Visual distortion detected — {infected_pct:.1f}% of fake pixel grid mutated.",
            source=self.metadata.virus_id,
        )
        if percent == 50:
            self.sound_engine.play("glitch")

    def step(self, dt: float) -> None:
        self._accumulator += dt
        self._color_tick += dt

        if self._accumulator >= 0.08:
            self._accumulator = 0.0
            # Spread to random 4-neighbors of infected cells
            ys, xs = np.where(self._infected)
            if len(ys) > 0:
                if len(ys) >= self.GRID_W * self.GRID_H:
                    # Cycle: mutate random clusters to keep visual energy high
                    count = 24
                    ry = self._rng.integers(0, self.GRID_H, size=count)
                    rx = self._rng.integers(0, self.GRID_W, size=count)
                    cols = self._palette[self._rng.integers(0, len(self._palette), size=count)]
                    self._grid[ry, rx] = cols
                else:
                    picks = self._rng.integers(0, len(ys), size=min(36, len(ys) * 2))
                    for idx in picks:
                        ny = int(ys[idx]) + int(self._rng.choice([-1, 0, 1]))
                        nx = int(xs[idx]) + int(self._rng.choice([-1, 0, 1]))
                        if 0 <= ny < self.GRID_H and 0 <= nx < self.GRID_W:
                            if not self._infected[ny, nx]:
                                self._infected[ny, nx] = True
                                self._grid[ny, nx] = self._palette[
                                    int(self._rng.integers(0, len(self._palette)))
                                ]

        if self._color_tick >= 0.22 and not self.reduce_flicker:
            self._color_tick = 0.0
            ys, xs = np.where(self._infected)
            if len(ys) > 0:
                mut = self._rng.integers(0, len(ys), size=min(18, len(ys)))
                self._grid[ys[mut], xs[mut]] = self._palette[
                    self._rng.integers(0, len(self._palette), size=len(mut))
                ]

    def render(self, painter: QPainter, width: int, height: int) -> None:
        arr = np.ascontiguousarray(self._grid)
        img = QImage(
            arr.data,
            self.GRID_W,
            self.GRID_H,
            self.GRID_W * 3,
            QImage.Format.Format_RGB888,
        )
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
        painter.drawImage(0, 0, img.scaled(width, height, Qt.AspectRatioMode.IgnoreAspectRatio))
        painter.restore()

        # Subtle HUD overlay
        pct = float(self._infected.mean() * 100.0)
        painter.fillRect(14, 14, 270, 52, QColor(8, 12, 16, 205))
        painter.setPen(QColor("#00ff88"))
        painter.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        painter.drawText(26, 36, "PIXEL PLAGUE // TELEMETRY")
        painter.setPen(QColor("#d5e6ed"))
        painter.setFont(QFont("Consolas", 9))
        painter.drawText(26, 54, f"GRID COVERAGE: {pct:5.1f}%  |  BLOCKS: {int(self._infected.sum())}")
