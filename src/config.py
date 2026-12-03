"""
全局配置：窗口尺寸、工作/休息判定阈值与提醒文案
支持从 ~/.config/spirit-cub/config.json 自动加载用户持久化偏好
"""
import json
import os
from pathlib import Path
from typing import List

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"

# 用户个人配置路径
USER_CONFIG_DIR = Path.home() / ".config" / "spirit-cub"
USER_CONFIG_FILE = USER_CONFIG_DIR / "config.json"

# 默认基础配置
DEFAULT_PET_WIDTH = 128
DEFAULT_WORK_IDLE_TIMEOUT = 3 * 60     # 连续 3 分钟内有操作 → 工作中；超 3 分钟无操作 → 判定为休息
DEFAULT_WORK_LIMIT_TIME = 45 * 60      # 连续工作满 45 分钟 → 提醒
DEFAULT_SOUND_ENABLED = True           # 提醒时是否伴随系统铃声/蜂鸣
DEFAULT_TRAY_NOTIFICATION = True       # 提醒时是否发送系统桌面通知
DEFAULT_EDGE_SNAP = True               # 拖拽到屏幕边缘是否自动吸附

DEFAULT_REMINDER_MESSAGES = [
    "主人，已经连续工作45分钟啦！\n起来喝口水、活动一下脖子吧~",
    "眼睛要酸啦！\n眺望一下远方的风景，给大脑放个假吧！",
    "小熊猫提示您：工作虽重要，身体第一位！\n站起来伸个大大的懒腰~",
    "走两步，深呼吸~ 喝杯温水满血复活！",
]


class ConfigManager:
    """配置管理单例，支持内存访问与磁盘 JSON 持久化"""

    def __init__(self):
        self.pet_width: int = DEFAULT_PET_WIDTH
        self.work_idle_timeout: int = DEFAULT_WORK_IDLE_TIMEOUT
        self.work_limit_time: int = DEFAULT_WORK_LIMIT_TIME
        self.sound_enabled: bool = DEFAULT_SOUND_ENABLED
        self.tray_notification: bool = DEFAULT_TRAY_NOTIFICATION
        self.edge_snap: bool = DEFAULT_EDGE_SNAP
        self.reminder_messages: List[str] = list(DEFAULT_REMINDER_MESSAGES)

        # 尝试加载外部配置文件
        self.load()

        # 环境变量调试覆盖
        if os.environ.get("DEBUG_SHORT_INTERVALS") == "1":
            self.work_idle_timeout = 10
            self.work_limit_time = 20

    def load(self):
        if not USER_CONFIG_FILE.exists():
            return
        try:
            with open(USER_CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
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
            print(f"[Config] 加载用户配置文件失败，使用默认配置: {e}")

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
            with open(USER_CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[Config] 保存用户配置文件失败: {e}")


# 导出模块级单例与快捷属性
config = ConfigManager()

# 保持与旧接口完全兼容
PET_WIDTH = config.pet_width
WORK_IDLE_TIMEOUT = config.work_idle_timeout
WORK_LIMIT_TIME = config.work_limit_time
REMINDER_MESSAGES = config.reminder_messages
