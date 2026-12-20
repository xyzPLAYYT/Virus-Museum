"""Central registry and lifecycle manager for all 12 fictional simulations."""

from __future__ import annotations

from typing import Dict, List, Optional, Type

from PySide6.QtCore import QObject, Signal

from core.logger import ResearchLogger
from core.settings import SettingsManager
from core.sound_engine import SoundEngine
from simulations.base import BaseSimulation, SimulationState, VirusMetadata


class SimulationManager(QObject):
    """Coordinates simulation creation, state transitions, stats, and emergency stops."""

    state_changed = Signal(str, str)  # virus_id, state value
    progress_updated = Signal(str, float)  # virus_id, 0..100
    stats_changed = Signal()
    reality_effect = Signal(float)  # intensity 0.0..1.0 for main UI distortion
    emergency_stopped = Signal()

    def __init__(
        self,
        settings_manager: SettingsManager,
        logger: ResearchLogger,
        sound_engine: SoundEngine,
    ) -> None:
        super().__init__()
        self.settings_manager = settings_manager
        self.logger = logger
        self.sound_engine = sound_engine

        self._registry: Dict[str, Type[BaseSimulation]] = {}
        self._instances: Dict[str, BaseSimulation] = {}
        self._order: List[str] = []
        self._register_all()

    def _register_all(self) -> None:
        from simulations.blue_screen import BlueScreenSimulation
        from simulations.data_eater import DataEaterSimulation
        from simulations.digital_zombie import DigitalZombieSimulation
        from simulations.final_virus import FinalVirusSimulation
        from simulations.ghost_cursor import GhostCursorSimulation
        from simulations.glitch_phantom import GlitchPhantomSimulation
        from simulations.infinite_loop import InfiniteLoopSimulation
        from simulations.matrix_infection import MatrixInfectionSimulation
        from simulations.pixel_plague import PixelPlagueSimulation
        from simulations.reality_breaker import RealityBreakerSimulation
        from simulations.screen_meltdown import ScreenMeltdownSimulation
        from simulations.window_invasion import WindowInvasionSimulation

        sim_classes: List[Type[BaseSimulation]] = [
            PixelPlagueSimulation,
            WindowInvasionSimulation,
            BlueScreenSimulation,
            GlitchPhantomSimulation,
            DataEaterSimulation,
            MatrixInfectionSimulation,
            GhostCursorSimulation,
            ScreenMeltdownSimulation,
            InfiniteLoopSimulation,
            DigitalZombieSimulation,
            RealityBreakerSimulation,
            FinalVirusSimulation,
        ]
        for cls in sim_classes:
            vid = cls.metadata.virus_id
            self._registry[vid] = cls
            self._order.append(vid)

    def get_all_metadata(self) -> List[VirusMetadata]:
        return [self._registry[vid].metadata for vid in self._order]

    def get_metadata(self, virus_id: str) -> VirusMetadata:
        return self._registry[virus_id].metadata

    def get_or_create(self, virus_id: str) -> BaseSimulation:
        if virus_id not in self._instances:
            cls = self._registry[virus_id]
            sim = cls(
                logger=self.logger,
                sound_engine=self.sound_engine,
                settings_manager=self.settings_manager,
            )
            sim.state_changed.connect(
                lambda state, vid=virus_id: self._on_sim_state_changed(vid, state)
            )
            sim.progress_updated.connect(
                lambda progress, vid=virus_id: self.progress_updated.emit(vid, progress)
            )
            sim.completed.connect(lambda vid=virus_id: self._on_sim_completed(vid))
            sim.reality_intensity.connect(self.reality_effect.emit)
            sim.set_speed(self.settings_manager.settings.default_speed)
            self._instances[virus_id] = sim
        return self._instances[virus_id]

    def _on_sim_state_changed(self, virus_id: str, state: str) -> None:
        if state == SimulationState.RUNNING.value:
            self.settings_manager.settings.record_discovery(virus_id)
            self.settings_manager.save()
        if state in (SimulationState.STOPPED.value, SimulationState.IDLE.value):
            self.reality_effect.emit(0.0)
        self.state_changed.emit(virus_id, state)
        self.stats_changed.emit()

    def _on_sim_completed(self, virus_id: str) -> None:
        self.settings_manager.settings.record_completion(virus_id)
        self.settings_manager.save()
        self.logger.recovery(
            f"Simulation '{self.get_metadata(virus_id).name}' completed containment cycle.",
            source=virus_id,
        )
        self.stats_changed.emit()

    def get_active_ids(self) -> List[str]:
        return [
            vid
            for vid, sim in self._instances.items()
            if sim.state in (SimulationState.RUNNING, SimulationState.PAUSED)
        ]

    def get_running_count(self) -> int:
        return sum(
            1
            for sim in self._instances.values()
            if sim.state == SimulationState.RUNNING
        )

    def get_active_count(self) -> int:
        return len(self.get_active_ids())

    def get_discovered_count(self) -> int:
        return len(self.settings_manager.settings.discovered_viruses)

    def get_completed_count(self) -> int:
        return self.settings_manager.settings.simulations_completed

    def get_recent_metadata(self) -> List[VirusMetadata]:
        out: List[VirusMetadata] = []
        for vid in self.settings_manager.settings.recent_viruses:
            if vid in self._registry:
                out.append(self._registry[vid].metadata)
        return out

    def start(self, virus_id: str) -> None:
        sim = self.get_or_create(virus_id)
        sim.start()

    def pause(self, virus_id: str) -> None:
        sim = self._instances.get(virus_id)
        if sim:
            sim.pause()

    def resume(self, virus_id: str) -> None:
        sim = self._instances.get(virus_id)
        if sim:
            sim.resume()

    def stop(self, virus_id: str) -> None:
        sim = self._instances.get(virus_id)
        if sim:
            sim.stop()

    def set_speed(self, virus_id: str, speed: float) -> None:
        sim = self.get_or_create(virus_id)
        sim.set_speed(speed)

    def get_instance(self, virus_id: str) -> Optional[BaseSimulation]:
        return self._instances.get(virus_id)

    def emergency_stop_all(self) -> None:
        stopped = 0
        for sim in self._instances.values():
            if sim.state != SimulationState.IDLE and sim.state != SimulationState.STOPPED:
                sim.stop(silent=True)
                stopped += 1
        self.sound_engine.stop_all()
        self.sound_engine.play("sim_stop")
        self.reality_effect.emit(0.0)
        self.logger.recovery(
            f"EMERGENCY STOP engaged — terminated {stopped} active simulation(s).",
            source="SAFETY",
        )
        self.emergency_stopped.emit()
        self.stats_changed.emit()

    def cleanup_all(self) -> None:
        for sim in self._instances.values():
            sim.cleanup()
        self.sound_engine.stop_all()
        self.reality_effect.emit(0.0)
