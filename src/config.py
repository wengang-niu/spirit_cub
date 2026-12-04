"""
全局配置：窗口尺寸、工作/休息判定阈值与提醒文案
支持从用户配置目录自动加载持久化偏好（跨平台）
"""
import json
import os
import sys
from pathlib import Path
from typing import List

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"


def _get_user_config_dir() -> Path:
    """根据操作系统返回合适的用户配置目录"""
    if sys.platform == "win32":
        base = os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming")
    else:
        base = os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")
    return Path(base) / "spirit-cub"


USER_CONFIG_DIR = _get_user_config_dir()
USER_CONFIG_FILE = USER_CONFIG_DIR / "config.json"

# 默认基础配置
DEFAULT_PET_WIDTH = 128
DEFAULT_WORK_IDLE_TIMEOUT = 3 * 60      # 连续 3 分钟内有操作 → 工作中
DEFAULT_WORK_LIMIT_TIME = 45 * 60       # 连续工作满 45 分钟 → 提醒
DEFAULT_SOUND_ENABLED = True
DEFAULT_TRAY_NOTIFICATION = True
DEFAULT_EDGE_SNAP = True

DEFAULT_REMINDER_MESSAGES: List[str] = [
    "主人，已经连续工作45分钟啦！\n起来喝口水、活动一下脖子吧~",
    "眼睛要酸啦！\n眺望一下远方的风景，给大脑放个假吧！",
    "小熊猫提示您：工作虽重要，身体第一位！\n站起来伸个大大的懒腰~",
    "走两步，深呼吸~ 喝杯温水满血复活！",
]


class ConfigManager:
    """配置管理：内存读写 + JSON 磁盘持久化，跨平台兼容"""

    def __init__(self):
        self.pet_width: int = DEFAULT_PET_WIDTH
        self.work_idle_timeout: int = DEFAULT_WORK_IDLE_TIMEOUT
        self.work_limit_time: int = DEFAULT_WORK_LIMIT_TIME
        self.sound_enabled: bool = DEFAULT_SOUND_ENABLED
        self.tray_notification: bool = DEFAULT_TRAY_NOTIFICATION
        self.edge_snap: bool = DEFAULT_EDGE_SNAP
        self.reminder_messages: List[str] = list(DEFAULT_REMINDER_MESSAGES)

        self._load()

        # 环境变量调试覆盖
        if os.environ.get("DEBUG_SHORT_INTERVALS") == "1":
            self.work_idle_timeout = 10
            self.work_limit_time = 20

    def _load(self):
        if not USER_CONFIG_FILE.exists():
            return
        try:
            data = json.loads(USER_CONFIG_FILE.read_text(encoding="utf-8"))
            self.pet_width = data.get("pet_width", self.pet_width)
            self.work_idle_timeout = data.get("work_idle_timeout", self.work_idle_timeout)
            self.work_limit_time = data.get("work_limit_time", self.work_limit_time)
            self.sound_enabled = data.get("sound_enabled", self.sound_enabled)
            self.tray_notification = data.get("tray_notification", self.tray_notification)
            self.edge_snap = data.get("edge_snap", self.edge_snap)
            msgs = data.get("reminder_messages")
            if isinstance(msgs, list) and msgs:
                self.reminder_messages = msgs
        except Exception as e:
            print(f"[Config] 加载用户配置失败，使用默认值: {e}")

    def save(self):
        try:
            USER_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
            data = {
                "pet_width": self.pet_width,
                "work_idle_timeout": self.work_idle_timeout,
                "work_limit_time": self.work_limit_time,
                "sound_enabled": self.sound_enabled,
                "tray_notification": self.tray_notification,
                "edge_snap": self.edge_snap,
                "reminder_messages": self.reminder_messages,
            }
            USER_CONFIG_FILE.write_text(
                json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
            )
        except Exception as e:
            print(f"[Config] 保存用户配置失败: {e}")


# 模块级单例
config = ConfigManager()
