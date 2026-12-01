import os
from pathlib import Path

# 根目录
BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"

# 窗口与尺寸
PET_WIDTH = 128
PET_HEIGHT = 128
ANIMATION_FPS = 8  # 动画播放帧率

# 时间规则配置 (单位: 秒)
# 需求：连续3分钟内有任何操作视为在工作 (3 * 60 = 180s)
WORK_IDLE_TIMEOUT = 180

# 需求：45分钟提醒休息 (45 * 60 = 2700s)
# 调试时可通过环境变量 DEBUG_SHORT_INTERVALS=1 缩短为 15s / 30s
if os.environ.get("DEBUG_SHORT_INTERVALS") == "1":
    WORK_IDLE_TIMEOUT = 10     # 10秒无操作即休息
    WORK_LIMIT_TIME = 20       # 20秒连续工作即触发提醒
    REST_RECOMMENDED_TIME = 10 # 休息10秒恢复
else:
    WORK_LIMIT_TIME = 45 * 60       # 45分钟工作触发提醒
    REST_RECOMMENDED_TIME = 5 * 60  # 建议休息5分钟恢复

# 提醒提示语
REMINDER_MESSAGES = [
    "主人，已经连续工作45分钟啦！\n起来喝口水、活动一下脖子吧~",
    "眼睛要酸啦！\n眺望一下远方的风景，给大脑放个假吧！",
    "小熊猫提示您：工作虽重要，身体第一位！\n站起来伸个大大的懒腰~",
    "走两步，深呼吸~ 喝杯温水满血复活！"
]
