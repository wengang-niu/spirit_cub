"""
系统托盘组件：
- 支持托盘常驻、显示/隐藏同步
- 绑定窗口 visibility_changed 信号，保持托盘菜单文字与勾选状态一致
- 支持在工作提醒时发送系统级原生桌面通知（QSystemTrayIcon.showMessage）
"""
import random
from PyQt5.QtWidgets import QSystemTrayIcon, QMenu, QAction, QApplication
from PyQt5.QtGui import QIcon

from src.config import config, ASSETS_DIR


class PetTrayIcon(QSystemTrayIcon):
    def __init__(self, pet_widget, state_machine, parent=None):
        super().__init__(parent)
        self.pet_widget = pet_widget
        self.state_machine = state_machine

        # 托盘图标与鼠标悬浮 ToolTip
        icon_path = ASSETS_DIR / "idle_0.png"
        if icon_path.exists():
            self.setIcon(QIcon(str(icon_path)))
        self.setToolTip("Spirit Cub 桌面小熊猫")

        # 菜单样式
        menu = QMenu()
        menu.setStyleSheet("""
            QMenu {
                background-color: #ffffff;
                border: 1px solid #dcdcdc;
                border-radius: 8px;
                padding: 4px;
            }
            QMenu::item {
                padding: 6px 18px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #ffe5d0;
                color: #d44b29;
            }
            QMenu::separator {
                height: 1px;
                background: #f0f0f0;
                margin: 3px 6px;
            }
        """)

        self.act_status = QAction("🐾 小熊猫准备就绪", self)
        self.act_status.setEnabled(False)
        menu.addAction(self.act_status)
        menu.addSeparator()

        self.act_toggle = QAction("隐藏桌面小熊猫", self)
        self.act_toggle.triggered.connect(self.toggle_visibility)
        menu.addAction(self.act_toggle)

        act_reset = QAction("⏱️ 重置工作计时", self)
        act_reset.triggered.connect(self.state_machine.reset_timer)
        menu.addAction(act_reset)

        menu.addSeparator()

        act_exit = QAction("🚪 退出", self)
        act_exit.triggered.connect(QApplication.instance().quit)
        menu.addAction(act_exit)

        self.setContextMenu(menu)
        self.activated.connect(self.on_tray_activated)

        # 信号联动：监听窗口隐藏/显示事件同步文字
        self.pet_widget.visibility_changed.connect(self._sync_visibility_state)
        # 信号联动：工作计时更新 Tooltip
        self.state_machine.work_time_tick.connect(self._on_work_tick)
        # 信号联动：触发休息提醒时发送系统通知
        self.state_machine.remind_signal.connect(self._on_remind_signal)

    def toggle_visibility(self):
        if self.pet_widget.isVisible():
            self.pet_widget.hide()
        else:
            self.pet_widget.show()

    def _sync_visibility_state(self, is_visible: bool):
        if is_visible:
            self.act_toggle.setText("隐藏桌面小熊猫")
        else:
            self.act_toggle.setText("显示桌面小熊猫")

    def _on_work_tick(self, worked_seconds: int):
        state_val = self.state_machine.current_state.value
        m = worked_seconds // 60
        s = worked_seconds % 60
        tip = f"Spirit Cub 小熊猫 [{state_val}] - 已工作 {m}分{s}秒"
        self.setToolTip(tip)
        self.act_status.setText(f"🐾 模式: {state_val} ({m}分{s}秒)")

    def _on_remind_signal(self, msg: str):
        if config.tray_notification:
            content = msg or random.choice(config.reminder_messages)
            self.showMessage(
                "🐾 小熊猫休息提醒",
                content,
                QSystemTrayIcon.Information,
                10000
            )

    def on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            self.toggle_visibility()
