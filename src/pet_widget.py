"""
桌面宠物主窗口（跨平台）
- 无边框、置顶、透明通道
- 逐帧 GIF 动画播放
- 左键拖拽 + 屏幕边缘磁力吸附
- 点击互动（petted 动效 + 趣味气泡）
- 右键菜单：状态切换、偏好设置
"""
import random
from typing import Optional, Tuple

from PyQt5.QtCore import Qt, QPoint, QTimer, pyqtSignal
from PyQt5.QtGui import QMovie, QPixmap
from PyQt5.QtWidgets import QAction, QApplication, QLabel, QMenu, QWidget, QInputDialog

from src.bubble import SpeechBubble
from src.config import config, ASSETS_DIR
from src.pet_state import PetStateMachine, PetMode

# 与 asset_generator.py 输出的 GIF 文件名对应
ANIMATION_STATES = ("idle", "working", "resting", "reminding", "petted")

MENU_STYLE = """
    QMenu {
        background-color: #ffffff;
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 6px;
    }
    QMenu::item {
        padding: 7px 22px;
        border-radius: 6px;
        font-family: sans-serif;
        font-size: 13px;
        color: #333333;
    }
    QMenu::item:selected {
        background-color: #ffe8d6;
        color: #d44b29;
    }
    QMenu::separator {
        height: 1px;
        background: #eeeeee;
        margin: 4px 8px;
    }
"""

CLICK_TIPS = {
    "working": ["加油敲键盘呀！", "小爪子飞快打字中...", "主人好专注呀！", "一起写出无 bug 代码！"],
    "resting": ["小熊猫在深度睡眠充电中，嘘~", "呼噜噜...zzz", "小爪子还在做打字梦呢"],
    "idle": ["摸摸毛茸茸大耳朵~", "摇了摇蓬松大尾巴~", "主人今天心情好吗？"],
    "reminding": ["该活动活动啦！快喝水！", "站起来远眺放松一下吧~"],
    "petted": ["嘿嘿，好舒服呀~", "最喜欢主人的摸摸啦 (ฅ´ω`ฅ)", "开心得耳朵直抖~"],
}

SNAP_DISTANCE = 25  # 边缘吸附距离（像素）


class PetWidget(QWidget):
    visibility_changed = pyqtSignal(bool)

    def __init__(self, state_machine: PetStateMachine, parent=None):
        super().__init__(parent)
        self.state_machine = state_machine
        self._drag_offset = QPoint()
        self._dragging = False
        self._moved = False

        pet_w = config.pet_width
        self.setWindowFlags(
            Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.SubWindow
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(pet_w, pet_w)
        self.setCursor(Qt.PointingHandCursor)

        self.image_label = QLabel(self)
        self.image_label.setGeometry(0, 0, pet_w, pet_w)
        self.image_label.setScaledContents(True)

        self.bubble = SpeechBubble()
        self._movies: dict[str, QMovie] = {}
        self._current_movie: Optional[QMovie] = None
        self._load_animations()

        self._petted_timer = QTimer(self)
        self._petted_timer.setSingleShot(True)
        self._petted_timer.timeout.connect(self.state_machine.restore_from_petted)

        self.state_machine.state_changed.connect(self._on_state_changed)
        self.state_machine.remind_signal.connect(self._on_remind_triggered)

        self.set_animation("idle")
        self._move_to_default_position()

    # ---------- 窗口事件 ----------

    def showEvent(self, event):
        super().showEvent(event)
        self.visibility_changed.emit(True)

    def hideEvent(self, event):
        super().hideEvent(event)
        self.bubble.hide()
        self.visibility_changed.emit(False)

    def moveEvent(self, event):
        super().moveEvent(event)
        if self.bubble.isVisible():
            pos, _ = self._calculate_bubble_pos()
            self.bubble.move(pos)

    # ---------- 动画 ----------

    def _load_animations(self):
        for state in ANIMATION_STATES:
            gif_path = ASSETS_DIR / f"{state}.gif"
            if gif_path.exists():
                self._movies[state] = QMovie(str(gif_path))

    def set_animation(self, state_name: str):
        if self._current_movie:
            self._current_movie.stop()
        movie = self._movies.get(state_name)
        if movie:
            self._current_movie = movie
            self.image_label.setMovie(movie)
            movie.start()
        else:
            fallback = ASSETS_DIR / f"{state_name}_0.png"
            if fallback.exists():
                self.image_label.setPixmap(QPixmap(str(fallback)))

    # ---------- 状态联动 ----------

    def _on_state_changed(self, new_state: str, old_state: str):
        self.set_animation(new_state)
        if new_state == "resting":
            self._show_bubble("呼噜噜...小熊猫睡着啦 (Zzz)", 4000)
        elif new_state == "working" and old_state == "resting":
            self._show_bubble("主人回来啦！小熊猫也开始元气工作啦~", 4000)

    def _on_remind_triggered(self, message: str):
        msg = message or random.choice(config.reminder_messages)
        self._show_bubble(msg, 10000)
        if config.sound_enabled:
            QApplication.beep()

    # ---------- 气泡 ----------

    def _calculate_bubble_pos(self) -> Tuple[QPoint, bool]:
        """计算气泡最佳位置，防止超出屏幕；返回 (位置, 尖角是否朝下)"""
        screen = QApplication.screenAt(self.geometry().center()) or QApplication.primaryScreen()
        avail = screen.availableGeometry()
        bw, bh = self.bubble.width(), self.bubble.height()

        x = self.x() + (config.pet_width - bw) // 2
        x = max(avail.left() + 10, min(x, avail.right() - bw - 10))

        y_above = self.y() - bh - 4
        if y_above >= avail.top() + 10:
            return QPoint(x, y_above), True
        return QPoint(x, self.y() + config.pet_width + 4), False

    def _show_bubble(self, text: str, timeout_ms: int):
        pos, pointing_down = self._calculate_bubble_pos()
        self.bubble.show_message(text, timeout_ms, pointing_down=pointing_down)
        # 展示后重新精确定位
        pos, _ = self._calculate_bubble_pos()
        self.bubble.move(pos)

    # ---------- 鼠标交互 ----------

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._dragging = True
            self._moved = False
            self.setCursor(Qt.ClosedHandCursor)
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
        self.setCursor(Qt.PointingHandCursor)

        if self._moved:
            if config.edge_snap:
                self._apply_edge_snap()
        else:
            self._on_pet_clicked()

    def _apply_edge_snap(self):
        screen = QApplication.screenAt(self.geometry().center()) or QApplication.primaryScreen()
        avail = screen.availableGeometry()
        x, y = self.x(), self.y()
        d = SNAP_DISTANCE
        pet_w = config.pet_width

        if abs(x - avail.left()) < d:
            x = avail.left()
        elif abs(x + pet_w - avail.right()) < d:
            x = avail.right() - pet_w

        if abs(y - avail.top()) < d:
            y = avail.top()
        elif abs(y + pet_w - avail.bottom()) < d:
            y = avail.bottom() - pet_w

        self.move(x, y)

    def _on_pet_clicked(self):
        state_val = self.state_machine.current_state.value
        tips = CLICK_TIPS.get(state_val, CLICK_TIPS["petted"])
        self.state_machine.trigger_petted()
        self._show_bubble(random.choice(tips), 2600)
        self._petted_timer.start(1800)

    # ---------- 右键菜单 ----------

    def _show_context_menu(self, pos):
        menu = QMenu(self)
        menu.setStyleSheet(MENU_STYLE)

        # 状态信息
        worked = self.state_machine.continuous_work_seconds
        status = QAction(
            f"🐾 模式: {self.state_machine.current_state.value}"
            f" | 专注: {worked // 60}分{worked % 60}秒", self
        )
        status.setEnabled(False)
        menu.addAction(status)
        menu.addSeparator()

        # 快速切换
        for text, state in [
            ("💻 切换至: 专注工作", "working"),
            ("💤 切换至: 趴下安睡", "resting"),
            ("🔔 测试: 休息提醒", "reminding"),
        ]:
            act = QAction(text, self)
            act.triggered.connect(lambda _=False, s=state: self.state_machine.force_state(s))
            menu.addAction(act)

        act_reset = QAction("⏱️ 重置工作计时器", self)
        act_reset.triggered.connect(self.state_machine.reset_timer)
        menu.addAction(act_reset)
        menu.addSeparator()

        # 偏好设置
        settings_menu = menu.addMenu("⚙️ 偏好设置")
        settings_menu.setStyleSheet(MENU_STYLE)

        act_limit = QAction(f"设定提醒间隔 (当前: {config.work_limit_time // 60}分钟)", self)
        act_limit.triggered.connect(self._set_reminder_interval)
        settings_menu.addAction(act_limit)

        act_sound = QAction("启用提醒提示音", self)
        act_sound.setCheckable(True)
        act_sound.setChecked(config.sound_enabled)
        act_sound.triggered.connect(lambda c: self._update_config("sound_enabled", c))
        settings_menu.addAction(act_sound)

        act_snap = QAction("屏幕边缘自动吸附", self)
        act_snap.setCheckable(True)
        act_snap.setChecked(config.edge_snap)
        act_snap.triggered.connect(lambda c: self._update_config("edge_snap", c))
        settings_menu.addAction(act_snap)

        menu.addSeparator()
        act_exit = QAction("🚪 退出小熊猫", self)
        act_exit.triggered.connect(QApplication.instance().quit)
        menu.addAction(act_exit)

        menu.exec_(self.mapToGlobal(pos))

    def _set_reminder_interval(self):
        cur_min = config.work_limit_time // 60
        mins, ok = QInputDialog.getInt(
            self, "工作提醒间隔",
            "请输入持续工作提醒间隔（分钟，例如 25 或 45）：",
            cur_min, 1, 180
        )
        if ok:
            config.work_limit_time = mins * 60
            config.save()
            self._show_bubble(f"已设定为每连续工作 {mins} 分钟提醒一次！", 3000)

    @staticmethod
    def _update_config(key: str, value):
        setattr(config, key, value)
        config.save()

    def _move_to_default_position(self):
        screen = QApplication.primaryScreen().availableGeometry()
        pet_w = config.pet_width
        self.move(
            screen.width() - pet_w - 60,
            screen.height() - pet_w - 120,
        )
