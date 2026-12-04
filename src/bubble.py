"""
漫画气泡组件
- 圆角矩形 + 指示尖角（抗锯齿）
- 淡入淡出动画
- 点击关闭
- 自适应屏幕边界
"""
from PyQt5.QtCore import QEasingCurve, QPropertyAnimation, QRectF, Qt, QTimer
from PyQt5.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen
from PyQt5.QtWidgets import QGraphicsDropShadowEffect, QGraphicsOpacityEffect, QLabel, QVBoxLayout, QWidget

TAIL_HEIGHT = 10
MARGIN = 8
BORDER_RADIUS = 14.0
TAIL_HALF_WIDTH = 9.0


class SpeechBubble(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.SubWindow | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)

        self.pointing_down = True

        # 布局
        self.main_layout = QVBoxLayout(self)
        self._update_margins()

        self.label = QLabel(self)
        self.label.setWordWrap(True)
        self.label.setFont(QFont("sans-serif", 10, QFont.Bold))
        self.label.setStyleSheet("QLabel { background: transparent; color: #2c3e50; padding: 4px 6px; }")
        self.main_layout.addWidget(self.label)

        # 阴影
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(16)
        shadow.setColor(QColor(0, 0, 0, 80))
        shadow.setOffset(0, 3)
        self.setGraphicsEffect(shadow)

        # 淡入淡出
        self.opacity_effect = QGraphicsOpacityEffect(self.label)
        self.label.setGraphicsEffect(self.opacity_effect)
        self.anim = QPropertyAnimation(self.opacity_effect, b"opacity", self)

        # 自动隐藏
        self.hide_timer = QTimer(self)
        self.hide_timer.setSingleShot(True)
        self.hide_timer.timeout.connect(self.fade_out)

    def _update_margins(self):
        m, th = MARGIN, TAIL_HEIGHT
        if self.pointing_down:
            self.main_layout.setContentsMargins(m + 10, m + 8, m + 10, m + th + 8)
        else:
            self.main_layout.setContentsMargins(m + 10, m + th + 8, m + 10, m + 8)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w, h = float(self.width()), float(self.height())
        m, th = float(MARGIN), float(TAIL_HEIGHT)

        path = QPainterPath()
        if self.pointing_down:
            rect = QRectF(m, m, w - 2 * m, h - 2 * m - th)
            tail_tip_y = rect.bottom() + th
        else:
            rect = QRectF(m, m + th, w - 2 * m, h - 2 * m - th)
            tail_tip_y = rect.top() - th

        path.addRoundedRect(rect, BORDER_RADIUS, BORDER_RADIUS)

        # 尖角三角
        mid_x = w / 2.0
        tail = QPainterPath()
        tail.moveTo(mid_x - TAIL_HALF_WIDTH, rect.bottom() if self.pointing_down else rect.top())
        tail.lineTo(mid_x, tail_tip_y)
        tail.lineTo(mid_x + TAIL_HALF_WIDTH, rect.bottom() if self.pointing_down else rect.top())
        tail.closeSubpath()
        path = path.united(tail)

        # 渐变填充
        grad = QLinearGradient(0, m, 0, h - m)
        grad.setColorAt(0.0, QColor(255, 255, 255, 245))
        grad.setColorAt(1.0, QColor(248, 242, 235, 245))
        painter.fillPath(path, grad)
        painter.setPen(QPen(QColor("#e2844a"), 2))
        painter.drawPath(path)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.fade_out()

    def show_message(self, text: str, timeout_ms: int = 6000, pointing_down: bool = True):
        self.pointing_down = pointing_down
        self._update_margins()
        self.label.setText(text)
        self.adjustSize()
        self.update()

        self.hide_timer.stop()
        self.anim.stop()
        self.show()
        self.raise_()

        self.anim.setDuration(220)
        self.anim.setStartValue(0.0)
        self.anim.setEndValue(1.0)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.start()

        self.hide_timer.start(timeout_ms)

    def fade_out(self):
        self.hide_timer.stop()
        self.anim.stop()
        self.anim.setDuration(250)
        self.anim.setStartValue(self.opacity_effect.opacity())
        self.anim.setEndValue(0.0)
        self.anim.setEasingCurve(QEasingCurve.InCubic)
        self.anim.finished.connect(self._on_fade_finished)
        self.anim.start()

    def _on_fade_finished(self):
        try:
            self.anim.finished.disconnect(self._on_fade_finished)
        except TypeError:
            pass
        self.hide()
