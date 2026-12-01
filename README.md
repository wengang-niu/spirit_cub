# Spirit Cub 🐾 桌面小熊猫

常驻桌面的小熊猫宠物：后台感知键盘鼠标活动，工作时陪你一起"敲键盘"，久坐 45 分钟提醒你休息。

## 功能

- **输入感知**：`pynput` 后台监听键鼠。连续 3 分钟内有任意操作 → 工作状态；超过 3 分钟无操作 → 趴下安睡。
- **45 分钟提醒**：持续工作满 45 分钟，小熊猫切换提醒动画并弹出休息提示气泡。
- **四种动画状态**：`idle` 待机眨眼 / `working` 敲键盘 / `resting` 打呼噜睡觉 / `reminding` 举水杯提醒。
- **桌面交互**：左键拖拽移动、原地点击互动、右键菜单（切换状态 / 重置计时 / 退出）、系统托盘常驻。
- **素材可替换**：动画由 Pillow 逐帧生成，替换 `assets/` 下的 GIF 即可换皮肤。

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
│   ├── config.py            # 时间阈值与文案配置
│   ├── input_monitor.py     # pynput 键鼠监听
│   ├── pet_state.py         # 状态机与计时逻辑
│   ├── pet_widget.py        # 透明置顶窗口、拖拽与右键菜单
│   ├── bubble.py            # 提醒气泡窗口
│   ├── tray.py              # 系统托盘
│   └── asset_generator.py   # 逐帧动画生成器
├── assets/                  # 生成的 GIF/PNG 素材
├── scripts/build_deb.sh     # deb 打包脚本
├── packaging/               # control + .desktop
├── tests/test_state.py      # 状态机单元测试
├── main.py                  # 启动入口
└── plan.md                  # 设计文档
```