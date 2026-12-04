"""
状态机与工作/休息计时（真实时间戳驱动，休眠不丢步）
状态流转：
  idle → working（有键鼠操作）→ resting（超 3 分钟无操作）
  working → reminding（连续工作满 45 分钟）
  任意 → petted（被点击互动）→ 恢复原状态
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
    """宠物状态机：基于真实时间戳的连续工作计时，避免定时器漂移"""

    state_changed = pyqtSignal(str, str)   # (新状态, 旧状态)
    remind_signal = pyqtSignal(str)         # 休息提醒（消息文本）
    work_time_tick = pyqtSignal(int)        # 连续工作秒数更新

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_state = PetMode.IDLE
        self.reminded = False

        self._work_start_time: Optional[float] = None
        self._manual_work_seconds: int = 0
        self._state_before_petted: Optional[PetMode] = None

    # ---------- 工作计时 ----------

    @property
    def continuous_work_seconds(self) -> int:
        if self._work_start_time is not None:
            return int(time.time() - self._work_start_time)
        return self._manual_work_seconds

    @continuous_work_seconds.setter
    def continuous_work_seconds(self, val: int):
        self._manual_work_seconds = val
        self._work_start_time = (time.time() - val) if val > 0 else None

    # ---------- 主心跳 ----------

    def update_tick(self, idle_seconds: float):
        """主定时器每秒调用，根据空闲时长刷新状态与工作计时"""
        if self.current_state == PetMode.PETTED:
            return

        timeout = config.work_idle_timeout
        limit = config.work_limit_time

        if idle_seconds <= timeout:
            self._on_active(limit)
        elif self.current_state != PetMode.RESTING:
            self._on_idle()

    def _on_active(self, limit: int):
        if self.current_state in (PetMode.RESTING, PetMode.IDLE):
            self._work_start_time = time.time()
            self._manual_work_seconds = 0
            self.reminded = False
            self._transition(PetMode.WORKING)
        elif self._work_start_time is None:
            self._work_start_time = time.time()

        worked = self.continuous_work_seconds
        self.work_time_tick.emit(worked)

        if worked >= limit and not self.reminded:
            self.reminded = True
            self._transition(PetMode.REMINDING)
            self.remind_signal.emit("")

    def _on_idle(self):
        self._work_start_time = None
        self._manual_work_seconds = 0
        self.reminded = False
        self.work_time_tick.emit(0)
        self._transition(PetMode.RESTING)

    # ---------- 状态切换 ----------

    def _transition(self, new_state: PetMode):
        if new_state == self.current_state:
            return
        old = self.current_state
        self.current_state = new_state
        self.state_changed.emit(new_state.value, old.value)

    def trigger_petted(self):
        """触发被抚摸互动状态"""
        if self.current_state != PetMode.PETTED:
            self._state_before_petted = self.current_state
            self._transition(PetMode.PETTED)

    def restore_from_petted(self):
        """从互动状态恢复"""
        if self.current_state == PetMode.PETTED:
            self._transition(self._state_before_petted or PetMode.WORKING)

    def force_state(self, state_name: str):
        """手动切换状态（右键菜单）"""
        for mode in PetMode:
            if mode.value != state_name:
                continue
            self._transition(mode)
            if mode in (PetMode.WORKING, PetMode.RESTING):
                self._work_start_time = time.time() if mode == PetMode.WORKING else None
                self._manual_work_seconds = 0
                self.reminded = False
            elif mode == PetMode.REMINDING:
                self.reminded = True
                self.remind_signal.emit("")
            return

    def reset_timer(self):
        """重置工作累计计时"""
        self._work_start_time = time.time() if self.current_state == PetMode.WORKING else None
        self._manual_work_seconds = 0
        self.reminded = False
        self.work_time_tick.emit(0)
        if self.current_state == PetMode.REMINDING:
            self._transition(PetMode.WORKING)
