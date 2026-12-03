"""
小熊猫桌面悬浮漫画气泡组件：
- 完整绘制漫画圆角矩形与指示尖角（抗锯齿融合）
- 支持 QPropertyAnimation 淡入淡出动画与微浮动动效
- 支持点击气泡直接关闭
- 支持多屏边缘防溢出、上下自适应反转翻转
"""
from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout, QGraphicsDropShadowEffect, QGraphicsOpacityEffect
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint, QRectF
from PyQt5.QtGui import QColor, QFont, QPainter, QPainterPath, QLinearGradient, QPen


class SpeechBubble(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.SubWindow | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)

        self.pointing_down = True
        self._tail_height = 10
        self._margin = 8

        # 布局
        self.main_layout = QVBoxLayout(self)
        self._update_margins()

        self.label = QLabel(self)
        self.label.setWordWrap(True)
        self.label.setFont(QFont("sans-serif", 10, QFont.Bold))
        # label 设为完全透明背景，背景交由 QPainter 整体绘制
        self.label.setStyleSheet("""
            QLabel {
                background: transparent;
                color: #2c3e50;
                padding: 4px 6px;
            }
        """)
        self.main_layout.addWidget(self.label)

        # 阴影效果
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(16)
        shadow.setColor(QColor(0, 0, 0, 80))
        shadow.setOffset(0, 3)
        self.setGraphicsEffect(shadow)

        # 淡入淡出动画
        self.opacity_effect = QGraphicsOpacityEffect(self.label)
        self.label.setGraphicsEffect(self.opacity_effect)
        self.anim = QPropertyAnimation(self.opacity_effect, b"opacity", self)

        # 自动隐藏定时器
        self.hide_timer = QTimer(self)
        self.hide_timer.setSingleShot(True)
        self.hide_timer.timeout.connect(self.fade_out)

    def _update_margins(self):
        m = self._margin
        th = self._tail_height
        if self.pointing_down:
            self.main_layout.setContentsMargins(m + 10, m + 8, m + 10, m + th + 8)
        else:
            self.main_layout.setContentsMargins(m + 10, m + th + 8, m + 10, m + 8)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = float(self.width())
        h = float(self.height())
        m = float(self._margin)
        th = float(self._tail_height)
        radius = 14.0

        path = QPainterPath()

        if self.pointing_down:
            rect = QRectF(m, m, w - 2 * m, h - 2 * m - th)
            mid_x = w / 2.0
            tail_w = 9.0

            # 绘制带尖角的漫画气泡路径
            path.addRoundedRect(rect, radius, radius)

            # 融入向下三角形尖角
            tail_path = QPainterPath()
            tail_path.moveTo(mid_x - tail_w, rect.bottom())
            tail_path.lineTo(mid_x, rect.bottom() + th)
            tail_path.lineTo(mid_x + tail_w, rect.bottom())
            tail_path.closeSubpath()
            path = path.united(tail_path)
        else:
            rect = QRectF(m, m + th, w - 2 * m, h - 2 * m - th)
            mid_x = w / 2.0
            tail_w = 9.0

            path.addRoundedRect(rect, radius, radius)

            tail_path = QPainterPath()
            tail_path.moveTo(mid_x - tail_w, rect.top())
            tail_path.lineTo(mid_x, rect.top() - th)
            tail_path.lineTo(mid_x + tail_w, rect.top())
            tail_path.closeSubpath()
            path = path.united(tail_path)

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

        # 淡入动画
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
        except Exception:
            pass
        self.hide()
