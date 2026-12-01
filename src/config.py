"""
全局配置：窗口尺寸、工作/休息判定阈值与提醒文案
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"

# 窗口尺寸（正方形）
PET_WIDTH = 128

# 连续 3 分钟内有任意键鼠操作 → 判定为“工作中”
WORK_IDLE_TIMEOUT = 3 * 60
# 持续工作满 45 分钟 → 触发休息提醒
WORK_LIMIT_TIME = 45 * 60

# 调试模式：把阈值缩短到秒级，便于快速验证完整流程
if os.environ.get("DEBUG_SHORT_INTERVALS") == "1":
    WORK_IDLE_TIMEOUT = 10
    WORK_LIMIT_TIME = 20

# 45 分钟提醒时随机抽取的提示语
REMINDER_MESSAGES = [
    "主人，已经连续工作45分钟啦！\n起来喝口水、活动一下脖子吧~",
    "眼睛要酸啦！\n眺望一下远方的风景，给大脑放个假吧！",
    "小熊猫提示您：工作虽重要，身体第一位！\n站起来伸个大大的懒腰~",
    "走两步，深呼吸~ 喝杯温水满血复活！",
]