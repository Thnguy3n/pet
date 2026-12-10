from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QLabel

from .config import BUBBLE_MS, WINDOW_FLAGS


class Bubble(QLabel):
    """Speech bubble that floats above the pet."""

    def __init__(self):
        super().__init__()
        self.setWindowFlags(WINDOW_FLAGS)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setStyleSheet("background: white; color: black; border: 1px solid #888;"
                           "border-radius: 8px; padding: 6px;")
        self.hide_timer = QTimer(self, singleShot=True, timeout=self.hide)

    def say(self, text, anchor, ms=BUBBLE_MS):
        self.setText(text)
        self.adjustSize()
        self.follow(anchor)
        self.show()
        self.hide_timer.start(ms)

    def follow(self, anchor):
        """Sit above the anchor window, or below it when there's no room at the top of the screen."""
        g = anchor.geometry()
        y = g.top() - self.height() - 4
        if y < anchor.screen().availableGeometry().top():
            y = g.bottom() + 4
        self.move(g.center().x() - self.width() // 2, y)
