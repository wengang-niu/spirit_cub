"""
系统托盘组件（跨平台）
- 托盘常驻、显示/隐藏切换
- 工作状态与计时实时同步至 ToolTip 和菜单
- 休息提醒发送系统原生桌面通知
"""
import random

from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QAction, QApplication, QMenu, QSystemTrayIcon

from src.config import config, ASSETS_DIR

TRAY_MENU_STYLE = """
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
"""


class PetTrayIcon(QSystemTrayIcon):
    def __init__(self, pet_widget, state_machine, parent=None):
        super().__init__(parent)
        self.pet_widget = pet_widget
        self.state_machine = state_machine

        # 图标与 ToolTip
        icon_path = ASSETS_DIR / "idle_0.png"
        if icon_path.exists():
            self.setIcon(QIcon(str(icon_path)))
        self.setToolTip("Spirit Cub 桌面小熊猫")

        self._build_menu()
        self.activated.connect(self._on_activated)

        # 信号联动
        self.pet_widget.visibility_changed.connect(self._sync_visibility)
        self.state_machine.work_time_tick.connect(self._on_work_tick)
        self.state_machine.remind_signal.connect(self._on_remind)

    def _build_menu(self):
        menu = QMenu()
        menu.setStyleSheet(TRAY_MENU_STYLE)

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

    def toggle_visibility(self):
        if self.pet_widget.isVisible():
            self.pet_widget.hide()
        else:
            self.pet_widget.show()

    def _sync_visibility(self, is_visible: bool):
        self.act_toggle.setText("隐藏桌面小熊猫" if is_visible else "显示桌面小熊猫")

    def _on_work_tick(self, worked_seconds: int):
        state_val = self.state_machine.current_state.value
        m, s = divmod(worked_seconds, 60)
        self.setToolTip(f"Spirit Cub [{state_val}] - 已工作 {m}分{s}秒")
        self.act_status.setText(f"🐾 模式: {state_val} ({m}分{s}秒)")

    def _on_remind(self, msg: str):
        if not config.tray_notification:
            return
        content = msg or random.choice(config.reminder_messages)
        self.showMessage(
            "🐾 小熊猫休息提醒", content,
            QSystemTrayIcon.Information, 10000
        )

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            self.toggle_visibility()
