"""Exhibit 05: Data Eater — fictional folders & files consumed purely visually."""

from __future__ import annotations

import random
from dataclasses import dataclass

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen

from simulations.base import BaseSimulation, VirusMetadata

FAKE_ITEMS = [
    ("cat_memes", "folder"),
    ("todo_2099.txt", "file"),
    ("lunch_plans.doc", "file"),
    ("secret_pizza", "folder"),
    ("definitely_not_bugs.py", "file"),
    ("museum_maps", "folder"),
    ("vacation_vr.zip", "file"),
    ("retro_themes", "folder"),
    ("coffee_log.csv", "file"),
    ("star_charts", "folder"),
    ("notes_final_v9.txt", "file"),
    ("soundboard.wav", "file"),
    ("arcade_saves", "folder"),
    ("readme_first.md", "file"),
    ("blueprint_x", "folder"),
]


@dataclass
class VirtualItem:
    name: str
    kind: str
    x: float
    y: float
    consumed: float = 0.0  # 0..1


class DataEaterSimulation(BaseSimulation):
    metadata = VirusMetadata(
        virus_id="data_eater",
        index=5,
        name="Data Eater",
        icon_file="data_eater.png",
        threat_class="Fictional Devourer",
        danger_rating=7,
        accent_color="#fbbf24",
        personality="Insatiable, comical, obsessed with snacking on imaginary folders.",
        short_description="Fake folders and files get visually chomped with zero disk access.",
        description=(
            "Displays a fictional directory grid whose cartoon folders and documents "
            "slowly get nibbled away by a Pac-style data corruption progress animation. "
            "Never reads, modifies, or deletes any real files."
        ),
        backstory=(
            "Cataloged as Specimen #05 in the Lab's Archive Wing, Data Eater represents "
            "the myth of the hungry computer worm turned into a safe visual exhibit."
        ),
        signature_effect="Animated virtual folder consumption + fake corruption meter",
    )

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._items: list[VirtualItem] = []
        self._target_idx = 0
        self._eater_x = 40.0
        self._eater_y = 120.0
        self.reset_state()

    def reset_state(self) -> None:
        self._items = [
            VirtualItem(name=n, kind=k, x=0.0, y=0.0, consumed=0.0)
            for n, k in FAKE_ITEMS
        ]
        self._target_idx = 0
        self._eater_x = 40.0
        self._eater_y = 120.0

    def on_milestone(self, percent: int) -> None:
        eaten = sum(1 for i in self._items if i.consumed >= 1.0)
        self.logger.warn(
            f"Fake memory corruption event — {eaten}/{len(self._items)} imaginary files nibbled.",
            source=self.metadata.virus_id,
        )
        if percent == 50:
            self.sound_engine.play("digital_static")

    def step(self, dt: float) -> None:
        if self._target_idx >= len(self._items):
            # Restart cycle gently after finishing all fake files
            for it in self._items:
                it.consumed = 0.0
            self._target_idx = 0
            return

        target = self._items[self._target_idx]
        target.consumed = min(1.0, target.consumed + dt * 0.95)
        # Move visual chomper toward target slot
        self._eater_x += (target.x - self._eater_x) * min(1.0, dt * 8.0)
        self._eater_y += (target.y - self._eater_y) * min(1.0, dt * 8.0)
        if target.consumed >= 1.0:
            self._target_idx += 1

    def render(self, painter: QPainter, width: int, height: int) -> None:
        painter.fillRect(0, 0, width, height, QColor("#090d12"))

        cols = 5
        rows = 3
        pad_x = 34
        top_y = 86
        cell_w = max(90, (width - pad_x * 2) // cols)
        cell_h = max(72, (height - top_y - 68) // rows)

        for idx, item in enumerate(self._items):
            r = idx // cols
            c = idx % cols
            cx = pad_x + c * cell_w + cell_w // 2
            cy = top_y + r * cell_h + cell_h // 2
            item.x = float(cx)
            item.y = float(cy)

            if item.consumed >= 1.0:
                painter.setPen(QColor("#2c3c48"))
                painter.setFont(QFont("Consolas", 8))
                painter.drawText(cx - 42, cy - 10, 84, 20, Qt.AlignmentFlag.AlignCenter, "[EATEN]")
                continue

            alpha = int(255 * (1.0 - item.consumed * 0.65))
            if item.kind == "folder":
                col = QColor(251, 191, 36, alpha)
                painter.fillRect(cx - 24, cy - 22, 22, 8, col)
                painter.fillRect(cx - 24, cy - 14, 48, 30, col)
            else:
                col = QColor(0, 255, 136, alpha)
                painter.fillRect(cx - 18, cy - 22, 36, 40, col)
                painter.setPen(QColor(10, 16, 20, alpha))
                painter.drawLine(cx - 10, cy - 8, cx + 10, cy - 8)
                painter.drawLine(cx - 10, cy + 2, cx + 8, cy + 2)

            # Bite holes
            if item.consumed > 0.1:
                bite = int(26 * item.consumed)
                painter.setBrush(QColor("#090d12"))
                painter.setPen(Qt.PenStyle.NoPen)
                painter.drawEllipse(cx + 2, cy - 14, bite, bite)
                painter.drawEllipse(cx - 12, cy - 2, bite, bite)
                painter.setBrush(Qt.BrushStyle.NoBrush)

            painter.setPen(QColor("#cbd5e1"))
            painter.setFont(QFont("Consolas", 8))
            short = item.name[:13] + ".." if len(item.name) > 15 else item.name
            painter.drawText(cx - cell_w // 2 + 4, cy + 22, cell_w - 8, 20, Qt.AlignmentFlag.AlignCenter, short)

        # Animated chomping indicator
        mouth = 20 + int(abs(random.uniform(0, 1)) * 28)
        painter.setBrush(QColor("#ff4655"))
        painter.setPen(QPen(QColor("#fbbf24"), 2))
        painter.drawPie(int(self._eater_x) - 22, int(self._eater_y) - 22, 44, 44, mouth * 16, (360 - mouth * 2) * 16)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        # Header progress bar
        avg_corrupt = (sum(i.consumed for i in self._items) / len(self._items)) * 100.0
        painter.fillRect(18, 16, width - 36, 48, QColor("#111820"))
        painter.setPen(QColor("#fbbf24"))
        painter.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        painter.drawText(30, 36, f"FICTIONAL DATA CORRUPTION: {avg_corrupt:5.1f}%  (ZERO REAL FILES ACCESSED)")
        bar_w = width - 60
        painter.fillRect(30, 46, bar_w, 10, QColor("#1f2b36"))
        painter.fillRect(30, 46, int(bar_w * (avg_corrupt / 100.0)), 10, QColor("#ff4655"))
