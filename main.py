"""
Spirit Cub 桌面小熊猫 — 启动入口
跨平台（Linux / Windows 10+）
"""
import signal
import sys
from pathlib import Path

from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import QApplication

# 确保项目根路径进入 sys.path
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.asset_generator import generate_all_assets
from src.config import ASSETS_DIR
from src.input_monitor import InputMonitor
from src.pet_state import PetStateMachine
from src.pet_widget import PetWidget
from src.tray import PetTrayIcon


def main():
    # 允许 Ctrl+C 中断（跨平台）
    try:
        signal.signal(signal.SIGINT, signal.SIG_DFL)
    except (OSError, ValueError):
        pass

    # 确保动图资源就绪
    if not (ASSETS_DIR / "idle.gif").exists():
        generate_all_assets()

    # 创建 Qt 应用
    app = QApplication(sys.argv)
    app.setApplicationName("SpiritCub")
    app.setQuitOnLastWindowClosed(False)

    # 初始化状态机与输入监听
    state_machine = PetStateMachine()
    input_monitor = InputMonitor()
    input_monitor.start()

    # 创建小熊猫窗口与托盘
    pet_widget = PetWidget(state_machine=state_machine)
    pet_widget.show()

    tray_icon = PetTrayIcon(pet_widget=pet_widget, state_machine=state_machine)
    tray_icon.show()

    # 主心跳：每秒检查空闲/工作状态流转
    heartbeat = QTimer()
    heartbeat.timeout.connect(lambda: state_machine.update_tick(input_monitor.get_idle_seconds()))
    heartbeat.start(1000)

    # 退出清理
    app.aboutToQuit.connect(input_monitor.stop)

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
