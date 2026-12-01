"""
桌面宠物主窗口组件：
- 无边框异形透明窗口
- 逐帧动图加载与播放
- 鼠标点击与自由拖拽吸附
- 右键上下文菜单与快捷操作
"""
import random
from pathlib import Path
from PyQt5.QtWidgets import QWidget, QLabel, QMenu, QAction, QApplication
from PyQt5.QtCore import Qt, QPoint, QTimer
from PyQt5.QtGui import QPixmap, QMovie, QCursor

from src.config import ASSETS_DIR, PET_WIDTH, PET_HEIGHT, ANIMATION_FPS, REMINDER_MESSAGES
from src.bubble import SpeechBubble
from src.pet_state import PetStateMachine, PetMode


class PetWidget(QWidget):
    def __init__(self, state_machine: PetStateMachine, parent=None):
        super().__init__(parent)
        self.state_machine = state_machine
        self.drag_position = QPoint()
        self.is_dragging = False

        # 窗口标志：无边框、置顶、透明、工具栏不占位
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint |
            Qt.SubWindow
        )
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_NoSystemBackground, True)
        self.setFixedSize(PET_WIDTH, PET_HEIGHT)

        # 形象展示 Label
        self.image_label = QLabel(self)
        self.image_label.setGeometry(0, 0, PET_WIDTH, PET_HEIGHT)
        self.image_label.setScaledContents(True)

        # 语音气泡
        self.bubble = SpeechBubble()

        # 动画缓存
        self.movies = {}
        self._load_animations()

        # 绑定状态机信号
        self.state_machine.state_changed.connect(self.on_state_changed)
        self.state_machine.remind_signal.connect(self.on_remind_triggered)

        # 初始化显示默认待机
        self.set_animation("idle")

        # 将宠物放到屏幕右下角稍上方
        screen = QApplication.primaryScreen().geometry()
        init_x = screen.width() - PET_WIDTH - 60
        init_y = screen.height() - PET_HEIGHT - 120
        self.move(init_x, init_y)

    def _load_animations(self):
        """预加载 GIF 动画"""
        states = ["idle", "working", "resting", "reminding"]
        for st in states:
            gif_path = ASSETS_DIR / f"{st}.gif"
            if gif_path.exists():
                movie = QMovie(str(gif_path))
                self.movies[st] = movie

    def set_animation(self, state_name: str):
        if state_name in self.movies:
            movie = self.movies[state_name]
            self.image_label.setMovie(movie)
            movie.start()
        else:
            # 降级尝试加载第 0 帧 png
            png_path = ASSETS_DIR / f"{state_name}_0.png"
            if png_path.exists():
                self.image_label.setPixmap(QPixmap(str(png_path)))

    def on_state_changed(self, new_state: str, old_state: str):
        self.set_animation(new_state)
        # 切换状态时若是 resting 弹出呼噜声
        if new_state == "resting":
            self.bubble.show_message("呼噜噜...小熊猫睡着啦 (Zzz)", 4000, self.pos())
        elif new_state == "working" and old_state == "resting":
            self.bubble.show_message("主人回来啦！小熊猫也开始元气工作啦~", 4000, self.pos())

    def on_remind_triggered(self, message: str):
        # 挑选一条温馨提醒语
        msg = random.choice(REMINDER_MESSAGES)
        self.bubble.show_message(msg, 10000, self.pos())

    # --- 鼠标拖拽交互 ---
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.is_dragging = True
            self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
        elif event.button() == Qt.RightButton:
            self.show_context_menu(event.pos())

    def mouseMoveEvent(self, event):
        if self.is_dragging and (event.buttons() & Qt.LeftButton):
            new_pos = event.globalPos() - self.drag_position
            self.move(new_pos)
            if self.bubble.isVisible():
                self.bubble.move(new_pos.x() - (self.bubble.width() // 2) + 64, new_pos.y() - self.bubble.height() - 8)
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.is_dragging = False
            # 轻触小熊猫互动
            current_st = self.state_machine.current_state.value
            if current_st == "working":
                tips = ["加油敲键盘呀！", "小爪子飞快打字中...", "主人好专注呀！"]
                self.bubble.show_message(random.choice(tips), 2500, self.pos())
            elif current_st == "resting":
                self.bubble.show_message("小熊猫在深度睡眠充电中，嘘~", 2500, self.pos())
            elif current_st == "idle":
                self.bubble.show_message("摸摸毛茸茸大耳朵~", 2500, self.pos())
            event.accept()

    def show_context_menu(self, pos):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #ffffff;
                border: 1px solid #dcdcdc;
                border-radius: 8px;
                padding: 4px;
            }
            QMenu::item {
                padding: 6px 20px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #ffe5d0;
                color: #d44b29;
            }
        """)

        # 状态概览
        curr_work_min = self.state_machine.continuous_work_seconds // 60
        curr_work_sec = self.state_machine.continuous_work_seconds % 60
        status_action = QAction(f"当前模式: {self.state_machine.current_state.value} (工作 {curr_work_min}分{curr_work_sec}秒)", self)
        status_action.setEnabled(False)
        menu.addAction(status_action)
        menu.addSeparator()

        # 手动状态切换
        act_work = QAction("切换至: 工作模式", self)
        act_work.triggered.connect(lambda: self.state_machine.force_state("working"))
        menu.addAction(act_work)

        act_rest = QAction("切换至: 睡觉休息", self)
        act_rest.triggered.connect(lambda: self.state_machine.force_state("resting"))
        menu.addAction(act_rest)

        act_remind = QAction("测试: 休息提醒", self)
        act_remind.triggered.connect(lambda: self.state_machine.force_state("reminding"))
        menu.addAction(act_remind)

        act_reset = QAction("重置工作计时器", self)
        act_reset.triggered.connect(self.state_machine.reset_timer)
        menu.addAction(act_reset)

        menu.addSeparator()

        act_about = QAction("关于小熊猫...", self)
        act_about.triggered.connect(self.show_about)
        menu.addAction(act_about)

        act_exit = QAction("退出程序", self)
        act_exit.triggered.connect(QApplication.instance().quit)
        menu.addAction(act_exit)

        menu.exec_(self.mapToGlobal(pos))

    def show_about(self):
        msg = "🐾 Spirit Cub 桌面小熊猫助手\n• 智能感知键鼠活动\n• 连续工作45分钟温馨提醒休息\n• 陪伴您的每一次专注！"
        self.bubble.show_message(msg, 6000, self.pos())
