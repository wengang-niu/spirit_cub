#!/usr/bin/env bash
set -e

# 获取脚本所在目录根路径
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

PKG_NAME="spirit-cub"
PKG_VERSION="1.0.0"
BUILD_DIR="$ROOT_DIR/build_deb/${PKG_NAME}_${PKG_VERSION}"

echo "===> 1. 清理旧构建目录..."
rm -rf "$ROOT_DIR/build_deb"
mkdir -p "$BUILD_DIR/DEBIAN"
mkdir -p "$BUILD_DIR/opt/spirit-cub"
mkdir -p "$BUILD_DIR/usr/bin"
mkdir -p "$BUILD_DIR/usr/share/applications"
mkdir -p "$BUILD_DIR/usr/share/icons/hicolor/128x128/apps"

echo "===> 2. 生成最新逐帧动图素材..."
python3 "$ROOT_DIR/src/asset_generator.py"

echo "===> 3. 复制源码及资源到 /opt/spirit-cub..."
cp -r "$ROOT_DIR/src" "$BUILD_DIR/opt/spirit-cub/"
cp -r "$ROOT_DIR/assets" "$BUILD_DIR/opt/spirit-cub/"
cp "$ROOT_DIR/main.py" "$BUILD_DIR/opt/spirit-cub/"

echo "===> 4. 创建 /usr/bin/spirit-cub 启动可执行脚本..."
cat << 'EOF' > "$BUILD_DIR/usr/bin/spirit-cub"
#!/bin/bash
export PYTHONPATH="/opt/spirit-cub:${PYTHONPATH}"
exec /usr/bin/python3 /opt/spirit-cub/main.py "$@"
EOF
chmod +x "$BUILD_DIR/usr/bin/spirit-cub"

echo "===> 5. 配置桌面启动图标与快捷方式..."
cp "$ROOT_DIR/packaging/spirit-cub.desktop" "$BUILD_DIR/usr/share/applications/"
cp "$ROOT_DIR/assets/idle_0.png" "$BUILD_DIR/usr/share/icons/hicolor/128x128/apps/spirit-cub.png"

echo "===> 6. 复制 DEBIAN 控制文件与权限..."
cp "$ROOT_DIR/packaging/control" "$BUILD_DIR/DEBIAN/"
chmod -R 755 "$BUILD_DIR/DEBIAN"

echo "===> 7. 打包构建 deb 文件..."
dpkg-deb --build "$BUILD_DIR" "$ROOT_DIR/build_deb/${PKG_NAME}_${PKG_VERSION}_all.deb"

echo "===> 打包完成: $ROOT_DIR/build_deb/${PKG_NAME}_${PKG_VERSION}_all.deb"
