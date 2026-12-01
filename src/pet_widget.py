"""
桌面宠物主窗口：
- 无边框、置顶、透明背景
- 逐帧 GIF 动画播放
- 左键拖拽移动 / 点击互动，右键打开菜单
"""
import random

from PyQt5.QtCore import Qt, QPoint
from PyQt5.QtGui import QMovie, QPixmap
from PyQt5.QtWidgets import QAction, QApplication, QLabel, QMenu, QWidget

from src.bubble import SpeechBubble
from src.config import ASSETS_DIR, PET_WIDTH, REMINDER_MESSAGES
from src.pet_state import PetStateMachine

STATES = ("idle", "working", "resting", "reminding")

MENU_STYLE = """
    QMenu {
        background-color: #ffffff;
        border: 1px solid #dcdcdc;
        border-radius: 8px;
        padding: 4px;
    }
    QMenu::item { padding: 6px 20px; border-radius: 4px; }
    QMenu::item:selected { background-color: #ffe5d0; color: #d44b29; }
"""

# 点击小熊猫时按状态返回的互动气泡
CLICK_TIPS = {
    "working": ["加油敲键盘呀！", "小爪子飞快打字中...", "主人好专注呀！"],
    "resting": ["小熊猫在深度睡眠充电中，嘘~"],
    "idle": ["摸摸毛茸茸大耳朵~"],
}


class PetWidget(QWidget):
    def __init__(self, state_machine: PetStateMachine, parent=None):
        super().__init__(parent)
        self.state_machine = state_machine
        self._drag_offset = QPoint()
        self._dragging = False
        self._moved = False

        self.setWindowFlags(
            Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.SubWindow
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(PET_WIDTH, PET_WIDTH)

        self.image_label = QLabel(self)
        self.image_label.setGeometry(0, 0, PET_WIDTH, PET_WIDTH)
        self.image_label.setScaledContents(True)

        self.bubble = SpeechBubble()
        self._movies = {}
        self._load_animations()

        self.state_machine.state_changed.connect(self.on_state_changed)
        self.state_machine.remind_signal.connect(self.on_remind_triggered)

        self.set_animation("idle")
        self._move_to_default_position()

    # ---------- 动画 ----------
    def _load_animations(self):
        for state in STATES:
            gif_path = ASSETS_DIR / f"{state}.gif"
            if gif_path.exists():
                self._movies[state] = QMovie(str(gif_path))

    def set_animation(self, state_name: str):
        movie = self._movies.get(state_name)
        if movie:
            self.image_label.setMovie(movie)
            movie.start()
        else:
            fallback = ASSETS_DIR / f"{state_name}_0.png"
            if fallback.exists():
                self.image_label.setPixmap(QPixmap(str(fallback)))

    # ---------- 状态联动 ----------
    def on_state_changed(self, new_state: str, old_state: str):
        self.set_animation(new_state)
        if new_state == "resting":
            self._show_bubble("呼噜噜...小熊猫睡着啦 (Zzz)", 4000)
        elif new_state == "working" and old_state == "resting":
            self._show_bubble("主人回来啦！小熊猫也开始元气工作啦~", 4000)

    def on_remind_triggered(self, message: str):
        self._show_bubble(message or random.choice(REMINDER_MESSAGES), 10000)

    # ---------- 气泡与位置 ----------
    def _bubble_position(self) -> QPoint:
        x = self.x() + (PET_WIDTH - self.bubble.width()) // 2
        y = self.y() - self.bubble.height() - 8
        return QPoint(x, y)

    def _show_bubble(self, text: str, timeout_ms: int):
        self.bubble.show_message(text, timeout_ms)
        self.bubble.move(self._bubble_position())

    def _move_to_default_position(self):
        screen = QApplication.primaryScreen().geometry()
        self.move(screen.width() - PET_WIDTH - 60,
                  screen.height() - PET_WIDTH - 120)

    def moveEvent(self, event):
        # 拖动宠物时气泡跟随
        super().moveEvent(event)
        if self.bubble.isVisible():
            self.bubble.move(self._bubble_position())

    # ---------- 鼠标交互 ----------
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._dragging = True
            self._moved = False
            self._drag_offset = event.globalPos() - self.frameGeometry().topLeft()
        elif event.button() == Qt.RightButton:
            self._show_context_menu(event.pos())

    def mouseMoveEvent(self, event):
        if self._dragging and event.buttons() & Qt.LeftButton:
            self._moved = True
            self.move(event.globalPos() - self._drag_offset)

    def mouseReleaseEvent(self, event):
        if event.button() != Qt.LeftButton:
            return
        self._dragging = False
        # 原地点击才算互动，拖动结束不弹气泡
        tips = None if self._moved else CLICK_TIPS.get(
            self.state_machine.current_state.value)
        if tips:
            self._show_bubble(random.choice(tips), 2500)

    # ---------- 右键菜单 ----------
    def _show_context_menu(self, pos):
        menu = QMenu(self)
        menu.setStyleSheet(MENU_STYLE)

        worked = self.state_machine.continuous_work_seconds
        status = QAction(
            f"当前模式: {self.state_machine.current_state.value}"
            f" (已工作 {worked // 60}分{worked % 60}秒)", self)
        status.setEnabled(False)
        menu.addAction(status)
        menu.addSeparator()

        for text, state in (("切换至: 工作模式", "working"),
                            ("切换至: 睡觉休息", "resting"),
                            ("测试: 休息提醒", "reminding")):
            act = QAction(text, self)
            act.triggered.connect(
                lambda _=False, s=state: self.state_machine.force_state(s))
            menu.addAction(act)

        act_reset = QAction("重置工作计时器", self)
        act_reset.triggered.connect(self.state_machine.reset_timer)
        menu.addAction(act_reset)
        menu.addSeparator()

        act_exit = QAction("退出程序", self)
        act_exit.triggered.connect(QApplication.instance().quit)
        menu.addAction(act_exit)

        menu.exec_(self.mapToGlobal(pos))