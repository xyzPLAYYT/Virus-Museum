"""Exhibit 09: Infinite Loop — cascading nested fake windows with counter & safety cap."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen

from simulations.base import BaseSimulation, VirusMetadata


class InfiniteLoopSimulation(BaseSimulation):
    metadata = VirusMetadata(
        virus_id="infinite_loop",
        index=9,
        name="Infinite Loop",
        icon_file="infinite_loop.png",
        threat_class="Recursive Cascade",
        danger_rating=6,
        accent_color="#34d399",
        personality="Stubborn, recursive, politely refuses to exit.",
        short_description="Multiplying nested fake windows inside a contained area with a hard cap.",
        description=(
            "Demonstrates the classic recursion cascade by spawning self-similar "
            "application windows in a spiraling tunnel, complete with a live counter "
            "and a hard containment limit."
        ),
        backstory=(
            "Curated from the Museum's Algorithm Wing as a visual lesson on "
            "missing base cases: while(True) looks mesmerizing when safely bounded."
        ),
        signature_effect="Recursive window cascade with live counter & safety cap",
    )

    MAX_COUNT = 60

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._count = 1
        self._spawn_acc = 0.0

    def reset_state(self) -> None:
        self._count = 1
        self._spawn_acc = 0.0

    def on_milestone(self, percent: int) -> None:
        self.logger.warn(
            f"Loop iteration counter reached {self._count}/{self.MAX_COUNT} ({percent}%).",
            source=self.metadata.virus_id,
        )

    def step(self, dt: float) -> None:
        self._spawn_acc += dt
        if self._spawn_acc >= 0.28:
            self._spawn_acc = 0.0
            if self._count < self.MAX_COUNT:
                self._count += 1
                if self._count % 15 == 0:
                    self.sound_engine.play("error_beep")

    def render(self, painter: QPainter, width: int, height: int) -> None:
        painter.fillRect(0, 0, width, height, QColor("#060b0f"))

        win_w = min(290, max(170, int(width * 0.42)))
        win_h = min(160, max(100, int(height * 0.34)))
        visible = min(self._count, 28)
        start_idx = max(0, self._count - visible)

        for i in range(visible):
            num = start_idx + i + 1
            t = i / max(1, visible - 1)
            x = int(28 + ((width - win_w - 56) * (0.1 + 0.8 * ((num * 0.073) % 1.0))))
            y = int(58 + ((height - win_h - 80) * (0.1 + 0.8 * ((num * 0.119) % 1.0))))
            border = QColor("#00ff88") if num < self.MAX_COUNT else QColor("#ff4655")
            painter.fillRect(x, y, win_w, win_h, QColor(14, 21, 27, 235))
            painter.setPen(QPen(border, 2 if i == visible - 1 else 1))
            painter.drawRect(x, y, win_w, win_h)
            painter.fillRect(x + 1, y + 1, win_w - 2, 22, border)
            painter.setPen(QColor("#071014"))
            painter.setFont(QFont("Consolas", 8, QFont.Weight.Bold))
            painter.drawText(x + 8, y + 16, f"LOOP_INSTANCE #{num:02d}")

            painter.setPen(QColor("#c8dde6"))
            painter.setFont(QFont("Consolas", 8))
            painter.drawText(x + 12, y + 48, f"while True: spawn(#{num + 1})")
            painter.setPen(QColor("#7191a1"))
            painter.drawText(x + 12, y + 70, "Base case: SAFETY CAP ENABLED")
            painter.setPen(QColor(0, 255, 136, int(110 + 145 * t)))
            painter.drawText(x + 12, y + 92, f"Depth: {num} / {self.MAX_COUNT}")

        # Top telemetry bar
        painter.fillRect(14, 12, width - 28, 34, QColor(8, 12, 16, 230))
        painter.setPen(QColor("#34d399") if self._count < self.MAX_COUNT else QColor("#ff4655"))
        painter.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        cap_text = "CAP REACHED — LOOP CONTAINED" if self._count >= self.MAX_COUNT else "SPAWNING CONTAINED WINDOWS..."
        painter.drawText(26, 33, f"COUNT: {self._count:02d} / {self.MAX_COUNT}   |   {cap_text}")
