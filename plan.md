# 桌面宠物 (Spirit Cub - 小熊猫桌面助手)

## 1. 需求与功能规划

### 1.1 核心检测与状态流转
- **输入监听**：通过后台低开销线程监听键盘与鼠标活动（X11/Linux 环境兼容）。
- **工作状态判定**：滑动窗口连续检测，在连续 3 分钟内有键鼠操作即判定为“专注工作”状态；若超过 3 分钟无操作，则判定为“离开/空闲”。
- **久坐/疲劳提醒机制**：累计持续工作达到 45 分钟时，小熊猫主动进入“提醒休息”模式（弹出气泡、伸懒腰、提醒喝水/走动），并在完成休息（如空闲满 5~10 分钟或点击确认）后重置计时器。

### 1.2 形象与状态机系统
- **角色设定**：可爱的小熊猫（Red Panda / Panda Cub），具有大耳朵、毛茸茸尾巴和生动的表情。
- **状态列表**：
  1. `idle`（发呆闲逛）：眨眼、摇尾巴、打哈欠。
  2. `working`（专注工作）：头戴小眼镜或奋笔疾书/疯狂敲键盘。
  3. `resting`（安睡/休息）：趴着睡觉、冒鼻涕呼噜泡泡。
  4. `reminding`（提醒休息）：跳跃挥手、举起茶杯/胡萝卜、气泡提示语。
- **窗口特性**：
  - 无边框、窗口置顶、背景透明通道（RGBA）。
  - 支持鼠标左键自由拖拽位置。
  - 右键上下文菜单：强制休息、重置计时、状态切换、关于、退出。
  - 托盘图标集成（Tray Icon），方便隐藏或快速控制。

### 1.3 资源生成方案
- 内置自动化素材生成管线（Pillow 渲染超精细 128x128 RGBA 逐帧 PNG / GIF），免去外部找图与版权困扰，同时支持开放式资源目录，后续用户可自由替换 `assets/` 帧序列。

### 1.4 Linux 打包与分发 (deb)
- 遵循 Debian 打包标准目录体系：
  - `/opt/spirit-cub/`：应用程序核心与资源
  - `/usr/bin/spirit-cub`：启动脚本
  - `/usr/share/applications/spirit-cub.desktop`：桌面快捷方式与自启动配置
  - `/usr/share/icons/hicolor/scalable/apps/spirit-cub.png`：系统图标
- 提供一键构建脚本 `build_deb.sh`。

---

## 2. 工程目录结构

```
spirit_cub/
├── assets/                  # 逐帧图片素材 (idle, working, resting, reminding)
├── src/
│   ├── __init__.py
│   ├── config.py            # 全局配置参数 (阈值、提醒间隔、尺寸)
│   ├── input_monitor.py     # 键盘鼠标监听模块 (pynput 异步监听)
│   ├── pet_state.py         # 状态机与工作/休息倒计时逻辑
│   ├── pet_widget.py        # PyQt5 无边框透明桌面常驻窗口 & 拖拽 & 菜单
│   ├── tray.py              # 系统托盘管理
│   └── asset_generator.py   # 自动生成精美小熊猫逐帧动画
├── scripts/
│   ├── generate_assets.py   # 素材生成可执行入口
│   └── build_deb.sh         # .deb 安装包自动化构建脚本
├── debian/                  # Debian 打包元数据 (control, postinst 等)
├── main.py                  # 启动入口
├── plan.md                  # 设计方案与执行计划
└── README.md                # 使用说明
```

---

## 3. 详细执行计划

- [x] **步骤 1：优化需求方案与设计文档**（完善 plan.md）
- [x] **步骤 2：生成小熊猫逐帧动图素材生成器** (`src/asset_generator.py`)
  - 渲染生成 `idle`（发呆摇尾眨眼）、`working`（敲键盘小爪子舞动）、`resting`（趴睡呼吸冒泡）、`reminding`（提醒站立挥手喝水）逐帧序列。
- [x] **步骤 3：编写底层监控与状态机** (`src/input_monitor.py` & `src/pet_state.py`)
  - 健壮的 pynput 监听，防崩溃与事件统计。
  - 3分钟活动判定滑动逻辑与45分钟工作疲劳逻辑。
- [x] **步骤 4：编写 PyQt5 桌面宠物主界面** (`src/pet_widget.py` & `src/tray.py`)
  - 异形透明窗口、物理拖拽吸附、对话气泡组件、系统托盘。
- [x] **步骤 5：本地全流程联调与运行测试**
  - 验证键鼠感知、状态切换、动画流畅度及单元测试全部通过。
- [x] **步骤 6：构建 Debian (.deb) 安装包与部署测试**
  - 编写 control、desktop 入口并打包测试出 `build_deb/spirit-cub_1.0.0_all.deb`。
