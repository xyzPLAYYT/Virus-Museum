"""Entry point for VIRUS MUSEUM — A Collection of Digital Nightmares."""

from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from core.logger import ResearchLogger
from core.settings import SettingsManager
from core.simulation_manager import SimulationManager
from core.sound_engine import SoundEngine
from ui.main_window import MainWindow
from ui.theme import DARK_LAB_QSS


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Virus Museum")
    app.setOrganizationName("Digital Plague Laboratory")
    app.setStyleSheet(DARK_LAB_QSS)

    settings_manager = SettingsManager()
    logger = ResearchLogger()
    sound_engine = SoundEngine(settings_manager)
    manager = SimulationManager(settings_manager, logger, sound_engine)

    window = MainWindow(settings_manager, logger, sound_engine, manager)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
