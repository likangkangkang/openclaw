#!/usr/bin/osascript

# OpenClaw Installer - AppleScript 版本
# 这个版本可以直接打包成 macOS 应用

on run
    -- 显示欢迎对话框
    set welcomeText to "欢迎使用 OpenClaw 安装工具！

这个工具将帮助你：
• 安装 OpenClaw
• 配置 AI 模型（默认千问）
• 配置消息渠道（默认飞书）
• 自动启动服务

点击"继续"开始安装。"
    
    display dialog welcomeText buttons {"取消", "继续"} default button "继续" with icon note with title "OpenClaw Installer"
    
    if button returned of result is "取消" then
        return
    end if
    
    -- 获取安装脚本路径
    set scriptPath to POSIX path of ((path to me as text) & "::")
    set installerScript to scriptPath & "Contents/Resources/installer.sh"
    
    -- 在 Terminal 中运行安装脚本
    tell application "Terminal"
        activate
        do script "bash " & quoted form of installerScript
    end tell
    
    -- 显示提示
    display dialog "安装程序已在终端中启动。

请按照终端中的提示完成安装。" buttons {"好的"} default button "好的" with icon note with title "OpenClaw Installer"
    
end run
