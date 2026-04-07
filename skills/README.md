# Skills 目录结构

## 目录说明

- `builtin/` — 系统内置技能（随 OpenClaw 安装，不要手动修改）
- `user/` — 用户自定义技能（手动创建或从 clawhub 安装）
- `auto-generated/` — 自动生成的技能草稿（由 skilerator.py 生成，需人工审核后移到 user/）

## 技能优先级
project > user > builtin（同名时，项目级覆盖用户级，用户级覆盖内置）

## 新增技能流程
1. 在 auto-generated/ 查看草稿
2. 审核后移到 user/
3. 更新 TOOLS.md 的技能使用记录
