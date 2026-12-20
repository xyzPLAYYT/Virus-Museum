"""Centralized terminal-style research logger with Qt signal support."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Callable, List

from PySide6.QtCore import QObject, Signal


@dataclass(frozen=True)
class LogEntry:
    """A single fictional laboratory log event."""

    timestamp: str
    level: str  # INFO, WARN, ERROR, CRITICAL, SYSTEM, RECOVERY
    source: str
    message: str


LEVEL_COLORS = {
    "INFO": "#5eead4",
    "SYSTEM": "#00ff88",
    "WARN": "#fbbf24",
    "ERROR": "#ff4655",
    "CRITICAL": "#ff2e63",
    "RECOVERY": "#60a5fa",
}


class ResearchLogger(QObject):
    """Stores simulation activity logs and emits updates to UI listeners."""

    entry_added = Signal(object)  # LogEntry
    logs_cleared = Signal()

    def __init__(self, max_entries: int = 800) -> None:
        super().__init__()
        self._max_entries = max_entries
        self._entries: List[LogEntry] = []
        self._callbacks: List[Callable[[LogEntry], None]] = []

    @property
    def entries(self) -> List[LogEntry]:
        return list(self._entries)

    def add_listener(self, callback: Callable[[LogEntry], None]) -> None:
        self._callbacks.append(callback)

    def log(self, message: str, level: str = "INFO", source: str = "CORE") -> LogEntry:
        level_upper = level.upper()
        if level_upper not in LEVEL_COLORS:
            level_upper = "INFO"
        entry = LogEntry(
            timestamp=datetime.now().strftime("%H:%M:%S.%f")[:-3],
            level=level_upper,
            source=source.upper(),
            message=message,
        )
        self._entries.append(entry)
        if len(self._entries) > self._max_entries:
            self._entries = self._entries[-self._max_entries :]
        self.entry_added.emit(entry)
        for cb in list(self._callbacks):
            try:
                cb(entry)
            except Exception:
                pass
        return entry

    def info(self, message: str, source: str = "CORE") -> LogEntry:
        return self.log(message, "INFO", source)

    def system(self, message: str, source: str = "LAB") -> LogEntry:
        return self.log(message, "SYSTEM", source)

    def warn(self, message: str, source: str = "SIM") -> LogEntry:
        return self.log(message, "WARN", source)

    def error(self, message: str, source: str = "SIM") -> LogEntry:
        return self.log(message, "ERROR", source)

    def critical(self, message: str, source: str = "ALERT") -> LogEntry:
        return self.log(message, "CRITICAL", source)

    def recovery(self, message: str, source: str = "SAFEGUARD") -> LogEntry:
        return self.log(message, "RECOVERY", source)

    def clear(self) -> None:
        self._entries.clear()
        self.logs_cleared.emit()

    def export_text(self) -> str:
        lines = [
            f"[{e.timestamp}] [{e.level:<8}] [{e.source}] {e.message}"
            for e in self._entries
        ]
        return "\n".join(lines)
