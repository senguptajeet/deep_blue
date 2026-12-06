"""
Floating right-edge Ocean Glass arrow tab that slides the DEEP BLUE sidebar
into view when clicked.
"""

from PySide6.QtCore import QPoint, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QGuiApplication, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QWidget

from ui.theme import DeepBluePalette as P


class EdgeSlideHandle(QWidget):
    """
    Minimalist vertical pill tab docked flush on the right edge of the primary screen.
    Clicking it emits expand_requested to slide the main sidebar open.
    """

    expand_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._hovered = False
        self._drag_start_y: int | None = None
        self._moved_during_press = False

        self.setFixedSize(28, 96)
        self.setWindowFlags(
            Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip("Slide out DEEP BLUE System Monitor (drag vertically to reposition)")

        self.dock_to_right_edge()

    def dock_to_right_edge(self, custom_y: int | None = None):
        """Positions the arrow handle flush against the right edge of the work area."""
        screen = QGuiApplication.primaryScreen()
        if not screen:
            return
        avail = screen.availableGeometry()
        x = avail.right() - self.width() + 1
        if custom_y is not None:
            y = max(avail.top() + 20, min(custom_y, avail.bottom() - self.height() - 20))
        else:
            y = avail.top() + (avail.height() - self.height()) // 2
        self.move(x, y)

    def enterEvent(self, event):
        self._hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.update()
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_start_y = int(event.globalPosition().y()) - self.y()
            self._moved_during_press = False
            event.accept()

    def mouseMoveEvent(self, event):
        if self._drag_start_y is not None and (event.buttons() & Qt.LeftButton):
            new_y = int(event.globalPosition().y()) - self._drag_start_y
            if abs(new_y - self.y()) > 3:
                self._moved_during_press = True
            self.dock_to_right_edge(custom_y=new_y)
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            was_drag = self._moved_during_press
            self._drag_start_y = None
            self._moved_during_press = False
            if not was_drag:
                self.expand_requested.emit()
            event.accept()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Extend slightly past the right edge so only the left corners are rounded
        rect = QRectF(1, 1, self.width() + 14, self.height() - 2)

        grad = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        if self._hovered:
            grad.setColorAt(0.0, QColor(16, 43, 61, 245))
            grad.setColorAt(1.0, QColor(24, 59, 77, 250))
            border_color = QColor(P.EMERALD)
            arrow_color = QColor(P.NEON_GREEN)
        else:
            grad.setColorAt(0.0, QColor(7, 21, 34, 232))
            grad.setColorAt(1.0, QColor(11, 30, 45, 238))
            border_color = QColor(P.GLASS_BORDER)
            arrow_color = QColor(P.EMERALD)

        painter.setBrush(grad)
        painter.setPen(QPen(border_color, 1.4))
        painter.drawRoundedRect(rect, 14, 14)

        # Draw crisp left-pointing chevron arrow (◀)
        cx = self.width() * 0.52
        cy = self.height() * 0.50
        arrow_pen = QPen(arrow_color, 2.4)
        arrow_pen.setCapStyle(Qt.RoundCap)
        arrow_pen.setJoinStyle(Qt.RoundJoin)
        painter.setPen(arrow_pen)

        painter.drawLine(QPoint(int(cx + 4), int(cy - 8)), QPoint(int(cx - 4), int(cy)))
        painter.drawLine(QPoint(int(cx - 4), int(cy)), QPoint(int(cx + 4), int(cy + 8)))