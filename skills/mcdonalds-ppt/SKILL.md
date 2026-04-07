# McDonald's PPT Skill

制作符合麦当劳品牌规范的 PowerPoint 演示文稿。

## 触发条件

用户提到：麦当劳 PPT、McDonald's 模版、麦当劳风格幻灯片、按麦当劳模版做 PPT。

## 品牌规范（从官方模版提取）

### 配色系统

| 用途 | 颜色 | Hex |
|------|------|-----|
| 主色 - 金黄（强调色1） | McDonald's Gold | `#FFBC0D` |
| 主色 - 麦当劳红（强调色2） | McDonald's Red | `#DA0003` |
| 背景 - 白 | White | `#FFFFFF` |
| 背景 - 深灰 | Dark Gray | `#878787` |
| 辅助 - 浅灰 | Light Gray | `#BEBEBE` |
| 辅助 - 棕褐 | Tan | `#C2935C` |
| 辅助 - 绿色 | Green | `#95BB46` |
| 辅助 - 紫色 | Purple | `#68639F` |
| 辅助 - 蓝灰 | Blue Gray | `#8E95A1` |
| 链接色 | Link Blue | `#006BAE` |
| 文字 - 黑 | Black | `#000000` |

### 配色禁忌（Do & Don't）

- ❌ 不要使用明显的渐变色
- ❌ 不要在金色背景上使用白色文字
- ❌ 不要在浅色背景上直接使用金色文字（`#FFBC0D`）
- ✅ 确保文字与背景的最小对比度保持在 5:1
- ✅ 金色文字只用于深色（黑/深红）背景

### 字体规范

| 用途 | 中文字体 | 英文字体 | 字号 |
|------|---------|---------|------|
| 页头标题 | 微软雅黑 Bold | Arial Black | 24pt（标题长则换行） |
| 正文 | 微软雅黑 | Calibri | 推荐 14pt，最小 9pt |
| 行高 | 推荐 1.5 倍 | | |

### 幻灯片尺寸

- 宽高比：16:9（标准宽屏）
- 尺寸：33.9cm × 19.1cm

---

## 可用布局模版

从官方模版提取的布局类型：

| 布局名 | 用途 |
|--------|------|
| 标准封面 | 首页，含 MEETING / NAME / DEPARTMENT 占位符 |
| 单行标题 | 标准内容页，顶部单行标题 |
| 双行标题 | 内容较多时用双行标题 |
| 单行标题-Mockup | 含产品/界面展示区域 |
| 单行标题-空白 | 纯内容，无装饰 |
| 单行标题-薯条框 | 带薯条装饰元素的主题页 |
| 单行标题-番茄主题 | 红色主题变体 |
| 单行标题-芝麻主题 | 芝麻/汉堡主题变体 |
| 问答1 / 问答2 | Q&A 页 |
| 致谢1 / 致谢2 / 致谢3 | 结尾致谢页 |
| 完全空白 | 封面变体（含品牌图片背景） |

---

## 制作流程

### Step 1：需求确认

收到 PPT 请求时，先确认：
1. **主题/内容**：PPT 讲什么？
2. **页数**：大概几页？
3. **输出格式**：PPTX 文件 or HTML slides？
4. **特殊要求**：有没有指定用哪个布局变体（薯条/番茄/芝麻主题）？

### Step 2：选择输出方式

**方式 A：PPTX 文件（推荐，最接近官方模版）**
- 使用 `python-pptx` 库生成
- 参考 `references/template_structure.md` 的结构
- 直接可在 PowerPoint 中编辑

**方式 B：HTML Slides（快速预览）**
- 使用 `frontend-slides` skill 生成
- 配色严格遵循麦当劳品牌规范
- 正式提交

### Step 3：生成 PPTX

使用以下 Python 模版骨架：

```python
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

# 麦当劳品牌色
MCD_GOLD = RGBColor(0xFF, 0xBC, 0x0D)    # #FFBC0D
MCD_RED  = RGBColor(0xDA, 0x00, 0x03)    # #DA0003
MCD_BLACK = RGBColor(0x00, 0x00, 0x00)   # #000000
MCD_WHITE = RGBColor(0xFF, 0xFF, 0xFF)   # #FFFFFF
MCD_GRAY  = RGBColor(0x87, 0x87, 0x87)  # #878787

# 字体
FONT_CN = '微软雅黑'
FONT_EN = 'Calibri'
FONT_TITLE_EN = 'Arial Black'

# 幻灯片尺寸（16:9）
SLIDE_WIDTH  = Emu(12192000)  # 33.9cm
SLIDE_HEIGHT = Emu(685800cm

prs = Presentation()
prs.slide_width  = SLIDE_WIDTH
prs.slide_height = SLIDE_HEIGHT

# 使用空白布局
blank_layout = prs.slide_layouts[6]
```

### Step 4：标准页面结构

**封面页：**
- 背景：白色或深色品牌图片
- 顶部：麦当劳 Logo（右上角）
- 中央：大标题（Arial Black / 微软雅黑 Bold，36-48pt）
- 底部：MEETING / DATE / DEPARTMENT / NAME 信息栏
- 底部色条：`#DA0003` 红色横条

**内容页：**
- 顶部标题栏：白底，标题文字黑色，微软雅黑 Bold 24pt
- 标题下方：`#DA0003` 红色细分隔线
- 内容区：正文 14pt，微软雅黑/Calibri
- 右下角：页码
- 底部：品牌标识条（可选）

**数据/图表页：**
- 关键数字用 `#FFBC0D` 金色或 `#DA0003` 红色突出
- 数字字号 ≥ 36pn- 图表配色优先使用品牌色系

**结尾页（致谢/Q&A）：**
- 深色背景（黑色或深红 `#DA0003`）
- 白色大字
- 可加金色 `#FFBC0D` 装饰元素

---

## 注意事项

1. **Logo 使用**：麦当劳 Logo 固定在右上角或左上角，不要随意缩放变形
2. **图片风格**：食物摄影要高饱和度、温暖光线、真实场景
3. **文字密度**：每页 ≤ 3 个要点，标题 ≤ 10 字
4. **对比度**：所有文字与背景对比度 ≥ 5:1
5. **一致性**：同一份 PPT 内，标题字号、颜色、位置保持统一

---

## 参考文件

- `references/template_structure.md` — 官方模版结构详解
- `references/color_palette.md` — 完整配色参考
