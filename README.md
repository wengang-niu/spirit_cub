# Spirit Cub 🐾 桌面小熊猫

> 常驻桌面的小熊猫宠物 — 陪你一起工作，提醒你按时休息

小熊猫会安静地待在屏幕角落，感知你的键鼠活动来判断工作状态。工作时陪你"敲键盘"，累了趴下安睡，连续工作太久会跳起来提醒你休息。

**支持 Linux 和 Windows 10+**

---

## ✨ 功能一览

| 功能 | 说明 |
|------|------|
| 🖱️ 输入感知 | 后台监听键盘鼠标，自动判断你在工作还是离开 |
| ⏱️ 真实计时 | 基于系统时间差计时，休眠/待机不丢步 |
| 🔔 久坐提醒 | 连续工作到阈值（默认 45 分钟），弹气泡 + 系统通知 |
| 🎬 五种动画 | `idle` 待机 / `working` 敲键盘 / `resting` 趴睡 / `reminding` 提醒 / `petted` 被摸 |
| 🖼️ 高清画质 | 4x 超采样 + Lanczos 抗锯齿，毛茸茸不毛边 |
| 💬 漫画气泡 | 淡入淡出、自动避障、点击关闭 |
| 📌 边缘吸附 | 拖到屏幕边缘自动磁力吸附 |
| 🖱️ 桌面交互 | 左键拖拽/点击互动，右键丰富菜单 |
| 🔔 系统托盘 | 托盘常驻、状态同步、原生桌面通知 |
| 💾 配置持久化 | 偏好设置自动保存，下次启动自动恢复 |

---

## 🚀 快速开始

### 1. 安装依赖

**Linux (Ubuntu/Debian)：**

```bash
sudo apt install python3 python3-pyqt5 python3-pynput python3-pil
```

或使用 pip：

```bash
pip3 install -r requirements.txt
```

**Windows 10+：**

```bash
# 先安装 Python 3.8+（从 python.org 下载，勾选 "Add to PATH"）
pip install -r requirements.txt
```

### 2. 运行

```bash
python3 main.py        # Linux
python main.py         # Windows
```

### 3. 调试模式（可选）

```bash
# 时间阈值缩短为 10s/20s，方便快速验证完整流程
DEBUG_SHORT_INTERVALS=1 python3 main.py
```

---

## 🎮 使用说明

| 操作 | 效果 |
|------|------|
| **左键点击** | 触发被摸互动动画 + 随机趣味气泡 |
| **左键拖拽** | 移动小熊猫位置（松手自动边缘吸附） |
| **右键** | 打开菜单（切换状态、设置、退出） |
| **托盘单击** | 显示 / 隐藏小熊猫 |
| **托盘右键** | 打开托盘菜单 |

### 右键菜单功能

- 🐾 查看当前模式与专注时长
- 💻 / 💤 / 🔔 快速切换工作、休息、提醒状态
- ⏱️ 重置工作计时器
- ⚙️ 偏好设置：
  - 设定提醒间隔（1 ~ 180 分钟）
  - 启用 / 关闭提醒提示音
  - 启用 / 关闭屏幕边缘吸附

---

## 📦 打包

### Linux (deb 包)

```bash
./scripts/build_deb.sh
sudo dpkg -i build_deb/spirit-cub_1.0.0_all.deb   # 安装
spirit-cub                                         # 启动
sudo dpkg -r spirit-cub                            # 卸载
```

### Windows (便携 exe)

```bash
pip install pyinstaller
pyinstaller --noconsole --onefile --add-data "assets;assets" main.py
```

生成的 `dist/main.exe` 可直接分发运行。

---

## 🧪 测试

```bash
python3 -m unittest discover tests
```

---

## 📁 项目结构

```
spirit_cub/
├── src/
│   ├── config.py            # 配置管理（跨平台持久化）
│   ├── input_monitor.py     # 键鼠监听与防抖
│   ├── pet_state.py         # 状态机与真实时间戳计时
│   ├── pet_widget.py        # 桌面窗口、拖拽吸附、右键菜单
│   ├── bubble.py            # 漫画气泡组件
│   ├── tray.py              # 系统托盘与桌面通知
│   └── asset_generator.py   # 4x 超采样动画生成器
├── assets/                  # 自动生成的 GIF/PNG 素材
├── scripts/build_deb.sh     # Linux deb 打包脚本
├── packaging/               # deb 打包元数据
├── tests/test_state.py      # 状态机单元测试
├── main.py                  # 启动入口
├── requirements.txt         # Python 依赖
└── plan.md                  # 设计文档
```

---

## ⚙️ 配置文件

配置自动保存在：

| 系统 | 路径 |
|------|------|
| Linux | `~/.config/spirit-cub/config.json` |
| Windows | `%APPDATA%\spirit-cub\config.json` |

可配置项：`pet_width`（窗口大小）、`work_idle_timeout`（空闲判定秒数）、`work_limit_time`（提醒间隔秒数）、`sound_enabled`（提示音）、`tray_notification`（系统通知）、`edge_snap`（边缘吸附）、`reminder_messages`（自定义提醒文案）。
