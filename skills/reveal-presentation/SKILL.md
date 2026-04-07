---
name: reveal-presentation
description: Create beautiful HTML presentations using Reveal.js. Use when the user asks to make a presentation, slides, demo, or HTML slideshow. Supports animations, code highlighting, grid layouts, and dark theme. Output is a single self-contained HTML file that opens directly in the browser.
---

# Reveal.js Presentation Skill

## Workflow

1. Ask the user for: title, content/outline, author name (optional)
2. Copy `assets/template.html` to the workspace (e.g., `presentation.html`)
3. Replace placeholders and fill in slides based on user content
4. Open the file in the browser via canvas or tell the user to open it locally

## Template Placeholders

| Placeholder | Replace with |
|-------------|-------------|
| `{{TITLE}}` | Presentation title |
| `{{SUBTITLE}}` | Subtitle or tagline |
| `{{AUTHOR}}` | Author name |
| `{{DATE}}` | Date string |

## Slide Patterns

**Title slide** — already in template (first `<section>`)

**Content slide with bullets:**
```html
<section data-transition="slide">
  <h2>标题</h2>
  <ul>
    <li class="fragment">要点（fragment = 逐条出现）</li>
  </ul>
</section>
```

**Two-column grid:**
```html
<section>
  <h2>对比</h2>
  <div class="grid-2">
    <div class="card">左侧内容</div>
    <div class="card">右侧内容</div>
  </div>
</section>
```

**Highlight box:**
```html
<div class="highlight-box">重点内容放这里</div>
```

**Vertical sub-slides** (nested `<section>` inside `<section>`):
```html
<section>
  <section>第一层</section>
  <section>向下翻页</section>
</section>
```

**Code block:**
```html
<pre><code class="language-python" data-trim data-noescape>
your code here
</code></pre>
```

**Big stat card:**
```html
<div class="card">
  <h3 style="color:#7eb8f7; font-size:2em; margin:0;">42%</h3>
  <p style="color:#aaa; font-size:0.7em;">指标说明</p>
</div>
```

## Transitions

Available values for `data-transition`: `slide`, `fade`, `zoom`, `convex`, `concave`, `none`

## Tips

- Use `class="fragment"` on any element to make it appear on click
- Gradient backgrounds: `data-background-gradient="linear-gradient(135deg, #0f0f23, #1a1a3e)"`
- Image background: `data-background-image="url"` on `<section>`
- The template uses CDN links — no install needed, just open the HTML file
