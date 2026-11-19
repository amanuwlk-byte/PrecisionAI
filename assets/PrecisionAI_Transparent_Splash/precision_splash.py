"""Precision AI — frameless transparent splash components.

This module is independent of the existing application entry point. It uses the
installed Qt binding (PySide6, PyQt6, or PyQt5) and the original supplied brain
artwork with its white matte removed. It does not play the old MOV file.

Usage in an EXISTING Qt application's startup path:

    splash = PrecisionSplash(mode="startup")
    splash.show()
    splash.set_progress(25)  # call after real initialization milestones
    splash.set_progress(100)
    splash.close()          # show the main launcher after initialization

A QApplication must exist before creating a PrecisionSplash widget.
"""
from __future__ import annotations

import math
import time
from pathlib import Path

try:
    from PySide6.QtCore import Qt, QTimer, QRectF
    from PySide6.QtGui import QFont, QPainter, QPixmap, QColor
    from PySide6.QtWidgets import QWidget, QApplication
    QT_BINDING = "PySide6"
except ImportError:
    try:
        from PyQt6.QtCore import Qt, QTimer, QRectF
        from PyQt6.QtGui import QFont, QPainter, QPixmap, QColor
        from PyQt6.QtWidgets import QWidget, QApplication
        QT_BINDING = "PyQt6"
    except ImportError:
        from PyQt5.QtCore import Qt, QTimer, QRectF
        from PyQt5.QtGui import QFont, QPainter, QPixmap, QColor
        from PyQt5.QtWidgets import QWidget, QApplication
        QT_BINDING = "PyQt5"


def _enum(container, group, name):
    """Get Qt enum values on Qt5 and Qt6 without a specific version dependency."""
    parent = getattr(container, group, container)
    return getattr(parent, name)


ALIGN_CENTER = _enum(Qt, "AlignmentFlag", "AlignCenter")
ANTIALIAS = _enum(QPainter, "RenderHint", "Antialiasing")
SMOOTH_PIXMAP = _enum(QPainter, "RenderHint", "SmoothPixmapTransform")


class PrecisionSplash(QWidget):
    """Transparent startup or goodbye animation. All elements are independent.

    mode='startup': brain, wordmark and real progress value. No progress bar.
    mode='goodbye': brain, wordmark and thank-you message.

    This widget never simulates loading in production; call set_progress()
    when your actual startup tasks complete. The preview script does simulate
    progress solely to demonstrate the appearance.
    """

    def __init__(self, mode: str = "startup", parent=None):
        if mode not in {"startup", "goodbye"}:
            raise ValueError("mode must be 'startup' or 'goodbye'")
        super().__init__(parent)
        self.mode = mode
        self._progress = 0
        self._started = time.monotonic()
        self._timer = QTimer(self)
        self._timer.setInterval(33)
        self._timer.timeout.connect(self.update)
        self._logo = QPixmap(str(Path(__file__).resolve().parent / "assets" / "precision_brain_transparent.png"))
        if self._logo.isNull():
            raise FileNotFoundError("Missing assets/precision_brain_transparent.png")

        flags = (_enum(Qt, "WindowType", "FramelessWindowHint") |
                 _enum(Qt, "WindowType", "Tool") |
                 _enum(Qt, "WindowType", "WindowStaysOnTopHint"))
        self.setWindowFlags(flags)
        self.setAttribute(_enum(Qt, "WidgetAttribute", "WA_TranslucentBackground"), True)
        self.setAttribute(_enum(Qt, "WidgetAttribute", "WA_NoSystemBackground"), True)
        self.setAutoFillBackground(False)
        self.setFixedSize(460, 320)  # Transparent canvas, NOT a visible rectangle.
        self._center_on_screen()

    def _center_on_screen(self):
        screen = QApplication.primaryScreen()
        if screen is not None:
            geometry = screen.availableGeometry()
            self.move(geometry.center().x() - self.width() // 2,
                      geometry.center().y() - self.height() // 2)

    def showEvent(self, event):
        self._started = time.monotonic()
        self._timer.start()
        super().showEvent(event)

    def hideEvent(self, event):
        self._timer.stop()
        super().hideEvent(event)

    def set_progress(self, value: int | float):
        """Update the independent percentage label (0–100)."""
        self._progress = max(0, min(100, int(value)))
        self.update()

    @staticmethod
    def _font(size, *, bold=False, spacing=0):
        font = QFont("Segoe UI", size)
        font.setBold(bold)
        if spacing:
            font.setLetterSpacing(_enum(QFont, "SpacingType", "AbsoluteSpacing"), spacing)
        return font

    @staticmethod
    def _draw_centered_text(painter, rect, message, font, color, shadow=True):
        painter.setFont(font)
        if shadow:
            # A thin text-only outline keeps white lettering readable over
            # bright desktops, without introducing a solid background box.
            painter.setPen(QColor(0, 0, 0, 180))
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                painter.drawText(rect.translated(dx, dy), ALIGN_CENTER, message)
        painter.setPen(color)
        painter.drawText(rect, ALIGN_CENTER, message)

    def paintEvent(self, event):
        elapsed = time.monotonic() - self._started
        painter = QPainter(self)
        painter.setRenderHint(ANTIALIAS, True)
        painter.setRenderHint(SMOOTH_PIXMAP, True)
        # No fillRect: the window and every unused pixel remain transparent.

        # Short intro is for startup only. No videos, sound, or black backdrop.
        if self.mode == "startup" and elapsed < 0.72:
            alpha = min(1.0, elapsed / 0.24)
            painter.setOpacity(alpha)
            self._draw_centered_text(
                painter, QRectF(0, 118, self.width(), 80),
                "WELCOME TO PRECISION AI",
                self._font(19, bold=True, spacing=2.2), QColor(255, 255, 255),
            )
            painter.end()
            return

        entrance = (elapsed - 0.72) if self.mode == "startup" else elapsed
        fade = min(1.0, max(0.0, entrance / 0.30))
        # Very subtle pulse: only opacity changes, not logo shape or color.
        pulse = 0.91 + 0.09 * math.sin(elapsed * math.tau / 1.35)
        painter.setOpacity(fade * pulse)
        size = 148
        painter.drawPixmap(
            QRectF((self.width() - size) / 2, 32, size, size),
            self._logo,
            QRectF(self._logo.rect()),
        )

        painter.setOpacity(fade)
        self._draw_centered_text(
            painter, QRectF(0, 190, self.width(), 38),
            "PRECISION AI",
            self._font(20, bold=True, spacing=3.4), QColor(255, 255, 255),
        )
        if self.mode == "startup":
            self._draw_centered_text(
                painter, QRectF(0, 238, self.width(), 26),
                f"{self._progress}%",
                self._font(12), QColor(200, 213, 222),
            )
        else:
            self._draw_centered_text(
                painter, QRectF(0, 237, self.width(), 30),
                "Thank you for using our software!",
                self._font(11), QColor(215, 222, 230),
            )
        painter.end()
