"""Persistent application settings and resource path helpers."""

from __future__ import annotations

import json
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


def get_base_dir() -> Path:
    """Return the application base directory (supports PyInstaller frozen builds)."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)  # type: ignore[attr-defined]
    return Path(__file__).resolve().parent.parent


def get_asset_path(*parts: str) -> Path:
    """Resolve a path inside the bundled assets directory."""
    return get_base_dir().joinpath("assets", *parts)


def get_config_path() -> Path:
    """Return the user-scoped JSON config path."""
    home = Path.home()
    config_dir = home / ".virus_museum"
    config_dir.mkdir(parents=True, exist_ok=True)
    return config_dir / "settings.json"


@dataclass
class AppSettings:
    """User preferences and museum exploration progress."""

    master_volume: float = 0.6
    muted: bool = False
    default_speed: float = 1.0
    target_fps: int = 60
    reduce_flicker: bool = False
    sound_enabled: bool = True
    simulations_completed: int = 0
    discovered_viruses: list[str] = field(default_factory=list)
    recent_viruses: list[str] = field(default_factory=list)
    total_runtime_seconds: float = 0.0

    def record_discovery(self, virus_id: str) -> None:
        if virus_id not in self.discovered_viruses:
            self.discovered_viruses.append(virus_id)
        if virus_id in self.recent_viruses:
            self.recent_viruses.remove(virus_id)
        self.recent_viruses.insert(0, virus_id)
        self.recent_viruses = self.recent_viruses[:6]

    def record_completion(self, virus_id: str) -> None:
        self.record_discovery(virus_id)
        self.simulations_completed += 1

    def reset_stats(self) -> None:
        self.simulations_completed = 0
        self.discovered_viruses.clear()
        self.recent_viruses.clear()
        self.total_runtime_seconds = 0.0


class SettingsManager:
    """Loads, validates, and saves AppSettings to JSON."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = path or get_config_path()
        self.settings = self._load()

    def _load(self) -> AppSettings:
        if not self.path.exists():
            return AppSettings()
        try:
            raw: dict[str, Any] = json.loads(self.path.read_text(encoding="utf-8"))
            defaults = asdict(AppSettings())
            filtered = {k: v for k, v in raw.items() if k in defaults}
            settings = AppSettings(**filtered)
            settings.master_volume = max(0.0, min(1.0, float(settings.master_volume)))
            settings.default_speed = max(0.25, min(3.0, float(settings.default_speed)))
            settings.target_fps = max(15, min(60, int(settings.target_fps)))
            return settings
        except (OSError, ValueError, TypeError):
            return AppSettings()

    def save(self) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(
                json.dumps(asdict(self.settings), indent=2),
                encoding="utf-8",
            )
        except OSError:
            pass
