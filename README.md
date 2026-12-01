# Spirit Cub (桌面小熊猫助手) 🐾

生动活泼的桌面常驻小熊猫宠物，贴心陪伴您的工作并提供健康作息提醒。

---

## 🌟 核心特性

1. **智能工作/休息感知**：
   - 后台静默监听键盘与鼠标输入。
   - **工作判定**：连续 3 分钟内有操作，小熊猫进入专注工作状态（小爪子快速打字敲键盘、笔记本屏幕微光闪烁）。
   - **休息判定**：若连续超过 3 分钟无任何键鼠操作，小熊猫判定您已离开工位休息，自动横卧趴下安睡、冒呼噜泡泡（Zzz）。
2. **45 分钟健康提醒**：
   - 累计持续工作达到 45 分钟时，小熊猫主动进入跳跃招手、举水杯提醒休息模式，并弹出温馨提示气泡，提醒您站立走动、喝水、眺望远方。
3. **生动灵活的桌面常驻体验**：
   - 基于 PyQt5 实现异形透明悬浮窗口，置顶显示。
   - 鼠标左键随心拖拽到屏幕任意角落，点击与小熊猫趣味互动。
   - 附带右键上下文菜单与系统托盘图标，可随时手动切换模式、重置计时或隐藏。
4. **Debian/Ubuntu 一键安装与打包 (deb)**：
   - 提供标准 `.deb` 安装包，开箱即用。

---

## 🚀 快速启动（源码运行）

```bash
# 1. 运行桌面小熊猫
python3 main.py
```

*提示：如需测试快速提醒（短时间触发），可开启环境变量：*
```bash
DEBUG_SHORT_INTERVALS=1 python3 main.py
```

---

## 📦 构建与安装 DEB 包

### 1. 一键打包
```bash
chmod +x scripts/build_deb.sh
./scripts/build_deb.sh
```
打包成功后，deb 安装包生成在 `build_deb/spirit-cub_1.0.0_all.deb`。

### 2. 安装与卸载
```bash
# 安装
sudo dpkg -i build_deb/spirit-cub_1.0.0_all.deb
# 若缺少依赖可执行: sudo apt-get -f install

# 启动
spirit-cub

# 卸载
sudo dpkg -r spirit-cub
```

---

## 🛠️ 项目目录结构

```
spirit_cub/
├── assets/                  # 逐帧图片与 GIF 动图 (待机、打字工作、安睡、提醒)
├── src/
│   ├── asset_generator.py   # 小熊猫逐帧图像生成器 (Pillow 算法精绘)
│   ├── bubble.py            # 桌面对话/提醒气泡窗口
│   ├── config.py            # 时间阈值与全局配置
│   ├── input_monitor.py     # 键盘鼠标事件后台监听 (pynput)
│   ├── pet_state.py         # 状态机与工作/休息倒计时逻辑
│   ├── pet_widget.py        # PyQt5 异形透明主窗口与鼠标拖拽/交互
│   └── tray.py              # 系统托盘集成
├── packaging/
│   ├── control              # Debian control 元数据
│   └── spirit-cub.desktop   # 桌面图标与启动项
├── scripts/
│   └── build_deb.sh         # .deb 自动化构建打包脚本
├── tests/
│   └── test_state.py        # 状态机与时间流转单元测试
├── main.py                  # 启动入口
└── plan.md                  # 设计规划方案
```
