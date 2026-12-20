"""Exhibit 07: Ghost Cursor — autonomous simulated pointers inside the canvas."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPolygonF

from simulations.base import BaseSimulation, VirusMetadata


@dataclass
class GhostPointer:
    x: float
    y: float
    tx: float
    ty: float
    color: str
    label: str
    trail: list[tuple[float, float]] = field(default_factory=list)


@dataclass
class TargetButton:
    label: str
    rx: float  # relative 0..1
    ry: float
    glow: float = 0.0
    clicks: int = 0


class GhostCursorSimulation(BaseSimulation):
    metadata = VirusMetadata(
        virus_id="ghost_cursor",
        index=7,
        name="Ghost Cursor",
        icon_file="ghost_cursor.png",
        threat_class="Spectral Pointer",
        danger_rating=4,
        accent_color="#2dd4bf",
        personality="Mischievous, curious, loves clicking imaginary buttons.",
        short_description="Independent ghost mouse pointers roam and click targets inside the canvas.",
        description=(
            "Spawns translucent phantom cursors that glide independently around the "
            "simulation room and poke fictional control buttons. Never touches your "
            "actual mouse pointer."
        ),
        backstory=(
            "Museum archivists joke that Ghost Cursor is the spirit of every "
            "forgotten IT support session, endlessly hovering over imaginary 'Retry' buttons."
        ),
        signature_effect="Multi-agent simulated cursor trails & interactive targets",
    )

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._cursors: list[GhostPointer] = []
        self._buttons: list[TargetButton] = []
        self._last_w = 720
        self._last_h = 440
        self.reset_state()

    def reset_state(self) -> None:
        self._buttons = [
            TargetButton("DO NOT CLICK", 0.25, 0.34),
            TargetButton("DEPLOY COFFEE", 0.72, 0.32),
            TargetButton("FIX REALITY", 0.30, 0.72),
            TargetButton("BOOST FPS", 0.70, 0.72),
        ]
        colors = ["#00ff88", "#ff4655", "#38bdf8", "#fbbf24", "#a78bfa", "#2dd4bf"]
        self._cursors = [
            GhostPointer(
                x=random.uniform(80, 620),
                y=random.uniform(80, 360),
                tx=random.uniform(80, 620),
                ty=random.uniform(80, 360),
                color=colors[i % len(colors)],
                label=f"GHOST-{i + 1}",
            )
            for i in range(6)
        ]

    def on_milestone(self, percent: int) -> None:
        total_clicks = sum(b.clicks for b in self._buttons)
        self.logger.info(
            f"Simulated ghost pointers registered {total_clicks} virtual button clicks ({percent}%).",
            source=self.metadata.virus_id,
        )

    def step(self, dt: float) -> None:
        for btn in self._buttons:
            btn.glow = max(0.0, btn.glow - dt * 2.2)

        for cur in self._cursors:
            dx = cur.tx - cur.x
            dy = cur.ty - cur.y
            dist = math.hypot(dx, dy)
            if dist < 14:
                # Register click on any nearby target button
                for btn in self._buttons:
                    bx = btn.rx * self._last_w
                    by = btn.ry * self._last_h
                    if math.hypot(cur.x - bx, cur.y - by) < 62:
                        btn.glow = 1.0
                        btn.clicks += 1
                # Pick a new target (biased toward buttons)
                if random.random() < 0.7 and self._buttons:
                    b = random.choice(self._buttons)
                    cur.tx = b.rx * self._last_w + random.uniform(-16, 16)
                    cur.ty = b.ry * self._last_h + random.uniform(-10, 10)
                else:
                    cur.tx = random.uniform(40, max(80, self._last_w - 40))
                    cur.ty = random.uniform(40, max(80, self._last_h - 40))
            else:
                speed = 165.0
                cur.x += (dx / dist) * min(dist, speed * dt)
                cur.y += (dy / dist) * min(dist, speed * dt)

            cur.trail.append((cur.x, cur.y))
            if len(cur.trail) > 14:
                cur.trail.pop(0)

    def render(self, painter: QPainter, width: int, height: int) -> None:
        self._last_w = max(320, width)
        self._last_h = max(240, height)
        painter.fillRect(0, 0, width, height, QColor("#080d12"))

        # Subtle dot grid
        painter.setPen(QColor(45, 212, 191, 40))
        for x in range(20, width, 36):
            for y in range(20, height, 36):
                painter.drawPoint(x, y)

        # Draw target buttons
        for btn in self._buttons:
            bx = int(btn.rx * width) - 68
            by = int(btn.ry * height) - 24
            glow_alpha = int(60 + btn.glow * 160)
            painter.fillRect(bx, by, 136, 48, QColor(18, 28, 36, 235))
            painter.setPen(QPen(QColor(0, 255, 136, glow_alpha), 2 + int(btn.glow * 2)))
            painter.drawRect(bx, by, 136, 48)
            painter.setPen(QColor("#e2f1f8"))
            painter.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
            painter.drawText(bx, by + 6, 136, 20, Qt.AlignmentFlag.AlignCenter, btn.label)
            painter.setPen(QColor("#2dd4bf"))
            painter.setFont(QFont("Consolas", 8))
            painter.drawText(bx, by + 26, 136, 16, Qt.AlignmentFlag.AlignCenter, f"CLICKS: {btn.clicks}")

        # Draw ghost cursors and trails
        for cur in self._cursors:
            c = QColor(cur.color)
            for idx, (tx, ty) in enumerate(cur.trail):
                alpha = int(20 + (idx / max(1, len(cur.trail))) * 110)
                c.setAlpha(alpha)
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(c)
                painter.drawEllipse(QPointF(tx, ty), 2.5, 2.5)

            c.setAlpha(235)
            poly = QPolygonF(
                [
                    QPointF(cur.x, cur.y),
                    QPointF(cur.x, cur.y + 18),
                    QPointF(cur.x + 5, cur.y + 14),
                    QPointF(cur.x + 9, cur.y + 21),
                    QPointF(cur.x + 12, cur.y + 19),
                    QPointF(cur.x + 8, cur.y + 12),
                    QPointF(cur.x + 14, cur.y + 11),
                ]
            )
            painter.setBrush(c)
            painter.setPen(QPen(QColor("#0a0e12"), 1))
            painter.drawPolygon(poly)
            painter.setPen(c)
            painter.setFont(QFont("Consolas", 7, QFont.Weight.Bold))
            painter.drawText(int(cur.x) + 14, int(cur.y) + 22, cur.label)

        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QColor("#2dd4bf"))
        painter.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        painter.drawText(16, 26, "GHOST CURSOR // REAL MOUSE UNTOUCHED")
