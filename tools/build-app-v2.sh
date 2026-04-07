#!/bin/bash

# OpenClaw Installer - macOS App 打包脚本 v2
# 使用原生方式打包，不依赖第三方工具

set -e

# 颜色定义
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}  OpenClaw Installer - macOS App 打包工具 v2${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# 应用名称和标识
APP_NAME="OpenClaw Installer"
BUNDLE_ID="com.openclaw.installer"
VERSION="1.0.0"

# 创建应用包结构
echo -e "${BLUE}📦 创建应用包结构...${NC}"
APP_DIR="./$APP_NAME.app"

# 清理旧的应用包
if [ -d "$APP_DIR" ]; then
    rm -rf "$APP_DIR"
fi

# 创建目录结构
mkdir -p "$APP_DIR/Contents/MacOS"
mkdir -p "$APP_DIR/Contents/Resources"

# 复制安装脚本
echo -e "${BLUE}📄 复制安装脚本...${NC}"
cp openclaw-installer.sh "$APP_DIR/Contents/Resources/installer.sh"
chmod +x "$APP_DIR/Contents/Resources/installer.sh"

# 创建启动器脚本
echo -e "${BLUE}🚀 创建启动器...${NC}"
cat > "$APP_DIR/Contents/MacOS/$APP_NAME" << 'LAUNCHER_EOF'
#!/bin/bash

# 获取资源目录
RESOURCES_DIR="$(dirname "$0")/../Resources"
INSTALLER_SCRIPT="$RESOURCES_DIR/installer.sh"

# 在新的 Terminal 窗口中运行安装脚本
osascript <<EOF
tell application "Terminal"
    activate
    do script "cd '$RESOURCES_DIR' && bash '$INSTALLER_SCRIPT'; echo ''; echo '按任意键关闭窗口...'; read -n 1"
end tell
EOF
LAUNCHER_EOF

chmod +x "$APP_DIR/Contents/MacOS/$APP_NAME"

# 创建 Info.plist
echo -e "${BLUE}📋 创建 Info.plist...${NC}"
cat > "$APP_DIR/Contents/Info.plist" << PLIST_EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleDevelopmentRegion</key>
    <string>zh_CN</string>
    <key>CFBundleExecutable</key>
    <string>$APP_NAME</string>
    <key>CFBundleIdentifier</key>
    <string>$BUNDLE_ID</string>
    <key>CFBundleInfoDictionaryVersion</key>
    <string>6.0</string>
    <key>CFBundleName</key>
    <string>$APP_NAME</string>
    <key>CFBundleDisplayName</key>
    <string>OpenClaw 安装工具</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>$VERSION</string>
    <key>CFBundleVersion</key>
    <string>1</string>
    <key>LSMinimumSystemVersion</key>
    <string>10.13</string>
    <key>NSHighResolutionCapable</key>
    <true/>
    <key>CFBundleIconFile</key>
    <string>AppIcon</string>
    <key>LSApplicationCategoryType</key>
    <string>public.app-category.developer-tools</string>
</dict>
</plist>
PLIST_EOF

# 创建图标（使用系统图标）
echo -e "${BLUE}🎨 设置图标...${NC}"
# 使用系统的安装器图标
if [ -f "/System/Library/CoreServices/Installer.app/Contents/Resources/Installer.icns" ]; then
    cp "/System/Library/CoreServices/Installer.app/Contents/Resources/Installer.icns" "$APP_DIR/Contents/Resources/AppIcon.icns"
else
    # 备用图标
    cp "/System/Library/CoreServices/CoreTypes.bundle/Contents/Resources/ExecutableBinaryIcon.icns" "$APP_DIR/Contents/Resources/AppIcon.icns" 2>/dev/null || true
fi

# 设置权限
echo -e "${BLUE}🔐 设置权限...${NC}"
chmod -R 755 "$APP_DIR"

echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}✅ 应用包创建完成！${NC}"
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${BLUE}📍 应用位置：${NC}./$APP_NAME.app"
echo ""
echo -e "${BLUE}🧪 测试应用：${NC}"
echo "   open '$APP_NAME.app'"
echo ""
echo -e "${BLUE}📦 创建分发包：${NC}"
echo ""
echo "   ${YELLOW}方式 1: ZIP 压缩包${NC}"
echo "   zip -r OpenClawInstaller.zip '$APP_NAME.app'"
echo ""
echo "   ${YELLOW}方式 2: DMG 镜像（推荐）${NC}"
echo "   hdiutil create -volname 'OpenClaw Installer' \\"
echo "     -srcfolder '$APP_NAME.app' \\"
echo "     -ov -format UDZO \\"
echo "     OpenClawInstaller.dmg"
echo ""
echo -e "${BLUE}📤 上传分发：${NC}"
echo "   - GitHub Releases"
echo "   - 自己的服务器"
echo "   - 云存储（阿里云OSS、腾讯云COS等）"
echo ""
