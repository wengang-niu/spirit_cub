"""
系统托盘组件：支持托盘常驻、显示/隐藏、菜单与通知
"""
from PyQt5.QtWidgets import QSystemTrayIcon, QMenu, QAction, QApplication
from PyQt5.QtGui import QIcon
from pathlib import Path

from src.config import ASSETS_DIR


class PetTrayIcon(QSystemTrayIcon):
    def __init__(self, pet_widget, state_machine, parent=None):
        super().__init__(parent)
        self.pet_widget = pet_widget
        self.state_machine = state_machine

        # 图标
        icon_path = ASSETS_DIR / "idle_0.png"
        if icon_path.exists():
            self.setIcon(QIcon(str(icon_path)))
        self.setToolTip("Spirit Cub 桌面小熊猫")

        # 右键托盘菜单
        menu = QMenu()
        menu.setStyleSheet("""
            QMenu {
                background-color: #ffffff;
                border: 1px solid #dcdcdc;
                padding: 4px;
            }
            QMenu::item {
                padding: 6px 18px;
            }
            QMenu::item:selected {
                background-color: #ffe5d0;
                color: #d44b29;
            }
        """)

        self.act_toggle = QAction("隐藏桌面小熊猫", self)
        self.act_toggle.triggered.connect(self.toggle_visibility)
        menu.addAction(self.act_toggle)

        act_reset = QAction("重置工作计时", self)
        act_reset.triggered.connect(self.state_machine.reset_timer)
        menu.addAction(act_reset)

        menu.addSeparator()

        act_exit = QAction("退出", self)
        act_exit.triggered.connect(QApplication.instance().quit)
        menu.addAction(act_exit)

        self.setContextMenu(menu)
        self.activated.connect(self.on_tray_activated)

    def toggle_visibility(self):
        if self.pet_widget.isVisible():
            self.pet_widget.hide()
            self.act_toggle.setText("显示桌面小熊猫")
        else:
            self.pet_widget.show()
            self.act_toggle.setText("隐藏桌面小熊猫")

    def on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            self.toggle_visibility()
