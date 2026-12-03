"""
状态机与工作/休息计时：
- idle      ：初始待机
- working   ：3 分钟内有键鼠操作，基于实际真实时间戳累计连续工作时间
- resting   ：超过 3 分钟无操作，重置计时
- reminding ：连续工作满 45 分钟，触发休息提醒
- petted    ：互动被抚摸状态（短暂展示后恢复）
"""
import time
from enum import Enum
from typing import Optional

from PyQt5.QtCore import QObject, pyqtSignal

from src.config import config


class PetMode(Enum):
    IDLE = "idle"
    WORKING = "working"
    RESTING = "resting"
    REMINDING = "reminding"
    PETTED = "petted"


class PetStateMachine(QObject):
    # (新状态, 旧状态)
    state_changed = pyqtSignal(str, str)
    # 休息提醒信号 (消息文本)
    remind_signal = pyqtSignal(str)
    # 连续工作时间更新信号 (已连续工作秒数)
    work_time_tick = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_state = PetMode.IDLE
        self.reminded = False

        # 基于真实时间戳计算工作时长，杜绝系统休眠/定时器偏差带来的失真
        self._work_start_time: Optional[float] = None
        self._manual_continuous_seconds = 0
        self._previous_state_before_petted: Optional[PetMode] = None

    @property
    def continuous_work_seconds(self) -> int:
        """获取当前连续有效工作的秒数"""
        if self._work_start_time is not None:
            return int(time.time() - self._work_start_time)
        return self._manual_continuous_seconds

    @continuous_work_seconds.setter
    def continuous_work_seconds(self, val: int):
        self._manual_continuous_seconds = val
        if val > 0:
            self._work_start_time = time.time() - val
        else:
            self._work_start_time = None

    def update_tick(self, idle_seconds: float):
        """主定时器每秒调用一次，根据距上次键鼠操作的秒数刷新状态与真实工作时长"""
        # 如果处于短暂的互动被摸状态，不干扰工作时间累加
        if self.current_state == PetMode.PETTED:
            return

        timeout_threshold = config.work_idle_timeout
        limit_threshold = config.work_limit_time

        if idle_seconds <= timeout_threshold:
            # 用户正在工作
            if self.current_state in (PetMode.RESTING, PetMode.IDLE):
                self._work_start_time = time.time()
                self._manual_continuous_seconds = 0
                self.reminded = False
                self._transition(PetMode.WORKING)
            elif self._work_start_time is None:
                self._work_start_time = time.time()

            worked = self.continuous_work_seconds
            self.work_time_tick.emit(worked)

            if worked >= limit_threshold and not self.reminded:
                self.reminded = True
                self._transition(PetMode.REMINDING)
                self.remind_signal.emit("")
        elif self.current_state != PetMode.RESTING:
            # 超过阈值无操作 → 判定为休息离席，重置连续计时
            self._work_start_time = None
            self._manual_continuous_seconds = 0
            self.reminded = False
            self.work_time_tick.emit(0)
            self._transition(PetMode.RESTING)

    def _transition(self, new_state: PetMode):
        if new_state != self.current_state:
            old_name = self.current_state.value
            self.current_state = new_state
            self.state_changed.emit(new_state.value, old_name)

    def trigger_petted(self):
        """用户点击互动，切换到开心互动动作，短暂展示后可恢复"""
        if self.current_state != PetMode.PETTED:
            self._previous_state_before_petted = self.current_state
            self._transition(PetMode.PETTED)

    def restore_from_petted(self):
        """从互动状态恢复为原先状态"""
        if self.current_state == PetMode.PETTED:
            target = self._previous_state_before_petted or PetMode.WORKING
            self._transition(target)

    def force_state(self, state_name: str):
        """手动（右键菜单或设置）切换状态"""
        for mode in PetMode:
            if mode.value != state_name:
                continue
            self._transition(mode)
            if mode in (PetMode.WORKING, PetMode.RESTING):
                self._work_start_time = time.time() if mode == PetMode.WORKING else None
                self._manual_continuous_seconds = 0
                self.reminded = False
            elif mode == PetMode.REMINDING:
                self.reminded = True
                self.remind_signal.emit("")
            return

    def reset_timer(self):
        """重置工作累计计时"""
        self._work_start_time = time.time() if self.current_state == PetMode.WORKING else None
        self._manual_continuous_seconds = 0
        self.reminded = False
        self.work_time_tick.emit(0)
        if self.current_state == PetMode.REMINDING:
            self._transition(PetMode.WORKING)
