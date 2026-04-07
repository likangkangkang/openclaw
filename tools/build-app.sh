#!/bin/bash

# OpenClaw Installer - macOS App 打包脚本
# 作者: KK & 康康

set -e

# 颜色定义
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}  OpenClaw Installer - macOS App 打包工具${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# 检查是否安装了必要工具
if ! command -v platypus &> /dev/null; then
    echo "❌ 未检测到 Platypus，正在安装..."
    brew install --cask platypus
fi

# 创建临时目录
TEMP_DIR=$(mktemp -d)
APP_NAME="OpenClaw Installer"
APP_DIR="$TEMP_DIR/$APP_NAME.app"

echo "✅ 创建应用包结构..."

# 创建 .app 目录结构
mkdir -p "$APP_DIR/Contents/MacOS"
mkdir -p "$APP_DIR/Contents/Resources"

# 复制安装脚本
cp openclaw-installer.sh "$APP_DIR/Contents/MacOS/installer.sh"
chmod +x "$APP_DIR/Contents/MacOS/installer.sh"

# 创建启动脚本
cat > "$APP_DIR/Contents/MacOS/OpenClaw Installer" << 'EOF'
#!/bin/bash
cd "$(dirname "$0")"

# 在 Terminal 中运行安装脚本
osascript -e 'tell application "Terminal"
    do script "cd \"'"$(dirname "$0")"'\" && ./installer.sh; exit"
    activate
end tell'
EOF

chmod +x "$APP_DIR/Contents/MacOS/OpenClaw Installer"

# 创建 Info.plist
cat > "$APP_DIR/Contents/Info.plist" << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleDevelopmentRegion</key>
    <string>zh_CN</string>
    <key>CFBundleExecutable</key>
    <string>OpenClaw Installer</string>
    <key>CFBundleIdentifier</key>
    <string>com.openclaw.installer</string>
    <key>CFBundleInfoDictionaryVersion</key>
    <string>6.0</string>
    <key>CFBundleName</key>
    <string>OpenClaw Installer</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>1.0.0</string>
    <key>CFBundleVersion</key>
    <string>1</string>
    <key>LSMinimumSystemVersion</key>
    <string>10.13</string>
    <key>NSHighResolutionCapable</key>
    <true/>
    <key>CFBundleIconFile</key>
    <string>AppIcon</string>
</dict>
</plist>
EOF

# 创建简单的图标（使用系统图标）
# 如果有自定义图标，可以替换这里
cp /System/Library/CoreServices/CoreTypes.bundle/Contents/Resources/ExecutableBinaryIcon.icns "$APP_DIR/Contents/Resources/AppIcon.icns" 2>/dev/null || true

echo "✅ 应用包创建完成"

# 移动到当前目录
mv "$APP_DIR" "./OpenClaw Installer.app"

echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}  打包完成！${NC}"
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo "应用位置：./OpenClaw Installer.app"
echo ""
echo "使用方法："
echo "  1. 双击 'OpenClaw Installer.app' 运行"
echo "  2. 或者拖到 Applications 文件夹"
echo ""
echo "分发方法："
echo "  1. 压缩：zip -r OpenClawInstaller.zip 'OpenClaw Installer.app'"
echo "  2. 创建 DMG：hdiutil create -volname 'OpenClaw Installer' -srcfolder 'OpenClaw Installer.app' -ov -format UDZO OpenClawInstaller.dmg"
echo ""
