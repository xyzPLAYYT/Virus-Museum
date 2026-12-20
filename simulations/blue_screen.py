"""Exhibit 03: Blue Screen Nightmare — fictional crash screen with recovery animation."""

from __future__ import annotations

import math
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen

from simulations.base import BaseSimulation, VirusMetadata


class BlueScreenSimulation(BaseSimulation):
    metadata = VirusMetadata(
        virus_id="blue_screen",
        index=3,
        name="Blue Screen Nightmare",
        icon_file="blue_screen.png",
        threat_class="System Illusion",
        danger_rating=6,
        accent_color="#38bdf8",
        personality="Overly dramatic, theatrical, secretly harmless.",
        short_description="Classic blue crash screen simulation with fake error codes and recovery.",
        description=(
            "Renders a stylized Windows-inspired blue crash screen inside the "
            "museum frame, displaying fictional error codes, a rising dump "
            "percentage, and an automatic lab recovery sequence."
        ),
        backstory=(
            "Curated as a tribute to computing's most iconic panic screen, "
            "Blue Screen Nightmare lets visitors experience the drama safely "
            "with zero risk to their real operating system."
        ),
        signature_effect="Simulated BSOD phase + automated recovery bar",
    )

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._phase = "crash"
        self._dump_pct = 0.0
        self._recovery_pct = 0.0
        self._recovery_logged = False

    def reset_state(self) -> None:
        self._phase = "crash"
        self._dump_pct = 0.0
        self._recovery_pct = 0.0
        self._recovery_logged = False

    def on_milestone(self, percent: int) -> None:
        if percent == 25:
            self.logger.error(
                "Fake stop code triggered: MUSEUM_BLUE_ILLUSION_0x0000DEAD.",
                source=self.metadata.virus_id,
            )
            self.sound_engine.play("error_beep")
        elif percent == 75:
            self.logger.recovery(
                "Recovery sequence started inside sandbox containment.",
                source=self.metadata.virus_id,
            )

    def step(self, dt: float) -> None:
        if self._progress < 65.0:
            self._phase = "crash"
            self._dump_pct = min(100.0, (self._progress / 65.0) * 100.0)
        else:
            if not self._recovery_logged:
                self._recovery_logged = True
                self.logger.recovery(
                    "Simulated memory dump complete — restoring lab viewport.",
                    source=self.metadata.virus_id,
                )
            self._phase = "recovery"
            self._recovery_pct = min(100.0, ((self._progress - 65.0) / 35.0) * 100.0)

    def render(self, painter: QPainter, width: int, height: int) -> None:
        if self._phase == "crash":
            painter.fillRect(0, 0, width, height, QColor("#005fb8"))
            pad_x = max(28, int(width * 0.09))
            y = max(36, int(height * 0.14))

            painter.setPen(QColor("#ffffff"))
            painter.setFont(QFont("Consolas", max(32, int(height * 0.12)), QFont.Weight.Bold))
            painter.drawText(pad_x, y + 32, ":(")

            y += max(66, int(height * 0.18))
            painter.setFont(QFont("Segoe UI", max(12, int(height * 0.036))))
            painter.drawText(
                pad_x,
                y,
                width - pad_x * 2,
                84,
                Qt.TextFlag.TextWordWrap,
                "Your fictional museum exhibit ran into a theatrical problem and "
                "needs to pretend to restart. No real files or Windows settings were touched.",
            )

            y += 96
            painter.setFont(QFont("Consolas", max(12, int(height * 0.033)), QFont.Weight.Bold))
            painter.drawText(pad_x, y, f"{int(self._dump_pct)}% complete")

            y += 38
            # Fake QR box
            qr_size = 64
            painter.fillRect(pad_x, y, qr_size, qr_size, QColor("#ffffff"))
            painter.setPen(QColor("#005fb8"))
            for i in range(0, qr_size, 8):
                for j in range(0, qr_size, 8):
                    if ((i + j) * 7 + int(self._elapsed * 2)) % 3 == 0:
                        painter.fillRect(pad_x + i + 2, y + j + 2, 5, 5, QColor("#005fb8"))

            painter.setPen(QColor("#e0f2fe"))
            painter.setFont(QFont("Consolas", 9))
            painter.drawText(pad_x + qr_size + 18, y + 18, "Fictional Stop Code:")
            painter.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
            painter.drawText(pad_x + qr_size + 18, y + 38, "DIGITAL_NIGHTMARE_0xCAFEBABE")
            painter.setFont(QFont("Consolas", 9))
            painter.drawText(pad_x + qr_size + 18, y + 58, "Status: CONTAINED_SANDBOX_SIMULATION")
        else:
            # Recovery animation
            painter.fillRect(0, 0, width, height, QColor("#07111a"))
            cx, cy = width // 2, int(height * 0.44)

            # Spinning ring
            painter.setPen(QPen(QColor("#1e3a52"), 6))
            painter.drawEllipse(cx - 34, cy - 34, 68, 68)
            start_angle = int((-self._elapsed * 280) % 360) * 16
            painter.setPen(QPen(QColor("#00ff88"), 6))
            painter.drawArc(cx - 34, cy - 34, 68, 68, start_angle, 110 * 16)

            painter.setPen(QColor("#00ff88"))
            painter.setFont(QFont("Consolas", 13, QFont.Weight.Bold))
            painter.drawText(0, cy + 52, width, 28, Qt.AlignmentFlag.AlignCenter, "RECOVERY SEQUENCE ACTIVE")

            bar_w = min(360, int(width * 0.6))
            bx = (width - bar_w) // 2
            by = cy + 92
            painter.fillRect(bx, by, bar_w, 14, QColor("#122230"))
            painter.fillRect(bx, by, int(bar_w * (self._recovery_pct / 100.0)), 14, QColor("#00ff88"))
            painter.setPen(QColor("#cbd5e1"))
            painter.setFont(QFont("Consolas", 9))
            painter.drawText(
                0,
                by + 22,
                width,
                22,
                Qt.AlignmentFlag.AlignCenter,
                f"RESTORING VIEWPORT INTEGRITY: {int(self._recovery_pct)}%",
            )
