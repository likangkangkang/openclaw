# OpenClaw Installer - macOS App 打包指南

## 方案选择

我为你准备了两种打包方案：

### 方案 1: 使用 Platypus（推荐）⭐

**优点：**
- 简单快速，一键打包
- 自动处理权限和签名
- 生成标准的 .app 文件

**步骤：**

1. **安装 Platypus**
   ```bash
   brew install --cask platypus
   ```

2. **打开 Platypus**
   - 在 Applications 中找到 Platypus
   - 或命令行运行：`open -a Platypus`

3. **配置应用**
   - **App Name**: OpenClaw Installer
   - **Script Type**: Shell
   - **Script Path**: 选择 `openclaw-installer.sh`
   - **Interface**: Text Window（文本窗口）
   - **勾选**: Run in Terminal（在终端运行）
   - **勾选**: Remain running after execution（执行后保持运行）

4. **创建应用**
   - 点击 "Create App"
   - 选择保存位置
   - 完成！

---

### 方案 2: 手动打包

**优点：**
- 完全自定义
- 不需要额外工具

**步骤：**

1. **运行打包脚本**
   ```bash
   cd /Users/mcdadmin/.openclaw/workspace/tools
   bash build-app.sh
   ```

2. **生成的文件**
   - `OpenClaw Installer.app` - 可直接运行的应用

3. **测试应用**
   ```bash
   open "OpenClaw Installer.app"
   ```

---

## 分发方式

### 方式 1: ZIP 压缩包

```bash
cd /Users/mcdadmin/.openclaw/workspace/tools
zip -r OpenClawInstaller.zip "OpenClaw Installer.app"
```

**优点：**
- 文件小，下载快
- 兼容性好

**使用：**
- 用户下载后解压
- 双击 .app 运行

---

### 方式 2: DMG 镜像（推荐）⭐

```bash
cd /Users/mcdadmin/.openclaw/workspace/tools

# 创建 DMG
hdiutil create -volname "OpenClaw Installer" \
  -srcfolder "OpenClaw Installer.app" \
  -ov -format UDZO \
  OpenClawInstaller.dmg
```

**优点：**
- 专业的 macOS 分发方式
- 可以自定义背景和布局
- 用户体验好

**使用：**
- 用户下载 DMG
- 双击挂载
- 拖拽到 Applications 或直接运行

---

### 方式 3: PKG 安装包

```bash
# 创建 PKG（需要 pkgbuild）
pkgbuild --root "OpenClaw Installer.app" \
  --identifier com.openclaw.installer \
  --version 1.0.0 \
  --install-location /Applications \
  OpenClawInstaller.pkg
```

**优点：**
- 可以自动安装到 Applications
- 支持卸载
- 企业级分发

---

## 美化 DMG（可选）

如果想要更专业的 DMG，可以这样做：

1. **创建临时 DMG**
   ```bash
   hdiutil create -size 100m -fs HFS+ -volname "OpenClaw Installer" temp.dmg
   hdiutil attach temp.dmg
   ```

2. **复制文件**
   ```bash
   cp -R "OpenClaw Installer.app" "/Volumes/OpenClaw Installer/"
   ```

3. **自定义外观**
   - 打开 Finder，进入挂载的卷
   - 设置背景图片
   - 调整图标位置
   - 创建 Applications 快捷方式

4. **转换为只读 DMG**
   ```bash
   hdiutil detach "/Volumes/OpenClaw Installer"
   hdiutil convert temp.dmg -format UDZO -o OpenClawInstaller.dmg
   rm temp.dmg
   ```

---

## 代码签名（可选）

如果你有 Apple Developer 账号，可以签名应用：

```bash
# 签名应用
codesign --force --deep --sign "Developer ID Application: Your Name" \
  "OpenClaw Installer.app"

# 公证应用（需要上传到 Apple）
xcrun notarytool submit OpenClawInstaller.dmg \
  --apple-id your@email.com \
  --password your-app-specific-password \
  --team-id YOUR_TEAM_ID
```

**好处：**
- 用户打开时不会看到"未验证的开发者"警告
- 更专业、更可信

---

## 快速开始

**最简单的方式（推荐新手）：**

1. 安装 Platypus
   ```bash
   brew install --cask platypus
   ```

2. 打开 Platypus，配置并创建应用

3. 压缩分发
   ```bash
   zip -r OpenClawInstaller.zip "OpenClaw Installer.app"
   ```

**专业方式（推荐分发）：**

1. 运行打包脚本
   ```bash
   cd /Users/mcdadmin/.openclaw/workspace/tools
   bash build-app.sh
   ```

2. 创建 DMG
   ```bash
   hdiutil create -volname "OpenClaw Installer" \
     -srcfolder "OpenClaw Installer.app" \
     -ov -format UDZO \
     OpenClawInstaller.dmg
   ```

3. 分发 DMG 文件

---

## 文件清单

```
tools/
├── openclaw-installer.sh      # 安装脚本（核心）
├── build-app.sh               # 打包脚本
├── installer.applescript      # AppleScript 版本
└── README-packaging.md        # 本文档
```

---

## 下一步

1. 选择一个打包方.app 或 .dmg
3. 测试安装流程
4. 分发给用户

需要帮助？随时问我！
