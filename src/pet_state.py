"""
状态机与工作/休息计时：
- idle      ：刚启动
- working   ：3 分钟内有键鼠操作，累计连续工作时间
- resting   ：超过 3 分钟无操作，重置计时
- reminding ：连续工作满 45 分钟，触发休息提醒
"""
from enum import Enum

from PyQt5.QtCore import QObject, pyqtSignal

from src.config import WORK_IDLE_TIMEOUT, WORK_LIMIT_TIME


class PetMode(Enum):
    IDLE = "idle"
    WORKING = "working"
    RESTING = "resting"
    REMINDING = "reminding"


class PetStateMachine(QObject):
    # (新状态, 旧状态)
    state_changed = pyqtSignal(str, str)
    # 休息提醒信号
    remind_signal = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_state = PetMode.IDLE
        self.continuous_work_seconds = 0
        self.reminded = False

    def update_tick(self, idle_seconds: float):
        """主定时器每秒调用一次，根据距上次键鼠操作的秒数刷新状态"""
        if idle_seconds <= WORK_IDLE_TIMEOUT:
            # 用户正在工作
            if self.current_state in (PetMode.RESTING, PetMode.IDLE):
                self.continuous_work_seconds = 0
                self.reminded = False
                self._transition(PetMode.WORKING)
            self.continuous_work_seconds += 1
            if self.continuous_work_seconds >= WORK_LIMIT_TIME and not self.reminded:
                self.reminded = True
                self._transition(PetMode.REMINDING)
                # 文案由 UI 层从 REMINDER_MESSAGES 随机选取
                self.remind_signal.emit("")
        elif self.current_state != PetMode.RESTING:
            # 超过 3 分钟无操作 → 判定为休息，重置累计
            self.continuous_work_seconds = 0
            self.reminded = False
            self._transition(PetMode.RESTING)

    def _transition(self, new_state: PetMode):
        if new_state != self.current_state:
            old_name = self.current_state.value
            self.current_state = new_state
            self.state_changed.emit(new_state.value, old_name)

    def force_state(self, state_name: str):
        """手动（右键菜单）切换状态"""
        for mode in PetMode:
            if mode.value != state_name:
                continue
            self._transition(mode)
            if mode in (PetMode.WORKING, PetMode.RESTING):
                # 切换工作/休息时重新开始一轮 45 分钟计时
                self.continuous_work_seconds = 0
                self.reminded = False
            elif mode == PetMode.REMINDING:
                # 手动测试提醒：置位已提醒标记并直接触发一次
                self.reminded = True
                self.remind_signal.emit("")
            return

    def reset_timer(self):
        """重置工作累计计时"""
        self.continuous_work_seconds = 0
        self.reminded = False
        if self.current_state == PetMode.REMINDING:
            self._transition(PetMode.WORKING)