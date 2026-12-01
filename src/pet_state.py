"""
小熊猫状态机与工作/休息倒计时调度
状态流转：
- idle: 刚启动或短时无操作过渡
- working: 连续 3 分钟内有活动视为处于工作模式，累计连续工作时间增加
- resting: 连续超过 3 分钟无操作，视为正在休息，累计工作时间重置，小熊猫趴下安睡
- reminding: 连续工作累计达到 45 分钟，进入提醒休息模式，呼叫主人喝水/休息
"""
import time
from enum import Enum
from typing import Callable, Optional
from PyQt5.QtCore import QObject, pyqtSignal

from src.config import WORK_IDLE_TIMEOUT, WORK_LIMIT_TIME, REST_RECOMMENDED_TIME


class PetMode(Enum):
    IDLE = "idle"
    WORKING = "working"
    RESTING = "resting"
    REMINDING = "reminding"


class PetStateMachine(QObject):
    # 状态发生变化时发送信号 (new_state, old_state)
    state_changed = pyqtSignal(str, str)
    # 周期性时间刻度信号 (continuous_work_seconds, idle_seconds)
    tick_signal = pyqtSignal(int, int)
    # 触发提醒休息信号 (message)
    remind_signal = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_state = PetMode.IDLE
        self.continuous_work_seconds = 0
        self.last_state_change_time = time.time()
        self.reminded = False

    def update_tick(self, idle_seconds: float):
        """
        每秒被主定时器调用一次进行状态判定
        :param idle_seconds: 距离上一次键鼠操作过去的秒数
        """
        old_state = self.current_state
        int_idle = int(idle_seconds)

        # 1. 判断是否处于活跃输入区间 (3分钟内有操作视为在工作)
        is_user_active = (idle_seconds <= WORK_IDLE_TIMEOUT)

        if is_user_active:
            # 用户正在工作
            if self.current_state == PetMode.RESTING:
                # 从休息中唤醒，重新开始计算工作时间
                self.continuous_work_seconds = 0
                self.reminded = False
                self._transition(PetMode.WORKING)
            elif self.current_state == PetMode.IDLE:
                self._transition(PetMode.WORKING)

            # 只要在工作，连续工作时间递增
            self.continuous_work_seconds += 1

            # 检查是否达到 45 分钟提醒阈值
            if self.continuous_work_seconds >= WORK_LIMIT_TIME and not self.reminded:
                self.reminded = True
                self._transition(PetMode.REMINDING)
                self.remind_signal.emit("小熊猫提醒您：已经连续工作45分钟啦，请休息一下吧！")

        else:
            # 连续超过 3 分钟没有任何键鼠操作 -> 判定用户离开/休息
            if self.current_state in (PetMode.WORKING, PetMode.IDLE, PetMode.REMINDING):
                # 转为休息模式
                self._transition(PetMode.RESTING)
                # 满休息阈值或进入休息时重置工作计时与提醒标志
                self.continuous_work_seconds = 0
                self.reminded = False

        self.tick_signal.emit(self.continuous_work_seconds, int_idle)

    def _transition(self, new_state: PetMode):
        if self.current_state != new_state:
            old_name = self.current_state.value
            self.current_state = new_state
            self.last_state_change_time = time.time()
            self.state_changed.emit(new_state.value, old_name)

    def force_state(self, state_name: str):
        """外部/菜单手动切换状态"""
        for mode in PetMode:
            if mode.value == state_name:
                self._transition(mode)
                if mode == PetMode.RESTING:
                    self.continuous_work_seconds = 0
                    self.reminded = False
                break

    def reset_timer(self):
        """重置工作累计时间"""
        self.continuous_work_seconds = 0
        self.reminded = False
        if self.current_state == PetMode.REMINDING:
            self._transition(PetMode.WORKING)
