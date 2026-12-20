"""Exhibit 02: Window Invasion — bouncing fake error dialogs inside the canvas."""

from __future__ import annotations

import random
from dataclasses import dataclass

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen

from simulations.base import BaseSimulation, VirusMetadata

FUNNY_ERRORS = [
    ("ERROR 404", "Sense of humor not found. Please smile to retry."),
    ("COFFEE.SYS", "Warning: Caffeine buffer dangerously low."),
    ("OOPS.DLL", "Keyboard suspected of judging your typing speed."),
    ("MATH_FAULT", "2 + 2 returned 5 for dramatic effect."),
    ("TASK_FAIL", "Successfully failed to fail successfully."),
    ("MEM_LEAK", "Virtual hamster stopped spinning the CPU wheel."),
    ("CLOUD_ERR", "The cloud moved slightly to the left."),
    ("PIXEL_WARN", "One pixel refuses to cooperate today."),
    ("LAB_NOTICE", "This popup is 100% fictional and harmless."),
    ("DUCK.EXE", "Rubber duck debugger went on lunch break."),
]


@dataclass
class FakeWindow:
    x: float
    y: float
    vx: float
    vy: float
    w: int
    h: int
    title: str
    message: str
    accent: str


class WindowInvasionSimulation(BaseSimulation):
    metadata = VirusMetadata(
        virus_id="window_invasion",
        index=2,
        name="Window Invasion",
        icon_file="window_invasion.png",
        threat_class="Popup Swarm",
        danger_rating=5,
        accent_color="#ff4655",
        personality="Needy, loud, relentlessly comedic.",
        short_description="Multiplying fake error windows bounce and overlap inside the canvas.",
        description=(
            "Spawns humorous, self-contained error dialogs that drift, bounce off "
            "the containment walls, and stack over each other."
        ),
        backstory=(
            "Inspired by classic desktop pranks of the early 2000s, Window Invasion "
            "replaces real system popups with witty fictional alerts trapped safely "
            "inside the museum viewport."
        ),
        signature_effect="Physics-bouncing fake dialog swarm",
    )

    MAX_WINDOWS = 16

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._windows: list[FakeWindow] = []
        self._spawn_timer = 0.0
        self._last_w = 720
        self._last_h = 440

    def reset_state(self) -> None:
        self._windows.clear()
        self._spawn_timer = 0.6

    def _spawn_window(self) -> None:
        if len(self._windows) >= self.MAX_WINDOWS:
            return
        title, msg = random.choice(FUNNY_ERRORS)
        w = random.randint(210, 260)
        h = random.randint(96, 114)
        max_x = max(20, self._last_w - w - 12)
        max_y = max(20, self._last_h - h - 12)
        accent = random.choice(["#ff4655", "#fbbf24", "#00ff88", "#38bdf8"])
        self._windows.append(
            FakeWindow(
                x=random.uniform(12, max_x),
                y=random.uniform(12, max_y),
                vx=random.choice([-1, 1]) * random.uniform(75, 165),
                vy=random.choice([-1, 1]) * random.uniform(60, 140),
                w=w,
                h=h,
                title=title,
                message=msg,
                accent=accent,
            )
        )
        if len(self._windows) % 4 == 1:
            self.sound_engine.play("error_beep")

    def on_milestone(self, percent: int) -> None:
        self.logger.warn(
            f"Fake dialog swarm expanded to {len(self._windows)} contained windows ({percent}%).",
            source=self.metadata.virus_id,
        )

    def step(self, dt: float) -> None:
        self._spawn_timer += dt
        if self._spawn_timer >= 0.85 and len(self._windows) < self.MAX_WINDOWS:
            self._spawn_timer = 0.0
            self._spawn_window()

        for win in self._windows:
            win.x += win.vx * dt
            win.y += win.vy * dt
            if win.x < 8:
                win.x = 8
                win.vx = abs(win.vx)
            elif win.x + win.w > self._last_w - 8:
                win.x = max(8, self._last_w - win.w - 8)
                win.vx = -abs(win.vx)
            if win.y < 8:
                win.y = 8
                win.vy = abs(win.vy)
            elif win.y + win.h > self._last_h - 8:
                win.y = max(8, self._last_h - win.h - 8)
                win.vy = -abs(win.vy)

    def render(self, painter: QPainter, width: int, height: int) -> None:
        self._last_w = max(280, width)
        self._last_h = max(200, height)
        painter.fillRect(0, 0, width, height, QColor("#0a0e13"))

        # Subtle background scan grid
        painter.setPen(QPen(QColor(255, 70, 85, 16), 1))
        for x in range(0, width, 40):
            painter.drawLine(x, 0, x, height)
        for y in range(0, height, 40):
            painter.drawLine(0, y, width, y)

        for win in self._windows:
            rx, ry = int(win.x), int(win.y)
            # Shadow
            painter.fillRect(rx + 5, ry + 6, win.w, win.h, QColor(0, 0, 0, 120))
            # Body
            painter.fillRect(rx, ry, win.w, win.h, QColor("#151c24"))
            painter.setPen(QPen(QColor(win.accent), 2))
            painter.drawRect(rx, ry, win.w, win.h)
            # Title bar
            painter.fillRect(rx + 1, ry + 1, win.w - 2, 24, QColor(win.accent))
            painter.setPen(QColor("#0a0e13"))
            painter.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
            painter.drawText(rx + 8, ry + 17, win.title)
            painter.drawText(rx + win.w - 18, ry + 17, "x")
            # Message body
            painter.setPen(QColor("#dce7ed"))
            painter.setFont(QFont("Consolas", 8))
            painter.drawText(
                rx + 10,
                ry + 32,
                win.w - 20,
                win.h - 46,
                Qt.TextFlag.TextWordWrap,
                win.message,
            )
            # Fake OK button
            bx, by = rx + win.w - 58, ry + win.h - 24
            painter.fillRect(bx, by, 48, 18, QColor("#24303c"))
            painter.setPen(QPen(QColor("#4e6577"), 1))
            painter.drawRect(bx, by, 48, 18)
            painter.setPen(QColor("#00ff88"))
            painter.drawText(bx, by, 48, 18, Qt.AlignmentFlag.AlignCenter, "OK")

        # HUD
        painter.fillRect(14, 14, 245, 34, QColor(8, 12, 16, 215))
        painter.setPen(QColor("#ff4655"))
        painter.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        painter.drawText(24, 35, f"CONTAINED POPUPS: {len(self._windows):02d} / {self.MAX_WINDOWS}")
