"""
精细小熊猫像素/矢量逐帧图像生成器
支持 4x 超采样（Supersampling）渲染 + Lanczos 平滑下采样，消除边缘像素毛边和锯齿。

生成5种状态：
1. idle: 待机（小熊猫坐着眨眼、毛茸茸尾巴摇摆、耳朵微微颤动）
2. working: 工作（小熊猫面前有一台发光笔记本电脑，小爪子在键盘上快速敲击，打字灵感火花飞舞）
3. resting: 休息/睡觉（趴着闭眼打呼噜，胸腹呼吸起伏，冒呼吸泡泡 'Zzz' 并破裂）
4. reminding: 提醒（欢快站立跳跃挥手、举起热气腾腾的水杯、头顶冒爱心提示）
5. petted: 抚摸/互动（眯眼害羞脸红、两耳扑棱、心花怒放，被点击时的交互动作）
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw

# 基础显示尺寸与超采样放大倍数
BASE_WIDTH = 128
BASE_HEIGHT = 128
SCALE = 4  # 4x 超采样，在高分画布 512x512 绘制，再高保真 Lanczos 缩放到 128x128
WIDTH = BASE_WIDTH * SCALE
HEIGHT = BASE_HEIGHT * SCALE

# 经典小熊猫（Red Panda）精心配色表
COLOR_FUR_RED = (218, 78, 42, 255)         # 暖红褐毛皮
COLOR_FUR_DARK_RED = (168, 50, 24, 255)    # 阴影深红褐
COLOR_FUR_WHITE = (250, 248, 242, 255)     # 白腮白眉白耳绒
COLOR_FUR_BLACK = (42, 36, 35, 255)        # 腹部与四肢深黑褐
COLOR_EAR_INNER = (248, 242, 236, 255)     # 耳朵内部白色蓬松软毛
COLOR_NOSE = (28, 22, 22, 255)             # 小鼻头
COLOR_EYE = (32, 24, 22, 255)              # 眼珠
COLOR_CHEEK_PINK = (255, 145, 155, 210)    # 元气粉红腮红
COLOR_TAIL_STRIPE = (248, 180, 115, 255)   # 尾巴标志性浅金环纹
COLOR_LAPTOP = (65, 70, 80, 255)           # 笔记本外壳金属灰
COLOR_SCREEN = (135, 215, 255, 255)        # 屏幕微光浅蓝
COLOR_CUP = (95, 195, 175, 255)            # 薄荷绿马克水杯


def S(val: float) -> float:
    """坐标及尺寸等比放大辅助函数"""
    return val * SCALE


def create_canvas():
    return Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))


def downsample_and_save(high_frames, output_dir: Path, name: str, duration_ms: int):
    """高质量 Lanczos 缩小为 128x128 并保存逐帧 PNG 与严格透明通道的 GIF"""
    low_frames = []
    p_frames = []

    for i, frame in enumerate(high_frames):
        # 使用最高质量 Lanczos 抗锯齿重采样
        resized = frame.resize((BASE_WIDTH, BASE_HEIGHT), Image.Resampling.LANCZOS)
        low_frames.append(resized)
        resized.save(output_dir / f"{name}_{i}.png")

        # 处理 GIF 调色板与透明度：保留 255 色，索引用 255 作为全透明通道
        alpha = resized.getchannel("A")
        rgb = resized.convert("RGB")
        p_frame = rgb.quantize(colors=255)
        # 将原图透明区域设为索引 255
        mask = Image.eval(alpha, lambda a: 255 if a < 128 else 0)
        p_frame.paste(255, mask)
        p_frame.info["transparency"] = 255
        p_frame.info["duration"] = duration_ms
        p_frame.info["disposal"] = 2
        p_frames.append(p_frame)

    # 导出透明 GIF，每帧均严格保留 transparency=255 与 disposal=2
    p_frames[0].save(
        output_dir / f"{name}.gif",
        save_all=True,
        append_images=p_frames[1:],
        duration=duration_ms,
        loop=0,
        transparency=255,
        disposal=2,
    )


def draw_red_panda_tail(draw, base_x, base_y, swing_angle, length=48, thickness=20):
    """绘制小熊猫标志性蓬松九节环纹大尾巴"""
    rad = math.radians(swing_angle)
    tip_x = S(base_x) + math.sin(rad) * S(length)
    tip_y = S(base_y) - math.cos(rad) * S(length * 0.72)

    segments = 7
    for i in range(1, segments + 1):
        t = i / segments
        curr_x = S(base_x) + (tip_x - S(base_x)) * t + math.sin(t * math.pi) * S(8)
        curr_y = S(base_y) + (tip_y - S(base_y)) * t
        radius = S(thickness) * (0.8 + 0.45 * math.sin(t * math.pi))

        color = COLOR_FUR_RED if (i % 2 == 1) else COLOR_TAIL_STRIPE
        if i == segments:
            color = COLOR_FUR_DARK_RED

        draw.ellipse([curr_x - radius/2, curr_y - radius/2, curr_x + radius/2, curr_y + radius/2], fill=color)


def draw_red_panda_head(draw, cx, cy, blink=False, mouth="smile", eye_sparkle=True, ear_wiggle=0):
    """绘制细腻的小熊猫头部（包含大耳、白色眉斑、立体腮毛与萌脸）"""
    scx, scy = S(cx), S(cy)
    wiggle = S(ear_wiggle)

    # 1. 左耳与右耳（外红内白绒）
    draw.polygon([(scx - S(33), scy - S(8) + wiggle),
                  (scx - S(25), scy - S(33) + wiggle),
                  (scx - S(8), scy - S(20))], fill=COLOR_FUR_RED)
    draw.polygon([(scx - S(29), scy - S(9) + wiggle),
                  (scx - S(24), scy - S(28) + wiggle),
                  (scx - S(12), scy - S(19))], fill=COLOR_EAR_INNER)

    draw.polygon([(scx + S(33), scy - S(8) - wiggle),
                  (scx + S(25), scy - S(33) - wiggle),
                  (scx + S(8), scy - S(20))], fill=COLOR_FUR_RED)
    draw.polygon([(scx + S(29), scy - S(9) - wiggle),
                  (scx + S(24), scy - S(28) - wiggle),
                  (scx + S(12), scy - S(19))], fill=COLOR_EAR_INNER)

    # 2. 头部主体轮廓（稍扁圆，胖乎乎有肉感）
    head_box = [scx - S(33), scy - S(19), scx + S(33), scy + S(27)]
    draw.ellipse(head_box, fill=COLOR_FUR_RED)

    # 3. 白色面颊毛（两侧各两片飞扬的白毛，小熊猫标志）
    draw.polygon([(scx - S(33), scy + S(4)),
                  (scx - S(16), scy + S(25)),
                  (scx - S(7), scy + S(11))], fill=COLOR_FUR_WHITE)
    draw.polygon([(scx + S(33), scy + S(4)),
                  (scx + S(16), scy + S(25)),
                  (scx + S(7), scy + S(11))], fill=COLOR_FUR_WHITE)

    # 4. 白眉斑
    draw.ellipse([scx - S(17), scy - S(10), scx - S(8), scy - S(3)], fill=COLOR_FUR_WHITE)
    draw.ellipse([scx + S(8), scy - S(10), scx + S(17), scy - S(3)], fill=COLOR_FUR_WHITE)

    # 5. 嘴鼻吻部白色浅弧
    draw.ellipse([scx - S(13), scy + S(4), scx + S(13), scy + S(21)], fill=COLOR_FUR_WHITE)

    # 6. 小黑鼻头
    draw.polygon([(scx - S(4.5), scy + S(8)),
                  (scx + S(4.5), scy + S(8)),
                  (scx, scy + S(12.5))], fill=COLOR_NOSE)

    # 7. 眼睛
    if blink:
        # 愉快的闭眼弧线 (弯弯笑眼)
        draw.arc([scx - S(17), scy - S(4), scx - S(7), scy + S(5)], start=0, end=180, fill=COLOR_EYE, width=int(S(2.4)))
        draw.arc([scx + S(7), scy - S(4), scx + S(17), scy + S(5)], start=0, end=180, fill=COLOR_EYE, width=int(S(2.4)))
    else:
        # 大圆水汪汪黑眼睛
        draw.ellipse([scx - S(16.5), scy - S(4), scx - S(7.5), scy + S(5)], fill=COLOR_EYE)
        draw.ellipse([scx + S(7.5), scy - S(4), scx + S(16.5), scy + S(5)], fill=COLOR_EYE)
        if eye_sparkle:
            # 灵动高光
            draw.ellipse([scx - S(14.5), scy - S(3), scx - S(10.5), scy + S(1)], fill=(255, 255, 255, 255))
            draw.ellipse([scx + S(9.5), scy - S(3), scx + S(13.5), scy + S(1)], fill=(255, 255, 255, 255))
            # 小次高光
            draw.ellipse([scx - S(11), scy + S(1.5), scx - S(9), scy + S(3.5)], fill=(255, 255, 255, 200))
            draw.ellipse([scx + S(13), scy + S(1.5), scx + S(15), scy + S(3.5)], fill=(255, 255, 255, 200))

    # 8. 腮红
    draw.ellipse([scx - S(25), scy + S(6), scx - S(15), scy + S(13)], fill=COLOR_CHEEK_PINK)
    draw.ellipse([scx + S(15), scy + S(6), scx + S(25), scy + S(13)], fill=COLOR_CHEEK_PINK)

    # 9. 嘴巴
    if mouth == "smile":
        draw.arc([scx - S(6.5), scy + S(10), scx, scy + S(17)], start=0, end=180, fill=COLOR_NOSE, width=int(S(2)))
        draw.arc([scx, scy + S(10), scx + S(6.5), scy + S(17)], start=0, end=180, fill=COLOR_NOSE, width=int(S(2)))
    elif mouth == "open":
        draw.ellipse([scx - S(4.5), scy + S(12.5), scx + S(4.5), scy + S(19.5)], fill=(215, 65, 65, 255))
        draw.ellipse([scx - S(3), scy + S(15.5), scx + S(3), scy + S(19)], fill=(255, 140, 140, 255))
    elif mouth == "kiss":
        draw.ellipse([scx - S(2.5), scy + S(12), scx + S(2.5), scy + S(16)], fill=COLOR_NOSE)


def generate_idle_frames(output_dir: Path):
    """生成 8 帧平滑待机动画（眨眼、呼吸微动、毛茸茸尾巴摇摆、耳朵颤动）"""
    frames = []
    for frame_idx in range(8):
        img = create_canvas()
        draw = ImageDraw.Draw(img)

        phase = frame_idx * math.pi / 4
        breath_y = math.sin(phase) * 2.2
        tail_angle = 36 + math.sin(phase) * 16
        ear_wiggle = math.sin(phase * 2) * 1.2 if frame_idx in [1, 2] else 0

        # 1. 蓬松尾巴
        draw_red_panda_tail(draw, base_x=86, base_y=98 + breath_y, swing_angle=tail_angle)

        # 2. 身体坐姿 (暖红背、黑褐胸肚)
        body_top = S(60 + breath_y)
        body_bottom = S(111 + breath_y)
        draw.ellipse([S(41), body_top, S(87), body_bottom], fill=COLOR_FUR_RED)
        draw.ellipse([S(49), S(72 + breath_y), S(79), S(109 + breath_y)], fill=COLOR_FUR_BLACK)

        # 3. 稳稳坐地的小脚掌
        draw.ellipse([S(33), S(96), S(52), S(115)], fill=COLOR_FUR_BLACK)
        draw.ellipse([S(76), S(96), S(95), S(115)], fill=COLOR_FUR_BLACK)

        # 4. 前爪搭在胸口肚子前
        draw.ellipse([S(49), S(84 + breath_y), S(62), S(99 + breath_y)], fill=COLOR_FUR_BLACK)
        draw.ellipse([S(66), S(84 + breath_y), S(79), S(99 + breath_y)], fill=COLOR_FUR_BLACK)

        # 5. 头部 (第3、4帧眨眼)
        blink = (frame_idx in [3, 4])
        draw_red_panda_head(draw, cx=64, cy=46 + breath_y, blink=blink, mouth="smile", ear_wiggle=ear_wiggle)

        frames.append(img)

    downsample_and_save(frames, output_dir, "idle", 130)


def generate_working_frames(output_dir: Path):
    """生成 8 帧专注敲键盘打字动画（爪子敲击、屏幕微光、火花与灵感飘动）"""
    frames = []
    for frame_idx in range(8):
        img = create_canvas()
        draw = ImageDraw.Draw(img)

        jitter_y = (frame_idx % 2) * 1.8
        tail_angle = 46 + (frame_idx % 4) * 5

        # 1. 尾巴
        draw_red_panda_tail(draw, base_x=88, base_y=96, swing_angle=tail_angle)

        # 2. 身体
        draw.ellipse([S(42), S(62 + jitter_y), S(86), S(111)], fill=COLOR_FUR_RED)
        draw.ellipse([S(51), S(73 + jitter_y), S(77), S(109)], fill=COLOR_FUR_BLACK)

        # 3. 头部（稍前倾专注，微光反射）
        draw_red_panda_head(draw, cx=64, cy=46 + jitter_y, blink=False, mouth="smile", eye_sparkle=True)

        # 4. 笔记本电脑 (立体开合角度与屏幕发光)
        # 屏幕外壳与显示面
        draw.polygon([(S(45), S(77)), (S(83), S(77)), (S(87), S(98)), (S(41), S(98))], fill=COLOR_LAPTOP)
        draw.polygon([(S(48), S(80)), (S(80), S(80)), (S(83), S(95)), (S(45), S(95))], fill=COLOR_SCREEN)

        # 屏幕微光中跳动的代码行
        line_color = (255, 255, 255, 220)
        draw.line([(S(51), S(84)), (S(67), S(84))], fill=line_color, width=int(S(1.5)))
        draw.line([(S(51), S(88)), (S(74), S(88))], fill=line_color, width=int(S(1.5)))
        draw.line([(S(51), S(92)), (S(62), S(92))], fill=line_color, width=int(S(1.5)))

        # 键盘底座
        draw.polygon([(S(35), S(101)), (S(93), S(101)), (S(99), S(115)), (S(29), S(115))], fill=(48, 52, 60, 255))
        # 触摸板微反光
        draw.polygon([(S(58), S(108)), (S(70), S(108)), (S(71), S(113)), (S(57), S(113))], fill=(75, 80, 92, 255))

        # 5. 前爪飞快交替敲击按键
        left_tap = (frame_idx % 2 == 0)
        paw_l_y = 93 if left_tap else 97
        paw_r_y = 97 if left_tap else 93
        draw.ellipse([S(43), S(paw_l_y), S(56), S(paw_l_y + 11)], fill=COLOR_FUR_BLACK)
        draw.ellipse([S(72), S(paw_r_y), S(85), S(paw_r_y + 11)], fill=COLOR_FUR_BLACK)

        # 6. 敲击火花与打字灵感星光
        sparkle_phase = frame_idx % 4
        sp_x = S(32 + sparkle_phase * 17)
        sp_y = S(42 - sparkle_phase * 3.5)
        draw.ellipse([sp_x, sp_y, sp_x + S(3.5), sp_y + S(3.5)], fill=(255, 235, 90, 230))
        # 额外的小星星
        sp2_x = S(88 - sparkle_phase * 12)
        sp2_y = S(38 - sparkle_phase * 2)
        draw.ellipse([sp2_x, sp2_y, sp2_x + S(2.5), sp2_y + S(2.5)], fill=(120, 220, 255, 210))

        frames.append(img)

    downsample_and_save(frames, output_dir, "working", 110)


def generate_resting_frames(output_dir: Path):
    """生成 8 帧熟睡安息动画（趴卧姿势、胸腹均匀呼吸、大尾巴盖在身上、冒泡泡 Zzz）"""
    frames = []
    for frame_idx in range(8):
        img = create_canvas()
        draw = ImageDraw.Draw(img)

        # 均匀深沉呼吸 (周期 8 帧)
        breath_scale = math.sin(frame_idx * math.pi / 4) * 3.5

        # 1. 身体横卧
        body_y = S(71 - breath_scale * 0.4)
        draw.ellipse([S(29), body_y, S(99), S(115)], fill=COLOR_FUR_RED)
        draw.ellipse([S(43), body_y + S(12), S(89), S(113)], fill=COLOR_FUR_DARK_RED)

        # 2. 尾巴如毛毯般软软抱盖在身上
        tail_phase = math.sin(frame_idx * math.pi / 4) * 5
        draw_red_panda_tail(draw, base_x=86, base_y=95, swing_angle=-62 + tail_phase, length=46, thickness=17)

        # 3. 头部侧卧枕在爪爪上
        head_cx = 43
        head_cy = 76
        shcx, shcy = S(head_cx), S(head_cy)

        # 双耳
        draw.polygon([(shcx - S(19), shcy - S(16)), (shcx - S(11), shcy - S(31)), (shcx, shcy - S(18))], fill=COLOR_FUR_RED)
        draw.polygon([(shcx + S(10), shcy - S(18)), (shcx + S(20), shcy - S(31)), (shcx + S(28), shcy - S(16))], fill=COLOR_FUR_RED)
        draw.polygon([(shcx - S(15), shcy - S(17)), (shcx - S(10), shcy - S(27)), (shcx - S(2), shcy - S(18))], fill=COLOR_EAR_INNER)
        draw.polygon([(shcx + S(12), shcy - S(18)), (shcx + S(18), shcy - S(27)), (shcx + S(24), shcy - S(17))], fill=COLOR_EAR_INNER)

        # 脑袋
        draw.ellipse([shcx - S(23), shcy - S(17), shcx + S(23), shcy + S(17)], fill=COLOR_FUR_RED)
        # 面部白腮与斑纹
        draw.ellipse([shcx - S(19), shcy - S(4), shcx - S(6), shcy + S(13)], fill=COLOR_FUR_WHITE)
        draw.ellipse([shcx + S(6), shcy - S(4), shcx + S(19), shcy + S(13)], fill=COLOR_FUR_WHITE)
        draw.ellipse([shcx - S(11), shcy + S(2), shcx + S(11), shcy + S(15)], fill=COLOR_FUR_WHITE)

        # 安详闭着的弯弯眼睫毛
        draw.arc([shcx - S(15), shcy - S(4), shcx - S(6), shcy + S(4)], start=0, end=180, fill=COLOR_EYE, width=int(S(2.2)))
        draw.arc([shcx + S(6), shcy - S(4), shcx + S(15), shcy + S(4)], start=0, end=180, fill=COLOR_EYE, width=int(S(2.2)))

        # 鼻子与红扑扑睡腮
        draw.polygon([(shcx - S(3), shcy + S(4)), (shcx + S(3), shcy + S(4)), (shcx, shcy + S(7.5))], fill=COLOR_NOSE)
        draw.ellipse([shcx - S(19), shcy + S(2), shcx - S(10), shcy + S(9)], fill=COLOR_CHEEK_PINK)
        draw.ellipse([shcx + S(10), shcy + S(2), shcx + S(19), shcy + S(9)], fill=COLOR_CHEEK_PINK)

        # 4. 熟睡呼吸冒泡泡与 "Z z z"
        bubble_step = frame_idx
        bx = S(74 + bubble_step * 2.2)
        by = S(50 - bubble_step * 3.2)
        bsize = S(4.5 + (bubble_step % 4) * 2.2)

        # 泡泡透明感轮廓与高光
        draw.ellipse([bx, by, bx + bsize, by + bsize], outline=(140, 200, 255, 235), width=int(S(1.6)))
        draw.ellipse([bx + S(1), by + S(1), bx + S(2.5), by + S(2.5)], fill=(255, 255, 255, 240))

        # 小 "Z" 字符漂浮
        if frame_idx >= 3:
            zx = S(85 + (frame_idx - 3) * 3)
            zy = S(32 - (frame_idx - 3) * 4)
            draw.line([(zx, zy), (zx + S(6), zy)], fill=(120, 180, 245, 220), width=int(S(1.8)))
            draw.line([(zx + S(6), zy), (zx, zy + S(7))], fill=(120, 180, 245, 220), width=int(S(1.8)))
            draw.line([(zx, zy + S(7)), (zx + S(6), zy + S(7))], fill=(120, 180, 245, 220), width=int(S(1.8)))

        frames.append(img)

    downsample_and_save(frames, output_dir, "resting", 180)


def generate_reminding_frames(output_dir: Path):
    """生成 8 帧提醒休息动画（欢快站立跳跃招手、右手高举水杯冒热气、头顶爱心闪亮）"""
    frames = []
    for frame_idx in range(8):
        img = create_canvas()
        draw = ImageDraw.Draw(img)

        # 欢快轻跃垂直位移
        jump_y = abs(math.sin(frame_idx * math.pi / 4)) * 9

        # 1. 欢快晃尾巴
        draw_red_panda_tail(draw, base_x=86, base_y=94 - jump_y,
                            swing_angle=56 + math.sin(frame_idx * math.pi / 2) * 22)

        # 2. 挺拔站立身体
        draw.ellipse([S(41), S(53 - jump_y), S(87), S(109 - jump_y)], fill=COLOR_FUR_RED)
        draw.ellipse([S(49), S(67 - jump_y), S(79), S(107 - jump_y)], fill=COLOR_FUR_BLACK)

        # 3. 双脚落地支撑
        draw.ellipse([S(39), S(103 - jump_y), S(57), S(119 - jump_y)], fill=COLOR_FUR_BLACK)
        draw.ellipse([S(71), S(103 - jump_y), S(89), S(119 - jump_y)], fill=COLOR_FUR_BLACK)

        # 4. 双手：左手热情挥舞，右手举着一杯水提醒
        wave_y = 51 - jump_y + math.sin(frame_idx * math.pi / 2) * 8.5
        draw.ellipse([S(25), S(wave_y), S(42), S(wave_y + 15)], fill=COLOR_FUR_BLACK)

        # 右手水杯
        cup_x, cup_y = 86, 58 - jump_y
        draw.rectangle([S(cup_x), S(cup_y), S(cup_x + 15), S(cup_y + 19)], fill=COLOR_CUP)
        draw.arc([S(cup_x + 10), S(cup_y + 3), S(cup_x + 19), S(cup_y + 14)], start=-90, end=90, fill=COLOR_CUP, width=int(S(2.2)))

        # 杯中袅袅热气曲线
        steam_offset = (frame_idx % 4) * 2.5
        draw.arc([S(cup_x + 2), S(cup_y - 8 - steam_offset), S(cup_x + 7), S(cup_y - 2 - steam_offset)],
                 start=180, end=360, fill=(180, 225, 255, 200), width=int(S(1.8)))
        draw.arc([S(cup_x + 8), S(cup_y - 12 - steam_offset), S(cup_x + 13), S(cup_y - 6 - steam_offset)],
                 start=0, end=180, fill=(180, 225, 255, 200), width=int(S(1.8)))

        # 托住水杯的爪子
        draw.ellipse([S(cup_x - 6), S(cup_y + 6), S(cup_x + 7), S(cup_y + 19)], fill=COLOR_FUR_BLACK)

        # 5. 张大嘴欢笑的头部
        draw_red_panda_head(draw, cx=64, cy=39 - jump_y, blink=False, mouth="open")

        # 6. 头顶跳动的粉嫩小爱心 / 提醒星
        hx = S(64)
        hy = S(11 - jump_y)
        # 精致平滑爱心
        draw.polygon([(hx, hy + S(9)),
                      (hx - S(7.5), hy + S(2)),
                      (hx - S(4), hy - S(4)),
                      (hx, hy - S(1)),
                      (hx + S(4), hy - S(4)),
                      (hx + S(7.5), hy + S(2))], fill=(255, 75, 110, 235))

        frames.append(img)

    downsample_and_save(frames, output_dir, "reminding", 120)


def generate_petted_frames(output_dir: Path):
    """生成 8 帧被抚摸/互动专属动作（眯眼开心脸红、两耳扑棱、心花怒放）"""
    frames = []
    for frame_idx in range(8):
        img = create_canvas()
        draw = ImageDraw.Draw(img)

        phase = frame_idx * math.pi / 4
        wiggle_y = math.sin(phase) * 1.5
        tail_angle = 30 + math.sin(phase * 2) * 25
        ear_wiggle = math.sin(phase * 3) * 2.5

        # 1. 疯狂摇晃尾巴表示开心
        draw_red_panda_tail(draw, base_x=86, base_y=98 + wiggle_y, swing_angle=tail_angle)

        # 2. 身体微弯
        draw.ellipse([S(41), S(61 + wiggle_y), S(87), S(111 + wiggle_y)], fill=COLOR_FUR_RED)
        draw.ellipse([S(49), S(73 + wiggle_y), S(79), S(109 + wiggle_y)], fill=COLOR_FUR_BLACK)

        # 3. 脚掌
        draw.ellipse([S(33), S(96), S(52), S(115)], fill=COLOR_FUR_BLACK)
        draw.ellipse([S(76), S(96), S(95), S(115)], fill=COLOR_FUR_BLACK)

        # 4. 双爪害羞合抱在脸颊下
        draw.ellipse([S(47), S(78 + wiggle_y), S(61), S(92 + wiggle_y)], fill=COLOR_FUR_BLACK)
        draw.ellipse([S(67), S(78 + wiggle_y), S(81), S(92 + wiggle_y)], fill=COLOR_FUR_BLACK)

        # 5. 眯眼幸福陶醉的头部
        draw_red_panda_head(draw, cx=64, cy=46 + wiggle_y, blink=True, mouth="kiss", ear_wiggle=ear_wiggle)

        # 6. 身旁冒出的小萌星与心花
        if frame_idx % 2 == 0:
            fx = S(32 + (frame_idx // 2) * 22)
            fy = S(28 + wiggle_y)
            draw.ellipse([fx, fy, fx + S(4), fy + S(4)], fill=(255, 180, 200, 220))

        frames.append(img)

    downsample_and_save(frames, output_dir, "petted", 100)


def generate_all_assets():
    base_dir = Path(__file__).resolve().parent.parent / "assets"
    base_dir.mkdir(parents=True, exist_ok=True)

    print(f"🎨 正在以 4x 超采样生成高质量小熊猫动图素材至: {base_dir}")
    generate_idle_frames(base_dir)
    generate_working_frames(base_dir)
    generate_resting_frames(base_dir)
    generate_reminding_frames(base_dir)
    generate_petted_frames(base_dir)
    print("✅ 全部素材生成完毕（含抗锯齿 Lanczos 优化与专属 petted 互动动效）！")


if __name__ == "__main__":
    generate_all_assets()
