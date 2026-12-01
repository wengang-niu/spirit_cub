"""
输入检测模块：后台监听键盘与鼠标操作
使用 pynput 在子线程中安全监听输入时间戳，避免 UI 阻塞
"""
import time
import threading
from typing import Callable, Optional
from pynput import mouse, keyboard


class InputMonitor:
    def __init__(self, on_activity: Optional[Callable[[float], None]] = None):
        self.last_activity_time = time.time()
        self.on_activity = on_activity
        self._running = False
        self._lock = threading.Lock()

        self._mouse_listener: Optional[mouse.Listener] = None
        self._keyboard_listener: Optional[keyboard.Listener] = None

    def _record_activity(self):
        now = time.time()
        with self._lock:
            # 过滤超高频事件抖动（每 0.2 秒最多上报一次回调以降低 CPU 开销）
            if now - self.last_activity_time < 0.2:
                self.last_activity_time = now
                return
            self.last_activity_time = now

        if self.on_activity:
            try:
                self.on_activity(now)
            except Exception:
                pass

    def _on_mouse_move(self, x, y):
        self._record_activity()

    def _on_mouse_click(self, x, y, button, pressed):
        self._record_activity()

    def _on_mouse_scroll(self, x, y, dx, dy):
        self._record_activity()

    def _on_key_press(self, key):
        self._record_activity()

    def start(self):
        if self._running:
            return
        self._running = True
        self.last_activity_time = time.time()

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
            return time.time() - self.last_activity_time
