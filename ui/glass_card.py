"""
Liquid Glass translucent card container with subtle top specular highlight
and gentle hover state.
"""

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QFrame, QVBoxLayout

from config import CARD_CORNER_RADIUS
from ui.theme import DeepBluePalette as P


class GlassCard(QFrame):
    """Translucent Ocean Glass card surface."""

    def __init__(self, parent=None, padding_h: int = 14, padding_v: int = 12):
        super().__init__(parent)
        self._hovered = False
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.card_layout = QVBoxLayout(self)
        self.card_layout.setContentsMargins(padding_h, padding_v, padding_h, padding_v)
        self.card_layout.setSpacing(6)

    def enterEvent(self, event):
        self._hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.update()
        super().leaveEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        rect = self.rect().adjusted(1, 1, -1, -1)

        # Base translucent glass fill
        fill_color = P.CARD_HOVER_FILL if self._hovered else P.CARD_FILL
        painter.setBrush(fill_color)
        border_color = QColor(0, 223, 165, 85) if self._hovered else P.CARD_BORDER
        painter.setPen(QPen(border_color, 1.0))
        painter.drawRoundedRect(rect, CARD_CORNER_RADIUS, CARD_CORNER_RADIUS)

        # Subtle top inner highlight to simulate liquid glass edge refraction
        highlight_grad = QLinearGradient(rect.left(), rect.top(), rect.left(), rect.top() + 22)
        highlight_grad.setColorAt(0.0, P.CARD_TOP_HIGHLIGHT)
        highlight_grad.setColorAt(1.0, QColor(234, 247, 247, 0))
        painter.setBrush(highlight_grad)
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(
            rect.adjusted(1, 1, -1, -rect.height() + 24),
            CARD_CORNER_RADIUS - 1,
            CARD_CORNER_RADIUS - 1,
        )