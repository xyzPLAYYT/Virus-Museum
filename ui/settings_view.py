"""Settings panel for audio controls, performance targets, and progress reset."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from core.logger import ResearchLogger
from core.settings import SettingsManager
from core.sound_engine import SoundEngine


class SettingsView(QWidget):
    """User preferences page with master volume, mute, FPS, and accessibility."""

    stats_reset = Signal()

    def __init__(
        self,
        settings_manager: SettingsManager,
        sound_engine: SoundEngine,
        logger: ResearchLogger,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.sm = settings_manager
        self.sound = sound_engine
        self.logger = logger

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 22, 28, 22)
        root.setSpacing(16)

        title = QLabel("Laboratory Settings")
        title.setFont(QFont("Consolas", 19, QFont.Weight.Bold))
        title.setStyleSheet("color: #00ff88;")
        sub = QLabel("Configure optional sound effects, animation speed, and visual comfort.")
        sub.setStyleSheet("color: #8ba3b0; font-size: 12px;")
        root.addWidget(title)
        root.addWidget(sub)

        # Audio card
        audio = QFrame()
        audio.setProperty("class", "panel")
        av = QVBoxLayout(audio)
        av.setContentsMargins(20, 18, 20, 18)
        av.setSpacing(12)
        a_hdr = QLabel("AUDIO & SOUND EFFECTS")
        a_hdr.setStyleSheet("color: #00ff88; font-size: 12px; font-weight: bold;")
        av.addWidget(a_hdr)

        self._sound_chk = QCheckBox("Enable optional sound effects (never plays on launch)")
        self._sound_chk.setChecked(self.sm.settings.sound_enabled)
        self._sound_chk.toggled.connect(self._save_audio)
        av.addWidget(self._sound_chk)

        vol_row = QHBoxLayout()
        vol_lbl = QLabel("Master Volume:")
        vol_lbl.setFixedWidth(130)
        self._vol_slider = QSlider(Qt.Orientation.Horizontal)
        self._vol_slider.setRange(0, 100)
        self._vol_slider.setValue(int(self.sm.settings.master_volume * 100))
        self._vol_slider.valueChanged.connect(self._on_vol_change)
        self._vol_val = QLabel(f"{int(self.sm.settings.master_volume * 100)}%")
        self._vol_val.setFixedWidth(48)
        self._vol_val.setStyleSheet("color: #00ff88;")

        self._mute_btn = QPushButton()
        self._mute_btn.setProperty("class", "warnBtn")
        self._mute_btn.setFixedWidth(110)
        self._mute_btn.clicked.connect(self._toggle_mute)
        self._refresh_mute_btn()

        vol_row.addWidget(vol_lbl)
        vol_row.addWidget(self._vol_slider, 1)
        vol_row.addWidget(self._vol_val)
        vol_row.addWidget(self._mute_btn)
        av.addLayout(vol_row)

        # Sound preview buttons
        test_row = QHBoxLayout()
        test_lbl = QLabel("Preview SFX:")
        test_lbl.setFixedWidth(130)
        test_lbl.setStyleSheet("color: #8ba3b0;")
        test_row.addWidget(test_lbl)
        for label, key in [
            ("BEEP", "error_beep"),
            ("GLITCH", "glitch"),
            ("ALARM", "warning_alarm"),
            ("STATIC", "digital_static"),
        ]:
            b = QPushButton(label)
            b.setProperty("class", "primaryBtn")
            b.clicked.connect(lambda checked=False, k=key: self.sound.play(k))
            test_row.addWidget(b)
        test_row.addStretch(1)
        av.addLayout(test_row)
        root.addWidget(audio)

        # Performance & visual card
        perf = QFrame()
        perf.setProperty("class", "panel")
        pv = QVBoxLayout(perf)
        pv.setContentsMargins(20, 18, 20, 18)
        pv.setSpacing(12)
        p_hdr = QLabel("SIMULATION ENGINE & COMFORT")
        p_hdr.setStyleSheet("color: #00ff88; font-size: 12px; font-weight: bold;")
        pv.addWidget(p_hdr)

        fps_row = QHBoxLayout()
        fps_lbl = QLabel("Target Frame Rate:")
        fps_lbl.setFixedWidth(150)
        self._fps_combo = QComboBox()
        self._fps_combo.addItems(["30 FPS", "45 FPS", "60 FPS"])
        cur_fps = self.sm.settings.target_fps
        self._fps_combo.setCurrentIndex(0 if cur_fps <= 30 else (1 if cur_fps <= 45 else 2))
        self._fps_combo.currentIndexChanged.connect(self._save_perf)
        fps_row.addWidget(fps_lbl)
        fps_row.addWidget(self._fps_combo)
        fps_row.addStretch(1)
        pv.addLayout(fps_row)

        spd_row = QHBoxLayout()
        spd_lbl = QLabel("Default Speed:")
        spd_lbl.setFixedWidth(150)
        self._spd_slider = QSlider(Qt.Orientation.Horizontal)
        self._spd_slider.setRange(25, 300)
        self._spd_slider.setValue(int(self.sm.settings.default_speed * 100))
        self._spd_slider.valueChanged.connect(self._save_perf)
        self._spd_val = QLabel(f"{self.sm.settings.default_speed:.2f}x")
        self._spd_val.setStyleSheet("color: #00ff88;")
        spd_row.addWidget(spd_lbl)
        spd_row.addWidget(self._spd_slider, 1)
        spd_row.addWidget(self._spd_val)
        pv.addLayout(spd_row)

        self._flicker_chk = QCheckBox("Reduce rapid flashing and intense UI shake")
        self._flicker_chk.setChecked(self.sm.settings.reduce_flicker)
        self._flicker_chk.toggled.connect(self._save_perf)
        pv.addWidget(self._flicker_chk)
        root.addWidget(perf)

        # Data card
        data = QFrame()
        data.setProperty("class", "panel")
        dv = QHBoxLayout(data)
        dv.setContentsMargins(20, 16, 20, 16)
        dl = QLabel("Reset discovered viruses and completed simulation counters.")
        dl.setStyleSheet("color: #9bb1bd; font-size: 12px;")
        reset_btn = QPushButton("RESET STATS")
        reset_btn.setProperty("class", "dangerBtn")
        reset_btn.clicked.connect(self._reset_stats)
        dv.addWidget(dl, 1)
        dv.addWidget(reset_btn)
        root.addWidget(data)
        root.addStretch(1)

    def _on_vol_change(self, val: int) -> None:
        self._vol_val.setText(f"{val}%")
        self.sm.settings.master_volume = val / 100.0
        self.sm.save()
        self.sound.apply_settings()

    def _toggle_mute(self) -> None:
        self.sm.settings.muted = not self.sm.settings.muted
        self.sm.save()
        self.sound.apply_settings()
        self._refresh_mute_btn()

    def _refresh_mute_btn(self) -> None:
        self._mute_btn.setText("UNMUTE" if self.sm.settings.muted else "MUTE")

    def _save_audio(self) -> None:
        self.sm.settings.sound_enabled = self._sound_chk.isChecked()
        self.sm.save()
        self.sound.apply_settings()

    def _save_perf(self) -> None:
        fps_map = {0: 30, 1: 45, 2: 60}
        self.sm.settings.target_fps = fps_map.get(self._fps_combo.currentIndex(), 60)
        speed = self._spd_slider.value() / 100.0
        self.sm.settings.default_speed = speed
        self._spd_val.setText(f"{speed:.2f}x")
        self.sm.settings.reduce_flicker = self._flicker_chk.isChecked()
        self.sm.save()

    def _reset_stats(self) -> None:
        reply = QMessageBox.question(
            self,
            "Reset Museum Statistics",
            "Clear your discovered virus list and completion counter?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.sm.settings.reset_stats()
            self.sm.save()
            self.logger.system("Museum progress statistics reset by user.", source="SETTINGS")
            self.stats_reset.emit()
