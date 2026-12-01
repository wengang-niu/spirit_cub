"""
精细小熊猫像素/矢量逐帧图像生成器
生成4种状态：
1. idle: 待机（小熊猫坐着眨眼、毛茸茸尾巴摇摆）
2. working: 工作（小熊猫面前有一台小笔记本电脑，小爪子在键盘上快速敲击，冒灵感小火花）
3. resting: 休息/睡觉（趴在树枝或垫子上，闭眼打呼噜，冒呼吸泡泡 'Zzz'）
4. reminding: 提醒（站起来双手挥动或举着水杯，头顶有提醒感叹号或爱心）
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw

WIDTH = 128
HEIGHT = 128

# 经典小熊猫（Red Panda）配色
COLOR_FUR_RED = (212, 75, 41, 255)         # 暖红褐毛皮
COLOR_FUR_DARK_RED = (175, 52, 26, 255)    # 阴影红褐
COLOR_FUR_WHITE = (248, 245, 238, 255)     # 白腮白眉
COLOR_FUR_BLACK = (42, 36, 34, 255)        # 腹部与四肢深黑褐
COLOR_EAR_INNER = (245, 240, 235, 255)     # 耳朵白色内绒
COLOR_NOSE = (30, 25, 25, 255)             # 鼻头
COLOR_EYE = (32, 24, 22, 255)              # 眼珠
COLOR_CHEEK_PINK = (255, 160, 160, 220)    # 腮红
COLOR_TAIL_STRIPE = (245, 175, 110, 255)   # 尾巴浅色环纹
COLOR_LAPTOP = (70, 75, 85, 255)           # 笔记本外壳
COLOR_SCREEN = (130, 210, 255, 255)        # 屏幕微光
COLOR_CUP = (100, 200, 180, 255)           # 茶杯/水杯颜色


def create_canvas():
    return Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))


def draw_red_panda_tail(draw, base_x, base_y, swing_angle, length=46, thickness=18):
    """绘制小熊猫标志性蓬松九节环纹尾巴"""
    # 模拟弯曲尾巴
    rad = math.radians(swing_angle)
    tip_x = base_x + math.sin(rad) * length
    tip_y = base_y - math.cos(rad) * (length * 0.7)

    # 绘制蓬松多边形/椭圆模拟尾巴
    segments = 6
    prev_x, prev_y = base_x, base_y
    for i in range(1, segments + 1):
        t = i / segments
        curr_x = base_x + (tip_x - base_x) * t + math.sin(t * math.pi) * 8
        curr_y = base_y + (tip_y - base_y) * t
        radius = thickness * (0.8 + 0.4 * math.sin(t * math.pi))

        color = COLOR_FUR_RED if (i % 2 == 1) else COLOR_TAIL_STRIPE
        if i == segments:
            color = COLOR_FUR_DARK_RED

        draw.ellipse([curr_x - radius/2, curr_y - radius/2, curr_x + radius/2, curr_y + radius/2], fill=color)
        prev_x, prev_y = curr_x, curr_y


def draw_red_panda_head(draw, cx, cy, blink=False, mouth="smile"):
    """绘制小熊猫头部（包含大耳、白色眉斑与腮毛）"""
    # 耳朵（左、右）
    ear_w, ear_h = 24, 26
    # 左耳
    draw.polygon([(cx - 32, cy - 8), (cx - 24, cy - 32), (cx - 8, cy - 20)], fill=COLOR_FUR_RED)
    draw.polygon([(cx - 28, cy - 9), (cx - 23, cy - 27), (cx - 12, cy - 19)], fill=COLOR_EAR_INNER)
    # 右耳
    draw.polygon([(cx + 32, cy - 8), (cx + 24, cy - 32), (cx + 8, cy - 20)], fill=COLOR_FUR_RED)
    draw.polygon([(cx + 28, cy - 9), (cx + 23, cy - 27), (cx + 12, cy - 19)], fill=COLOR_EAR_INNER)

    # 头部主轮廓（稍扁圆，胖乎乎）
    head_box = [cx - 32, cy - 18, cx + 32, cy + 26]
    draw.ellipse(head_box, fill=COLOR_FUR_RED)

    # 白色面颊两侧与白眉毛斑纹（小熊猫标志特征）
    # 左腮白毛
    draw.polygon([(cx - 32, cy + 5), (cx - 16, cy + 24), (cx - 6, cy + 10)], fill=COLOR_FUR_WHITE)
    # 右腮白毛
    draw.polygon([(cx + 32, cy + 5), (cx + 16, cy + 24), (cx + 6, cy + 10)], fill=COLOR_FUR_WHITE)

    # 白眉斑
    draw.ellipse([cx - 16, cy - 10, cx - 8, cy - 4], fill=COLOR_FUR_WHITE)
    draw.ellipse([cx + 8, cy - 10, cx + 16, cy - 4], fill=COLOR_FUR_WHITE)

    # 嘴鼻区域浅白色弧
    draw.ellipse([cx - 12, cy + 4, cx + 12, cy + 20], fill=COLOR_FUR_WHITE)

    # 鼻子
    draw.polygon([(cx - 4, cy + 8), (cx + 4, cy + 8), (cx, cy + 12)], fill=COLOR_NOSE)

    # 眼睛
    if blink:
        # 闭眼弯线
        draw.arc([cx - 17, cy - 2, cx - 7, cy + 6], start=0, end=180, fill=COLOR_EYE, width=2)
        draw.arc([cx + 7, cy - 2, cx + 17, cy + 6], start=0, end=180, fill=COLOR_EYE, width=2)
    else:
        # 睁大明亮眼睛
        draw.ellipse([cx - 16, cy - 3, cx - 8, cy + 5], fill=COLOR_EYE)
        draw.ellipse([cx + 8, cy - 3, cx + 16, cy + 5], fill=COLOR_EYE)
        # 高光点
        draw.ellipse([cx - 14, cy - 2, cx - 11, cy + 1], fill=(255, 255, 255, 255))
        draw.ellipse([cx + 10, cy - 2, cx + 13, cy + 1], fill=(255, 255, 255, 255))

    # 腮红
    draw.ellipse([cx - 24, cy + 6, cx - 15, cy + 12], fill=COLOR_CHEEK_PINK)
    draw.ellipse([cx + 15, cy + 6, cx + 24, cy + 12], fill=COLOR_CHEEK_PINK)

    # 嘴巴
    if mouth == "smile":
        draw.arc([cx - 6, cy + 10, cx, cy + 17], start=0, end=180, fill=COLOR_NOSE, width=2)
        draw.arc([cx, cy + 10, cx + 6, cy + 17], start=0, end=180, fill=COLOR_NOSE, width=2)
    elif mouth == "open":
        draw.ellipse([cx - 4, cy + 13, cx + 4, cy + 19], fill=(210, 60, 60, 255))


def generate_idle_frames(output_dir: Path):
    """生成 8 帧待机动画"""
    frames = []
    for frame_idx in range(8):
        img = create_canvas()
        draw = ImageDraw.Draw(img)

        # 呼吸微动 offset
        breath_y = int(math.sin(frame_idx * math.pi / 4) * 2)
        tail_angle = 35 + math.sin(frame_idx * math.pi / 4) * 15

        # 1. 尾巴
        draw_red_panda_tail(draw, base_x=86, base_y=98 + breath_y, swing_angle=tail_angle)

        # 2. 身体 (坐姿)
        draw.ellipse([42, 60 + breath_y, 86, 110 + breath_y], fill=COLOR_FUR_RED)
        # 黑褐色胸腹
        draw.ellipse([50, 72 + breath_y, 78, 108 + breath_y], fill=COLOR_FUR_BLACK)

        # 3. 后爪底掌
        draw.ellipse([34, 96, 52, 114], fill=COLOR_FUR_BLACK)
        draw.ellipse([76, 96, 94, 114], fill=COLOR_FUR_BLACK)

        # 4. 前爪搭在肚子前
        draw.ellipse([50, 84 + breath_y, 62, 98 + breath_y], fill=COLOR_FUR_BLACK)
        draw.ellipse([66, 84 + breath_y, 78, 98 + breath_y], fill=COLOR_FUR_BLACK)

        # 5. 头部 (第4、5帧眨眼)
        blink = (frame_idx in [3, 4])
        draw_red_panda_head(draw, cx=64, cy=46 + breath_y, blink=blink, mouth="smile")

        file_path = output_dir / f"idle_{frame_idx}.png"
        img.save(file_path)
        frames.append(img)

    # 保存循环 GIF
    frames[0].save(output_dir / "idle.gif", save_all=True, append_images=frames[1:], duration=130, loop=0, transparency=0, disposal=2)


def generate_working_frames(output_dir: Path):
    """生成 8 帧工作打字动画（专注、小爪子敲打小键盘、笔记本发光）"""
    frames = []
    for frame_idx in range(8):
        img = create_canvas()
        draw = ImageDraw.Draw(img)

        # 身体微幅前倾震动模拟专注
        jitter_y = (frame_idx % 2) * 2
        tail_angle = 45 + (frame_idx % 4) * 4

        # 1. 尾巴
        draw_red_panda_tail(draw, base_x=88, base_y=96, swing_angle=tail_angle)

        # 2. 身体
        draw.ellipse([42, 62 + jitter_y, 86, 110], fill=COLOR_FUR_RED)
        draw.ellipse([52, 74 + jitter_y, 76, 108], fill=COLOR_FUR_BLACK)

        # 3. 头部（稍低头专注，嘴角微笑）
        draw_red_panda_head(draw, cx=64, cy=46 + jitter_y, blink=False, mouth="smile")

        # 4. 笔记本电脑
        # 屏幕
        draw.polygon([(46, 78), (82, 78), (86, 98), (42, 98)], fill=COLOR_LAPTOP)
        draw.polygon([(49, 81), (79, 81), (82, 95), (46, 95)], fill=COLOR_SCREEN)
        # 屏幕小光标/代码行
        draw.line([(52, 85), (66, 85)], fill=(255, 255, 255, 200), width=1)
        draw.line([(52, 89), (72, 89)], fill=(255, 255, 255, 200), width=1)

        # 键盘底座
        draw.polygon([(36, 102), (92, 102), (98, 114), (30, 114)], fill=(50, 55, 65, 255))

        # 5. 前爪快速交替打字动效
        left_tap = (frame_idx % 2 == 0)
        paw_l_y = 94 if left_tap else 98
        paw_r_y = 98 if left_tap else 94
        draw.ellipse([44, paw_l_y, 56, paw_l_y + 10], fill=COLOR_FUR_BLACK)
        draw.ellipse([72, paw_r_y, 84, paw_r_y + 10], fill=COLOR_FUR_BLACK)

        # 6. 打字火花/音符飘动效果
        sparkle_phase = frame_idx % 4
        sparkle_x = 34 + sparkle_phase * 16
        sparkle_y = 40 - sparkle_phase * 3
        draw.ellipse([sparkle_x, sparkle_y, sparkle_x + 3, sparkle_y + 3], fill=(255, 230, 100, 220))

        file_path = output_dir / f"working_{frame_idx}.png"
        img.save(file_path)
        frames.append(img)

    frames[0].save(output_dir / "working.gif", save_all=True, append_images=frames[1:], duration=110, loop=0, transparency=0, disposal=2)


def generate_resting_frames(output_dir: Path):
    """生成 8 帧睡眠休息动画（趴着睡觉，呼吸起伏，冒 Zzz 气泡）"""
    frames = []
    for frame_idx in range(8):
        img = create_canvas()
        draw = ImageDraw.Draw(img)

        # 慢速均匀深呼吸 (8帧周期)
        breath = math.sin(frame_idx * math.pi / 4)
        breath_scale = breath * 3

        # 1. 身体（横卧姿势）
        body_y = 72 - int(breath_scale * 0.5)
        draw.ellipse([30, body_y, 98, 114], fill=COLOR_FUR_RED)
        draw.ellipse([44, body_y + 12, 88, 112], fill=COLOR_FUR_DARK_RED)

        # 2. 尾巴软软盖在身上
        tail_phase = math.sin(frame_idx * math.pi / 4) * 4
        draw_red_panda_tail(draw, base_x=85, base_y=95, swing_angle=-60 + tail_phase, length=44, thickness=16)

        # 3. 头枕在前爪上（偏左侧横卧）
        head_cx = 44
        head_cy = 76
        # 左耳、右耳
        draw.polygon([(head_cx - 18, head_cy - 16), (head_cx - 10, head_cy - 30), (head_cx, head_cy - 18)], fill=COLOR_FUR_RED)
        draw.polygon([(head_cx + 10, head_cy - 18), (head_cx + 20, head_cy - 30), (head_cx + 28, head_cy - 16)], fill=COLOR_FUR_RED)
        draw.polygon([(head_cx - 14, head_cy - 17), (head_cx - 9, head_cy - 26), (head_cx - 2, head_cy - 18)], fill=COLOR_EAR_INNER)
        draw.polygon([(head_cx + 12, head_cy - 18), (head_cx + 18, head_cy - 26), (head_cx + 24, head_cy - 17)], fill=COLOR_EAR_INNER)

        # 脑袋圆
        draw.ellipse([head_cx - 22, head_cy - 16, head_cx + 22, head_cy + 16], fill=COLOR_FUR_RED)
        # 面部白斑
        draw.ellipse([head_cx - 18, head_cy - 4, head_cx - 6, head_cy + 12], fill=COLOR_FUR_WHITE)
        draw.ellipse([head_cx + 6, head_cy - 4, head_cx + 18, head_cy + 12], fill=COLOR_FUR_WHITE)
        draw.ellipse([head_cx - 10, head_cy + 2, head_cx + 10, head_cy + 14], fill=COLOR_FUR_WHITE)
        # 闭着的安详弯眼
        draw.arc([head_cx - 14, head_cy - 4, head_cx - 6, head_cy + 4], start=0, end=180, fill=COLOR_EYE, width=2)
        draw.arc([head_cx + 6, head_cy - 4, head_cx + 14, head_cy + 4], start=0, end=180, fill=COLOR_EYE, width=2)
        # 鼻头
        draw.polygon([(head_cx - 3, head_cy + 4), (head_cx + 3, head_cy + 4), (head_cx, head_cy + 7)], fill=COLOR_NOSE)
        # 熟睡粉腮
        draw.ellipse([head_cx - 18, head_cy + 2, head_cx - 10, head_cy + 8], fill=COLOR_CHEEK_PINK)
        draw.ellipse([head_cx + 10, head_cy + 2, head_cx + 18, head_cy + 8], fill=COLOR_CHEEK_PINK)

        # 4. 熟睡冒出的小泡泡与 "Z z z"
        bubble_step = frame_idx
        b_x = 76 + bubble_step * 2
        b_y = 52 - bubble_step * 3
        # 随呼气膨胀与漂浮的小泡泡
        bubble_size = 4 + (bubble_step % 4) * 2
        draw.ellipse([b_x, b_y, b_x + bubble_size, b_y + bubble_size], outline=(150, 200, 255, 230), width=1)
        # 高光点
        draw.point((b_x + 1, b_y + 1), fill=(255, 255, 255, 230))

        file_path = output_dir / f"resting_{frame_idx}.png"
        img.save(file_path)
        frames.append(img)

    frames[0].save(output_dir / "resting.gif", save_all=True, append_images=frames[1:], duration=180, loop=0, transparency=0, disposal=2)


def generate_reminding_frames(output_dir: Path):
    """生成 8 帧提醒休息动画（小熊猫跳动招手、举水杯提醒休息、头顶小心心）"""
    frames = []
    for frame_idx in range(8):
        img = create_canvas()
        draw = ImageDraw.Draw(img)

        # 站立招手与跳跃动感
        jump_y = int(abs(math.sin(frame_idx * math.pi / 4)) * 8)

        # 1. 欢快甩尾
        draw_red_panda_tail(draw, base_x=86, base_y=94 - jump_y, swing_angle=55 + math.sin(frame_idx * math.pi / 2) * 20)

        # 2. 站立挺拔身体
        draw.ellipse([42, 54 - jump_y, 86, 108 - jump_y], fill=COLOR_FUR_RED)
        draw.ellipse([50, 68 - jump_y, 78, 106 - jump_y], fill=COLOR_FUR_BLACK)

        # 3. 脚掌
        draw.ellipse([40, 104 - jump_y, 56, 118 - jump_y], fill=COLOR_FUR_BLACK)
        draw.ellipse([72, 104 - jump_y, 88, 118 - jump_y], fill=COLOR_FUR_BLACK)

        # 4. 双手：右手举起一杯冒热气的水，左手欢快挥舞
        # 左手挥动
        wave_y = 52 - jump_y + int(math.sin(frame_idx * math.pi / 2) * 8)
        draw.ellipse([26, wave_y, 42, wave_y + 14], fill=COLOR_FUR_BLACK)

        # 右手举水杯
        cup_x, cup_y = 86, 60 - jump_y
        draw.rectangle([cup_x, cup_y, cup_x + 14, cup_y + 18], fill=COLOR_CUP)
        draw.arc([cup_x + 10, cup_y + 3, cup_x + 18, cup_y + 13], start=-90, end=90, fill=COLOR_CUP, width=2)
        # 热气飘飘
        steam_offset = (frame_idx % 4) * 2
        draw.arc([cup_x + 3, cup_y - 8 - steam_offset, cup_x + 7, cup_y - 2 - steam_offset], start=180, end=360, fill=(200, 230, 255, 180), width=1)
        draw.arc([cup_x + 8, cup_y - 12 - steam_offset, cup_x + 12, cup_y - 6 - steam_offset], start=0, end=180, fill=(200, 230, 255, 180), width=1)
        draw.ellipse([cup_x - 6, cup_y + 6, cup_x + 6, cup_y + 18], fill=COLOR_FUR_BLACK)

        # 5. 兴奋欢呼头部（张嘴大笑）
        draw_red_panda_head(draw, cx=64, cy=40 - jump_y, blink=False, mouth="open")

        # 6. 头顶爱心/感叹号
        heart_x = 64
        heart_y = 10 - jump_y
        # 简易红色爱心
        draw.polygon([(heart_x, heart_y + 10), (heart_x - 8, heart_y + 2), (heart_x - 4, heart_y - 4), (heart_x, heart_y), (heart_x + 4, heart_y - 4), (heart_x + 8, heart_y + 2)], fill=(255, 75, 105, 230))

        file_path = output_dir / f"reminding_{frame_idx}.png"
        img.save(file_path)
        frames.append(img)

    frames[0].save(output_dir / "reminding.gif", save_all=True, append_images=frames[1:], duration=120, loop=0, transparency=0, disposal=2)


def generate_all_assets():
    base_dir = Path(__file__).resolve().parent.parent / "assets"
    base_dir.mkdir(parents=True, exist_ok=True)

    print(f"正在生成精美小熊猫动图素材至: {base_dir}")
    generate_idle_frames(base_dir)
    generate_working_frames(base_dir)
    generate_resting_frames(base_dir)
    generate_reminding_frames(base_dir)
    print("素材生成完毕！")


if __name__ == "__main__":
    generate_all_assets()
