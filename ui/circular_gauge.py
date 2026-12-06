"""
Custom QPainter circular progress gauge with smooth QPropertyAnimation interpolation.
"""

from PySide6.QtCore import Property, QEasingCurve, QPropertyAnimation, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QWidget

from config import GAUGE_ANIMATION_DURATION_MS
from ui.theme import DeepBluePalette as P


class CircularGauge(QWidget):
    """
    Animated radial gauge displaying a percentage value inside a glowing
    emerald/aqua arc track.
    """

    def __init__(
        self,
        parent=None,
        diameter: int = 104,
        stroke_width: int = 9,
        accent_start: str = P.EMERALD,
        accent_end: str = P.NEON_GREEN,
        subtitle: str = "LOAD",
    ):
        super().__init__(parent)
        self._diameter = diameter
        self._stroke_width = stroke_width
        self._accent_start = QColor(accent_start)
        self._accent_end = QColor(accent_end)
        self._subtitle = subtitle

        self._value = 0.0
        self._animations_enabled = True

        self.setFixedSize(diameter, diameter)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self._anim = QPropertyAnimation(self, b"animatedValue", self)
        self._anim.setDuration(GAUGE_ANIMATION_DURATION_MS)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)

    def get_animated_value(self) -> float:
        return self._value

    def set_animated_value(self, val: float):
        self._value = max(0.0, min(100.0, float(val)))
        self.update()

    animatedValue = Property(float, get_animated_value, set_animated_value)

    def set_animations_enabled(self, enabled: bool):
        self._animations_enabled = enabled

    def set_value(self, target_percent: float):
        """Smoothly animates the gauge arc to the new percentage."""
        clamped = max(0.0, min(100.0, float(target_percent)))
        if not self._animations_enabled or abs(clamped - self._value) < 0.2:
            self._anim.stop()
            self.set_animated_value(clamped)
            return

        self._anim.stop()
        self._anim.setStartValue(self._value)
        self._anim.setEndValue(clamped)
        self._anim.start()

    def _resolve_arc_colors(self):
        """Shifts arc color to Amber/Coral Red under high load per designlg.md 2.2."""
        if self._value >= 90.0:
            return QColor(P.AMBER), QColor(P.CORAL_RED)
        if self._value >= 78.0:
            return QColor(P.EMERALD), QColor(P.AMBER)
        return self._accent_start, self._accent_end

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        margin = self._stroke_width / 2.0 + 4.0
        arc_rect = QRectF(
            margin,
            margin,
            self._diameter - 2 * margin,
            self._diameter - 2 * margin,
        )

        # 1. Background circular track
        track_pen = QPen(P.GAUGE_TRACK, self._stroke_width)
        track_pen.setCapStyle(Qt.RoundCap)
        painter.setPen(track_pen)
        painter.drawArc(arc_rect, 0, 360 * 16)

        # 2. Active progress arc (starts at 12 o'clock = 90 deg, sweeps clockwise)
        if self._value > 0.1:
            c_start, c_end = self._resolve_arc_colors()
            grad = QLinearGradient(arc_rect.topLeft(), arc_rect.bottomRight())
            grad.setColorAt(0.0, c_start)
            grad.setColorAt(1.0, c_end)

            arc_pen = QPen(grad, self._stroke_width)
            arc_pen.setCapStyle(Qt.RoundCap)
            painter.setPen(arc_pen)

            span_angle = int(-((self._value / 100.0) * 360.0) * 16)
            painter.drawArc(arc_rect, 90 * 16, span_angle)

        # 3. Center percentage text
        painter.setPen(QColor(P.ICE_WHITE))
        pct_font = QFont("Segoe UI", 16, QFont.Bold)
        painter.setFont(pct_font)
        pct_rect = QRectF(0, self._diameter * 0.27, self._diameter, self._diameter * 0.32)
        painter.drawText(pct_rect, Qt.AlignCenter, f"{int(round(self._value))}%")

        # 4. Subtitle label beneath percentage
        painter.setPen(QColor(P.MIST_GREY))
        sub_font = QFont("Segoe UI", 7, QFont.DemiBold)
        sub_font.setLetterSpacing(QFont.AbsoluteSpacing, 1.2)
        painter.setFont(sub_font)
        sub_rect = QRectF(0, self._diameter * 0.57, self._diameter, self._diameter * 0.20)
        painter.drawText(sub_rect, Qt.AlignCenter, self._subtitle)