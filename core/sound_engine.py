"""Optional sound effects engine using PySide6 QSoundEffect (never auto-plays on launch)."""

from __future__ import annotations

from pathlib import Path
from typing import Dict

from PySide6.QtCore import QObject, QUrl

try:
    from PySide6.QtMultimedia import QSoundEffect

    MULTIMEDIA_AVAILABLE = True
except Exception:
    QSoundEffect = None  # type: ignore[assignment,misc]
    MULTIMEDIA_AVAILABLE = False

from core.settings import SettingsManager, get_asset_path

SOUND_FILES = {
    "error_beep": "error_beep.wav",
    "glitch": "glitch.wav",
    "warning_alarm": "warning_alarm.wav",
    "digital_static": "digital_static.wav",
    "sim_start": "sim_start.wav",
    "sim_stop": "sim_stop.wav",
}


class SoundEngine(QObject):
    """Plays pre-generated WAV sound effects respecting master volume and mute."""

    def __init__(self, settings_manager: SettingsManager) -> None:
        super().__init__()
        self._settings_manager = settings_manager
        self._effects: Dict[str, object] = {}
        self._ready = False
        self._init_effects()

    def _init_effects(self) -> None:
        if not MULTIMEDIA_AVAILABLE or QSoundEffect is None:
            return
        for name, filename in SOUND_FILES.items():
            path: Path = get_asset_path("sounds", filename)
            if not path.exists():
                continue
            try:
                effect = QSoundEffect(self)
                effect.setSource(QUrl.fromLocalFile(str(path)))
                effect.setVolume(self._effective_volume())
                self._effects[name] = effect
            except Exception:
                continue
        self._ready = bool(self._effects)

    def _effective_volume(self) -> float:
        s = self._settings_manager.settings
        if not s.sound_enabled or s.muted:
            return 0.0
        return max(0.0, min(1.0, float(s.master_volume)))

    def apply_settings(self) -> None:
        vol = self._effective_volume()
        for effect in self._effects.values():
            try:
                effect.setVolume(vol)  # type: ignore[attr-defined]
            except Exception:
                pass

    def play(self, sound_name: str) -> None:
        """Play a named sound effect if enabled and not muted."""
        if not self._ready:
            return
        s = self._settings_manager.settings
        if not s.sound_enabled or s.muted or s.master_volume <= 0.001:
            return
        effect = self._effects.get(sound_name)
        if effect is None:
            return
        try:
            effect.setVolume(self._effective_volume())  # type: ignore[attr-defined]
            if effect.isPlaying():  # type: ignore[attr-defined]
                effect.stop()  # type: ignore[attr-defined]
            effect.play()  # type: ignore[attr-defined]
        except Exception:
            pass

    def stop_all(self) -> None:
        for effect in self._effects.values():
            try:
                effect.stop()  # type: ignore[attr-defined]
            except Exception:
                pass
