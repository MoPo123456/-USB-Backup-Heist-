from __future__ import annotations

import base64
from pathlib import Path

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QTimer, Signal, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QApplication, QGraphicsOpacityEffect, QLabel, QVBoxLayout, QWidget


class WelcomeSplash(QWidget):
    completed = Signal()

    def __init__(self):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setFixedSize(520, 360)
        self.setStyleSheet("background:#080d09; color:#eff8f0; border:1px solid #29402e;")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(36, 30, 36, 30)
        layout.setSpacing(12)

        logo = QLabel()
        logo.setAlignment(Qt.AlignCenter)
        logo_path = Path(__file__).parent / "assets" / "nodercode_logo.webp.b64"
        if logo_path.exists():
            pixmap = QPixmap()
            pixmap.loadFromData(base64.b64decode(logo_path.read_text(encoding="ascii").strip()))
            logo.setPixmap(pixmap.scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        layout.addWidget(logo, 1)

        title = QLabel("USB BACKUP HEIST")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color:#a4ff65; font-size:25px; font-weight:800; letter-spacing:2px;")
        layout.addWidget(title)

        tagline = QLabel("Powered by NoderCode")
        tagline.setAlignment(Qt.AlignCenter)
        tagline.setStyleSheet("color:#c5d4c8; font-size:13px;")
        layout.addWidget(tagline)

        status = QLabel("PREPARANDO EL RESPALDO SEGURO…")
        status.setAlignment(Qt.AlignCenter)
        status.setStyleSheet("color:#718477; font-size:10px; letter-spacing:1px;")
        layout.addWidget(status)

        self.opacity = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity)
        self.animation = QPropertyAnimation(self.opacity, b"opacity", self)
        self.animation.setEasingCurve(QEasingCurve.InOutCubic)
        self.animation.finished.connect(self._animation_finished)
        self._phase = "in"

    def showEvent(self, event):
        super().showEvent(event)
        screen = QApplication.primaryScreen()
        if screen:
            self.move(screen.availableGeometry().center() - self.rect().center())
        self.opacity.setOpacity(0.0)
        self._animate(0.0, 1.0, 450)

    def _animate(self, start, end, duration):
        self.animation.stop()
        self.animation.setDuration(duration)
        self.animation.setStartValue(start)
        self.animation.setEndValue(end)
        self.animation.start()

    def _animation_finished(self):
        if self._phase == "in":
            self._phase = "hold"
            QTimer.singleShot(1050, self._begin_fade_out)
        elif self._phase == "out":
            self.completed.emit()

    def _begin_fade_out(self):
        self._phase = "out"
        self._animate(1.0, 0.0, 350)
