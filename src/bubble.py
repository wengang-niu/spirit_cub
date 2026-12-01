"""
小熊猫桌面悬浮气泡组件
用于弹出提醒语、鼓励语、状态展示
"""
from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout, QGraphicsDropShadowEffect
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QColor, QFont


class SpeechBubble(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.SubWindow | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)

        self.label = QLabel(self)
        self.label.setWordWrap(True)
        self.label.setFont(QFont("sans-serif", 10, QFont.Bold))
        self.label.setStyleSheet("""
            QLabel {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #ffffff, stop:1 #f4f6f9);
                color: #2c3e50;
                border: 2px solid #e2844a;
                border-radius: 12px;
                padding: 8px 12px;
            }
        """)
        layout.addWidget(self.label)

        # 阴影效果
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(12)
        shadow.setColor(QColor(0, 0, 0, 60))
        shadow.setOffset(0, 3)
        self.label.setGraphicsEffect(shadow)

        self.hide_timer = QTimer(self)
        self.hide_timer.setSingleShot(True)
        self.hide_timer.timeout.connect(self.hide)

    def show_message(self, text: str, timeout_ms: int = 6000, target_pos=None):
        self.label.setText(text)
        self.adjustSize()
        if target_pos:
            self.move(target_pos.x() - (self.width() // 2) + 64, target_pos.y() - self.height() - 8)
        self.show()
        self.raise_()
        self.hide_timer.start(timeout_ms)
