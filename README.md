# Spirit Cub 🐾 桌面小熊猫

常驻桌面的小熊猫宠物：后台感知键盘鼠标活动，工作时陪你一起"敲键盘"，久坐 45 分钟提醒你休息。

## 功能特性

- **输入感知**：`pynput` 后台监听键鼠。连续 3 分钟内有任意操作 → 工作状态；超过 3 分钟无操作 → 趴下安睡。
- **真实时间戳计时**：基于系统绝对时间差推算工作时长，休眠、待机或卡顿不丢步、不失真。
- **久坐疲劳提醒**：持续工作到达阈值（默认 45 分钟，支持右键偏好自定义），小熊猫切换提醒动画、弹出休息气泡，并支持系统原生桌面通知与提示音。
- **五种精细动画状态**：
  - `idle` 待机眨眼、晃尾、抖耳朵
  - `working` 敲键盘、发光屏幕与灵感火花
  - `resting` 趴睡呼吸起伏、尾巴抱抱与 Zzz 泡泡
  - `reminding` 欢快跳跃举水杯、热气腾腾与爱心
  - `petted` 原地点击抚摸互动、眯眼害羞陶醉与心花怒放
- **4x 超采样抗锯齿**：逐帧动图经 4x 高清矢量/超采样渲染并以 Lanczos 算法平滑下采样，消除毛边锯齿，萌感拉满。
- **精致漫画气泡**：自适应指向小三角、`QPropertyAnimation` 平滑淡入淡出、多屏边界自动避障翻转、点击提前关闭。
- **桌面与托盘交互**：
  - 手型/抓取光标，支持屏幕边缘自然磁力吸附（Magnetic Snap）
  - 右键丰富菜单：实时专注统计、模式快速切换、自定义提醒间隔、声音开关
  - 系统托盘常驻与状态实时同步、托盘气泡通知
- **用户配置持久化**：支持自动保存至 `~/.config/spirit-cub/config.json`。

## 依赖

Python 3 + PyQt5 + pynput + Pillow：

```bash
sudo apt install python3 python3-pyqt5 python3-pynput python3-pil
```

## 运行

```bash
python3 main.py

# 调试模式：时间阈值缩短为 10s/20s，快速验证完整流程
DEBUG_SHORT_INTERVALS=1 python3 main.py
```

## 打包与安装 (deb)

```bash
./scripts/build_deb.sh
sudo dpkg -i build_deb/spirit-cub_1.0.0_all.deb

spirit-cub                # 启动
sudo dpkg -r spirit-cub   # 卸载
```

## 测试

```bash
python3 -m unittest discover tests
```

## 项目结构

```
spirit_cub/
├── src/
│   ├── config.py            # 时间阈值、偏好设置持久化
│   ├── input_monitor.py     # pynput 键鼠监听与防抖优化
│   ├── pet_state.py         # 状态机与真实时间戳工作计时
│   ├── pet_widget.py        # 透明置顶窗口、边缘吸附、抚摸互动与右键菜单
│   ├── bubble.py            # 漫画尖角、淡入淡出、防越界气泡组件
│   ├── tray.py              # 系统托盘与原生桌面通知
│   └── asset_generator.py   # 4x超采样 Lanczos 逐帧动画生成器
├── assets/                  # 高清平滑的 GIF/PNG 素材
├── scripts/build_deb.sh     # deb 打包脚本
├── packaging/               # control + .desktop
├── tests/test_state.py      # 状态机单元测试
├── main.py                  # 启动入口
└── plan.md                  # 设计文档
```
