"""Terminal-style Research Logs viewer with color-coded timestamps and export."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from core.logger import LEVEL_COLORS, LogEntry, ResearchLogger


class ResearchLogsView(QWidget):
    """Full terminal log console displaying fictional laboratory telemetry."""

    def __init__(self, logger: ResearchLogger, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.logger = logger

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 22, 28, 18)
        root.setSpacing(12)

        header = QHBoxLayout()
        col = QVBoxLayout()
        title = QLabel("Research Logs")
        title.setFont(QFont("Consolas", 19, QFont.Weight.Bold))
        title.setStyleSheet("color: #00ff88;")
        sub = QLabel("Chronological terminal stream of fictional simulation telemetry and events.")
        sub.setStyleSheet("color: #8ba3b0; font-size: 12px;")
        col.addWidget(title)
        col.addWidget(sub)
        header.addLayout(col, 1)

        self._filter = QComboBox()
        self._filter.addItems(["ALL", "SYSTEM", "INFO", "WARN", "ERROR", "CRITICAL", "RECOVERY"])
        self._filter.setFixedWidth(120)
        self._filter.currentTextChanged.connect(self._reload)

        export_btn = QPushButton("EXPORT LOG")
        export_btn.setProperty("class", "primaryBtn")
        export_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        export_btn.clicked.connect(self._export_logs)

        clear_btn = QPushButton("CLEAR")
        clear_btn.setProperty("class", "dangerBtn")
        clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        clear_btn.clicked.connect(self.logger.clear)

        header.addWidget(self._filter)
        header.addWidget(export_btn)
        header.addWidget(clear_btn)
        root.addLayout(header)

        self._terminal = QTextEdit()
        self._terminal.setObjectName("terminalOutput")
        self._terminal.setReadOnly(True)
        root.addWidget(self._terminal, 1)

        self.logger.entry_added.connect(self._on_entry)
        self.logger.logs_cleared.connect(self._terminal.clear)
        self._reload()

    def _matches(self, entry: LogEntry) -> bool:
        sel = self._filter.currentText()
        return sel == "ALL" or entry.level == sel

    def _format_html(self, entry: LogEntry) -> str:
        color = LEVEL_COLORS.get(entry.level, "#e6f2ef")
        return (
            f'<span style="color:#55707f">[{entry.timestamp}]</span> '
            f'<span style="color:{color};font-weight:bold">[{entry.level:&lt;8}]</span> '
            f'<span style="color:#7c97a6">[{entry.source}]</span> '
            f'<span style="color:#e6f2ef">{entry.message}</span>'
        )

    def _on_entry(self, entry: LogEntry) -> None:
        if self._matches(entry):
            self._terminal.append(self._format_html(entry))

    def _reload(self) -> None:
        self._terminal.clear()
        for entry in self.logger.entries:
            if self._matches(entry):
                self._terminal.append(self._format_html(entry))

    def _export_logs(self) -> None:
        path_str, _ = QFileDialog.getSaveFileName(
            self,
            "Export Research Logs",
            str(Path.home() / "virus_museum_logs.txt"),
            "Text Files (*.txt)",
        )
        if not path_str:
            return
        try:
            Path(path_str).write_text(self.logger.export_text(), encoding="utf-8")
            self.logger.info(f"Exported research log to {path_str}", source="LOGS")
        except OSError as exc:
            QMessageBox.warning(self, "Export Failed", f"Could not write log file:\n{exc}")
