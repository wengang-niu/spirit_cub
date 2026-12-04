"""
输入检测模块：后台监听键盘与鼠标操作（跨平台）
使用 pynput 在子线程中安全监听输入事件，避免 UI 阻塞；
高频事件防抖，精确记录输入时间戳，优雅容错。
"""
import os
import sys
import time
import threading
from typing import Callable, Optional

from pynput import mouse, keyboard


class InputMonitor:
    """后台键鼠活动监听器，线程安全"""

    _CALLBACK_DEBOUNCE = 0.3  # 回调防抖间隔（秒）

    def __init__(self, on_activity: Optional[Callable[[float], None]] = None):
        self.last_activity_time: float = time.time()
        self._last_callback_time: float = 0.0
        self._on_activity = on_activity
        self._running = False
        self._lock = threading.Lock()
        self._mouse_listener: Optional[mouse.Listener] = None
        self._keyboard_listener: Optional[keyboard.Listener] = None

    # ---------- 内部回调 ----------

    def _record_activity(self):
        now = time.time()
        fire_callback = False

        with self._lock:
            self.last_activity_time = now
            if self._on_activity and (now - self._last_callback_time >= self._CALLBACK_DEBOUNCE):
                self._last_callback_time = now
                fire_callback = True

        if fire_callback and self._on_activity:
            try:
                self._on_activity(now)
            except Exception:
                pass

    def _on_mouse_event(self, *_):
        self._record_activity()

    def _on_key_press(self, *_):
        self._record_activity()

    # ---------- 生命周期 ----------

    def start(self):
        if self._running:
            return
        self._running = True
        self.last_activity_time = time.time()

        # Linux Wayland 兼容性提示
        if sys.platform == "linux":
            session_type = os.environ.get("XDG_SESSION_TYPE", "").lower()
            if "wayland" in session_type:
                print("[InputMonitor] 检测到 Wayland 桌面，如全局监听受限建议切换至 X11。")

        try:
            self._mouse_listener = mouse.Listener(
                on_move=self._on_mouse_event,
                on_click=self._on_mouse_event,
                on_scroll=self._on_mouse_event,
            )
            self._mouse_listener.daemon = True
            self._mouse_listener.start()
        except Exception as e:
            print(f"[InputMonitor] 启动鼠标监听失败: {e}")

        try:
            self._keyboard_listener = keyboard.Listener(on_press=self._on_key_press)
            self._keyboard_listener.daemon = True
            self._keyboard_listener.start()
        except Exception as e:
            print(f"[InputMonitor] 启动键盘监听失败: {e}")

    def stop(self):
        self._running = False
        for listener in (self._mouse_listener, self._keyboard_listener):
            if listener:
                try:
                    listener.stop()
                except Exception:
                    pass
        self._mouse_listener = None
        self._keyboard_listener = None

    # ---------- 查询接口 ----------

    def get_idle_seconds(self) -> float:
        """距离最近一次键鼠操作的秒数"""
        with self._lock:
            return max(0.0, time.time() - self.last_activity_time)
