"""
输入检测模块：后台监听键盘与鼠标操作
使用 pynput 在子线程中安全监听输入时间戳，避免 UI 阻塞；
优化高频防抖逻辑，记录精确输入时间戳，兼容不同桌面环境并优雅容错。
"""
import os
import time
import threading
from typing import Callable, Optional
from pynput import mouse, keyboard


class InputMonitor:
    def __init__(self, on_activity: Optional[Callable[[float], None]] = None):
        self.last_activity_time = time.time()
        self.last_callback_time = 0.0
        self.on_activity = on_activity
        self._running = False
        self._lock = threading.Lock()

        self._mouse_listener: Optional[mouse.Listener] = None
        self._keyboard_listener: Optional[keyboard.Listener] = None

    def _record_activity(self):
        now = time.time()
        should_invoke_callback = False

        with self._lock:
            self.last_activity_time = now
            # 回调防抖：0.3 秒内最多触发一次外部回调，避免频繁抢占 CPU
            if self.on_activity and (now - self.last_callback_time >= 0.3):
                self.last_callback_time = now
                should_invoke_callback = True

        if should_invoke_callback and self.on_activity:
            try:
                self.on_activity(now)
            except Exception:
                pass

    def _on_mouse_move(self, *_):
        self._record_activity()

    def _on_mouse_click(self, *_):
        self._record_activity()

    def _on_mouse_scroll(self, *_):
        self._record_activity()

    def _on_key_press(self, *_):
        self._record_activity()

    def start(self):
        if self._running:
            return
        self._running = True
        self.last_activity_time = time.time()

        # 检测环境
        session_type = os.environ.get("XDG_SESSION_TYPE", "").lower()
        if "wayland" in session_type:
            print("[InputMonitor] 提示：当前检测到 Wayland 桌面，如全局按键监听受限，建议在 X11 环境或配置相应权限。")

        try:
            self._mouse_listener = mouse.Listener(
                on_move=self._on_mouse_move,
                on_click=self._on_mouse_click,
                on_scroll=self._on_mouse_scroll
            )
            self._mouse_listener.daemon = True
            self._mouse_listener.start()
        except Exception as e:
            print(f"[InputMonitor] 启动鼠标监听失败: {e}")

        try:
            self._keyboard_listener = keyboard.Listener(
                on_press=self._on_key_press
            )
            self._keyboard_listener.daemon = True
            self._keyboard_listener.start()
        except Exception as e:
            print(f"[InputMonitor] 启动键盘监听失败: {e}")

    def stop(self):
        self._running = False
        if self._mouse_listener:
            try:
                self._mouse_listener.stop()
            except Exception:
                pass
            self._mouse_listener = None

        if self._keyboard_listener:
            try:
                self._keyboard_listener.stop()
            except Exception:
                pass
            self._keyboard_listener = None

    def get_idle_seconds(self) -> float:
        """获取距离最近一次操作过去的秒数"""
        with self._lock:
            return max(0.0, time.time() - self.last_activity_time)
