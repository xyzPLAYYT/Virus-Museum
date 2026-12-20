"""Main application window orchestrating navigation, simulations, and safety stop."""

from __future__ import annotations

import math
import time

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QKeySequence, QShortcut
from PySide6.QtWidgets import QHBoxLayout, QMainWindow, QStackedWidget, QWidget

from core.logger import ResearchLogger
from core.settings import SettingsManager, get_asset_path
from core.simulation_manager import SimulationManager
from core.sound_engine import SoundEngine
from ui.about_view import AboutView
from ui.active_view import ActiveSimulationsView
from ui.dashboard import DashboardView
from ui.settings_view import SettingsView
from ui.sidebar import Sidebar
from ui.simulation_view import SimulationView
from ui.terminal import ResearchLogsView
from ui.virus_cards import VirusCollectionView


class MainWindow(QMainWindow):
    """Primary desktop window for the Virus Museum."""

    def __init__(
        self,
        settings_manager: SettingsManager,
        logger: ResearchLogger,
        sound_engine: SoundEngine,
        manager: SimulationManager,
    ) -> None:
        super().__init__()
        self.settings_manager = settings_manager
        self.logger = logger
        self.sound_engine = sound_engine
        self.manager = manager

        self.setWindowTitle("VIRUS MUSEUM — Digital Plague Laboratory")
        self.setMinimumSize(1120, 700)
        self.resize(1280, 800)

        icon_path = get_asset_path("icons", "museum_logo.png")
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

        central = QWidget()
        central.setObjectName("rootWindow")
        self.setCentralWidget(central)
        self._root_layout = QHBoxLayout(central)
        self._root_layout.setContentsMargins(0, 0, 0, 0)
        self._root_layout.setSpacing(0)

        self.sidebar = Sidebar()
        self._root_layout.addWidget(self.sidebar)

        self.stack = QStackedWidget()
        self._root_layout.addWidget(self.stack, 1)

        # Build pages
        self.dashboard = DashboardView(self.manager)
        self.collection = VirusCollectionView(self.manager)
        self.sim_view = SimulationView(self.manager, self.logger)
        self.active_view = ActiveSimulationsView(self.manager)
        self.logs_view = ResearchLogsView(self.logger)
        self.settings_view = SettingsView(self.settings_manager, self.sound_engine, self.logger)
        self.about_view = AboutView()

        self._pages = {
            "dashboard": self.dashboard,
            "collection": self.collection,
            "simulation": self.sim_view,
            "active": self.active_view,
            "logs": self.logs_view,
            "settings": self.settings_view,
            "about": self.about_view,
        }
        for page in self._pages.values():
            self.stack.addWidget(page)

        # Navigation wiring
        self.sidebar.navigate.connect(self._navigate)
        self.sidebar.emergency_stop.connect(self.manager.emergency_stop_all)

        self.dashboard.open_virus.connect(self._open_virus)
        self.dashboard.open_collection.connect(lambda: self._navigate("collection"))
        self.collection.open_virus.connect(self._open_virus)
        self.active_view.open_virus.connect(self._open_virus)
        self.sim_view.back_requested.connect(lambda: self._navigate("collection"))

        self.manager.stats_changed.connect(self._refresh_stats)
        self.settings_view.stats_reset.connect(self._refresh_stats)
        self.manager.reality_effect.connect(self._apply_reality_effect)

        # Global Emergency Stop hotkey: Ctrl+Shift+Esc
        self._estop_shortcut = QShortcut(QKeySequence("Ctrl+Shift+Esc"), self)
        self._estop_shortcut.activated.connect(self.manager.emergency_stop_all)

        self.logger.system("Digital Plague Laboratory online. All 12 exhibits contained.", source="LAB")
        self._navigate("dashboard")

    def _navigate(self, key: str) -> None:
        page = self._pages.get(key)
        if page is None:
            return
        self.stack.setCurrentWidget(page)
        if key != "simulation":
            self.sidebar.set_active(key)
        if key == "dashboard":
            self.dashboard.refresh()
        elif key == "active":
            self.active_view.refresh()

    def _open_virus(self, virus_id: str) -> None:
        self.sim_view.load_virus(virus_id)
        self.stack.setCurrentWidget(self.sim_view)
        self.sidebar.set_active("collection")

    def _refresh_stats(self) -> None:
        self.dashboard.refresh()
        self.sidebar.update_active_count(self.manager.get_active_count())

    def _apply_reality_effect(self, intensity: float) -> None:
        """Apply gentle, reversible viewport tremor when Reality Breaker or Final Virus peaks."""
        self.dashboard.set_distortion_text(intensity)
        if intensity <= 0.02:
            self._root_layout.setContentsMargins(0, 0, 0, 0)
            self.setWindowTitle("VIRUS MUSEUM — Digital Plague Laboratory")
            return
        t = time.monotonic() * 26.0
        amp = int(round(intensity * 6))
        dx = int(math.sin(t) * amp)
        dy = int(math.cos(t * 1.3) * amp)
        self._root_layout.setContentsMargins(max(0, dx), max(0, dy), max(0, -dx), max(0, -dy))
        self.setWindowTitle("V1RU5 MU53UM // R34L1TY D35YNC [SIMULATION]")

    def closeEvent(self, event) -> None:  # type: ignore[override]
        self.manager.cleanup_all()
        self.settings_manager.save()
        super().closeEvent(event)
