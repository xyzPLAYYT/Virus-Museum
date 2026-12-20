"""Exhibit 10: Digital Zombie — cartoon desktop icons come alive inside the museum."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen

from simulations.base import BaseSimulation, VirusMetadata

ZOMBIE_QUIPS = [
    "BRAAAINS... (RAM)",
    "NEED... MORE... CACHE!",
    "WHO DELETED MY SNACK?",
    "404: PULSE NOT FOUND",
    "SHAMBLE.EXE RUNNING",
]


@dataclass
class ZombieIcon:
    name: str
    x: float
    y: float
    vx: float
    vy: float
    wobble_phase: float
    quip: str
    infected: bool = False


class DigitalZombieSimulation(BaseSimulation):
    metadata = VirusMetadata(
        virus_id="digital_zombie",
        index=10,
        name="Digital Zombie",
        icon_file="digital_zombie.png",
        threat_class="Undead Icon Swarm",
        danger_rating=5,
        accent_color="#84cc16",
        personality="Goofy, dramatic, craves imaginary RAM snacks.",
        short_description="Fake desktop icons wake up as animated cartoon zombies and wobble around.",
        description=(
            "Brings a grid of fictional desktop shortcuts to life with glowing eyes, "
            "wobbly cartoon walks, speech bubbles, and harmless comic collisions."
        ),
        backstory=(
            "Part of the Museum's Halloween Vault, Digital Zombie asks the eternal "
            "cyber-question: what happens to shortcuts nobody has clicked since 2008?"
        ),
        signature_effect="Animated zombie icon swarm with cartoon quips",
    )

    ICON_NAMES = ["Recycle", "Notes", "Arcade", "Photos", "Music", "Mail", "Backup", "LabMap"]

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._zombies: list[ZombieIcon] = []
        self._last_w = 720
        self._last_h = 440
        self.reset_state()

    def reset_state(self) -> None:
        self._zombies = []
        for idx, name in enumerate(self.ICON_NAMES):
            self._zombies.append(
                ZombieIcon(
                    name=name,
                    x=90.0 + (idx % 4) * 145.0,
                    y=110.0 + (idx // 4) * 155.0,
                    vx=random.choice([-1, 1]) * random.uniform(28, 62),
                    vy=random.choice([-1, 1]) * random.uniform(20, 48),
                    wobble_phase=random.uniform(0, math.tau),
                    quip=random.choice(ZOMBIE_QUIPS),
                    infected=(idx == 0),
                )
            )

    def on_milestone(self, percent: int) -> None:
        count = sum(1 for z in self._zombies if z.infected)
        self.logger.info(
            f"Comic undead event: {count}/{len(self._zombies)} fake icons reanimated ({percent}%).",
            source=self.metadata.virus_id,
        )

    def step(self, dt: float) -> None:
        for z in self._zombies:
            z.wobble_phase += dt * (6.5 if z.infected else 1.5)
            if z.infected:
                z.x += z.vx * dt
                z.y += z.vy * dt
                if z.x < 48:
                    z.x = 48
                    z.vx = abs(z.vx)
                elif z.x > self._last_w - 48:
                    z.x = max(48, self._last_w - 48)
                    z.vx = -abs(z.vx)
                if z.y < 64:
                    z.y = 64
                    z.vy = abs(z.vy)
                elif z.y > self._last_h - 52:
                    z.y = max(64, self._last_h - 52)
                    z.vy = -abs(z.vy)

        # Spread funny zombie status on proximity
        for a in self._zombies:
            if not a.infected:
                continue
            for b in self._zombies:
                if not b.infected and math.hypot(a.x - b.x, a.y - b.y) < 78:
                    b.infected = True
                    b.quip = random.choice(ZOMBIE_QUIPS)

    def render(self, painter: QPainter, width: int, height: int) -> None:
        self._last_w = max(320, width)
        self._last_h = max(240, height)
        painter.fillRect(0, 0, width, height, QColor("#090f0a"))

        # Subtle turf grid
        painter.setPen(QPen(QColor(132, 204, 22, 18), 1))
        for x in range(0, width, 42):
            painter.drawLine(x, 0, x, height)
        for y in range(0, height, 42):
            painter.drawLine(0, y, width, y)

        for z in self._zombies:
            wobble = math.sin(z.wobble_phase) * (9.0 if z.infected else 1.5)
            painter.save()
            painter.translate(z.x, z.y)
            painter.rotate(wobble)

            body_col = QColor("#84cc16") if z.infected else QColor("#38bdf8")
            painter.fillRect(-24, -24, 48, 46, body_col)
            painter.setPen(QPen(QColor("#090f0a"), 2))
            painter.drawRect(-24, -24, 48, 46)

            # Eyes
            if z.infected:
                painter.setBrush(QColor("#ff4655"))
                painter.drawEllipse(-15, -12, 10, 10)
                painter.setBrush(QColor("#fbbf24"))
                painter.drawEllipse(5, -14, 12, 12)
                # Stitched mouth
                painter.setPen(QPen(QColor("#0c140e"), 3))
                painter.drawLine(-12, 10, 12, 10)
                painter.fillRect(-6, 9, 4, 5, QColor("#f0fdf4"))
                painter.fillRect(2, 9, 4, 5, QColor("#f0fdf4"))
            else:
                painter.setBrush(QColor("#0b1318"))
                painter.drawEllipse(-12, -10, 6, 6)
                painter.drawEllipse(6, -10, 6, 6)
                painter.drawLine(-8, 8, 8, 8)
            painter.setBrush(Qt.BrushStyle.NoBrush)

            painter.setPen(QColor("#e5f9e0"))
            painter.setFont(QFont("Consolas", 8, QFont.Weight.Bold))
            painter.drawText(-40, 26, 80, 18, Qt.AlignmentFlag.AlignCenter, z.name)
            painter.restore()

            if z.infected:
                # Speech bubble
                bx, by = int(z.x) - 56, int(z.y) - 52
                painter.fillRect(bx, by, 124, 20, QColor(12, 22, 14, 230))
                painter.setPen(QPen(QColor("#84cc16"), 1))
                painter.drawRect(bx, by, 124, 20)
                painter.setPen(QColor("#bef264"))
                painter.setFont(QFont("Consolas", 7))
                painter.drawText(bx + 2, by, 120, 20, Qt.AlignmentFlag.AlignCenter, z.quip)

        inf_count = sum(1 for z in self._zombies if z.infected)
        painter.setPen(QColor("#84cc16"))
        painter.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        painter.drawText(16, 26, f"UNDEAD SHORTCUTS: {inf_count} / {len(self._zombies)}")
