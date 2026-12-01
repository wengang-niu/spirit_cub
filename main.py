"""
Spirit Cub (桌面小熊猫) 启动主程序
"""
import sys
import signal
from pathlib import Path
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer

# 确保项目根路径进入 sys.path
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.config import ASSETS_DIR
from src.asset_generator import generate_all_assets
from src.input_monitor import InputMonitor
from src.pet_state import PetStateMachine
from src.pet_widget import PetWidget
from src.tray import PetTrayIcon


def main():
    # 允许 Ctrl+C 中断
    signal.signal(signal.SIGINT, signal.SIG_DFL)

    # 1. 确保动图资源已就绪
    if not (ASSETS_DIR / "idle.gif").exists():
        generate_all_assets()

    # 2. 创建 Qt 应用
    app = QApplication(sys.argv)
    app.setApplicationName("SpiritCub")
    app.setQuitOnLastWindowClosed(False)  # 保持托盘常驻

    # 3. 初始化状态机与键鼠监听
    state_machine = PetStateMachine()
    input_monitor = InputMonitor()
    input_monitor.start()

    # 4. 创建小熊猫窗口与托盘
    pet_widget = PetWidget(state_machine=state_machine)
    pet_widget.show()

    tray_icon = PetTrayIcon(pet_widget=pet_widget, state_machine=state_machine)
    tray_icon.show()

    # 5. 主事件心跳定时器 (每秒刷新检查空闲与工作状态流转)
    heartbeat_timer = QTimer()
    def on_heartbeat():
        idle_sec = input_monitor.get_idle_seconds()
        state_machine.update_tick(idle_sec)

    heartbeat_timer.timeout.connect(on_heartbeat)
    heartbeat_timer.start(1000)

    # 退出清理
    def cleanup():
        input_monitor.stop()

    app.aboutToQuit.connect(cleanup)

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
