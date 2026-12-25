# AGENTS.md

本仓库是独立的 Hugo 站点（Tao 的笔记），使用 OINK 主题，部署在 GitHub Pages：<https://tao31415.github.io/notes/>。面向 AI Agent 的约束与站点自有代码说明如下。

## 环境约束（务必先读）

- **Hugo 必须用 0.172.4**。OINK v1.9.1 依赖 Hugo 0.172 的内部模板字段；Homebrew 的 Hugo 0.173.0 会报 `.File.FileInfo.Meta.Module` / `.Current.PathSpec.BaseFs.StaticFs` 相关错误。本机已把 0.172.4 放在 `~/.local/bin/hugo`（PATH 最前），CI 也在 `.github/workflows/deploy.yml` 固定 `HUGO_VERSION: 0.172.4`。
- **不要同时运行 `hugo serve` 与生产构建**。Hugo 0.172 的 serve 会把带 livereload 的开发态 HTML 写进 `public/`，其中 CSS 指向未发布的 `/notes/css/main.css`，与生产构建的指纹化 CSS 混在一起会让部分页面完全无样式。
  - 预览：`hugo serve -d /tmp/hugo-dev`（独立输出目录，地址 <http://localhost:1313/notes/>）
  - 构建：`export GOWORK=off HUGO_MODULE_WORKSPACE=off; hugo --cleanDestinationDir --gc --minify --environment production --printPathWarnings`
  - 不要把 `HUGO_MODULE_REPLACEMENTS` 设为空字符串；空值会让 Hugo 报 `invalid module.replacements`。
- 主题版本固定在 `go.mod` / `go.sum` 的 `github.com/pgsty/oink v1.9.1`，不跟踪 `main`。构建前可用 `hugo mod graph | grep github.com/pgsty/oink` 核对。
- 「算法」「启动动画」「JVM 动画」栏目不进入本仓库：CI 在构建前用 `actions/checkout` 分别把 `Tao31415/MIT-6.046J-Algorithms`、`Tao31415/boot-animation`、`Tao31415/jvm-animation` 的 `main` 浅克隆到 `static/algorithms/`、`static/boot-animation/`、`static/jvm-animation/`，并删除嵌套 `.git`（否则 Hugo 会把 `.git` 复制进 `public/`）；两个动画仓库只保留 `index.html`、`css/`、`js/` 运行时文件，不把 `panim/`、`tools/`、`test/` 等开发产物带进 Pages。后两个动画仓库也是 `Tao` 主仓库在 `src/boot-animation`、`src/jvm-animation` 的 git submodule，页面顶部均有「← 返回笔记主页」导航条（`href="../"` 指向 `/notes/`）。本地预览用 `hugo.local.yml`（已 gitignore）通过 `module.mounts` 挂载本机仓库，命令为 `hugo serve --config hugo.yml,hugo.local.yml -d /tmp/hugo-dev`；不要直接把仓库软链接到 `static/`，Hugo 不会跟随 `static/` 下的软链接。

## 目录结构

| 路径 | 作用 |
| --- | --- |
| `hugo.yml` | 唯一站点配置：中文单语言、Goldmark（含数学 passthrough）、Slate 预设、深色模式、搜索、输出格式、OINK 模块导入 |
| `go.mod` / `go.sum` | 固定 OINK v1.9.1 |
| `data/home/zh.yaml` | 数据驱动首页：`hero` + 一行三卡的 `projects` 分区 + 自定义 `latest-posts` 分区 |
| `content/blog/` | 博客栏目（`_index.md` 定义 `type: blog` 与 `cascade`）；新文章放这里 |
| `content/notes/` | Docs 阅读外壳栏目，当前仅保留 `_index.md`（顶栏未显示） |
| `content/dev/` | 历史文章归档（`sidebar_root_for: self`，`type: blog`，卡片索引） |
| `content/about.md` | 关于页（顶栏未显示，首页卡片也未显示） |
| `content/_index.md` | 首页入口，仅标题与描述 |
| `static/` | `favicon.ico`、`favicon-32x32.png`、`apple-touch-icon.png` |
| `layouts/_partials/` | **站点自有代码**，见下节 |
| `.github/workflows/deploy.yml` | GitHub Pages 自动构建与部署（push 到 `main`） |

`.gitignore` 排除 `public/`、`resources/`、`.hugo_build.lock`、`.hugo_cache/`、`go.work*`、`.DS_Store` 及 CI 拉取的 `static/{algorithms,boot-animation,jvm-animation,unkernel}/`，不要提交这些产物。

## 站点自有扩展（非主题代码）

以下文件是本站点编写/覆盖的代码，升级 OINK 时需要复核，不要当成主题文件直接丢弃：

1. `layouts/_partials/landing/sections/latest-posts.html`
   - 由 `data/home/zh.yaml` 中 `sections` 的 `partial: landing/sections/latest-posts.html` 调用。
   - 从 `content/blog/` 按 `date` 倒序取最新 N 篇（默认 3，排除草稿），组装 `items` 后复用 OINK 的 `landing/sections/cards.html` 渲染；无文章时不输出整个分区。
   - 可调参数在 `data/home/zh.yaml` 的 `latest-posts` 键：`eyebrow`、`title`、`columns`、`limit`、`section`。
2. `layouts/_partials/scripts/math.html`
   - 从 OINK v1.9.1 同名 partial 复制并覆盖，给 `transform.ToMath` 增加 `"strict" "ignore"` 与 `"throwOnError" false`。
   - 原因：`content/dev/` 旧文中的 TeX 含全角中文标点、`\boldsymbol` 无花括号作下标等简写，KaTeX 严格模式会报 100+ 告警并回退为源码；放宽后 0 告警且构建期渲染为 KaTeX HTML/MathML。
3. `layouts/_partials/landing/sections/projects.html` + `layouts/_partials/landing/sections/projects/visual.html` + `assets/css/project.css`
   - 由 `data/home/zh.yaml` 中 `sections` 的 `partial: landing/sections/projects.html` 调用，桌面端一行三张入口卡，分别指向 `/notes/algorithms/`、`/notes/boot-animation/`、`/notes/jvm-animation/`，无大 section 标题。
   - `visual.html` 按 `visual` 字段输出三张纯 SVG/CSS 动态图：最短路（流动虚线、脉冲光点、节点扩散环）、Linux 0.11 启动（阶段流水线、扫描光束、内存分段、VGA 打字终端）、JVM 运行（类装载、G1 堆区域、字节码 PC 步进、JNI 与控制台）。无外部脚本或 CDN，遵循 `prefers-reduced-motion`。文案、顺序与链接在 `data/home/zh.yaml` 的 `projects.items` 中调整；样式在 `assets/css/project.css`（OINK 会自动在主题样式表之后加载）。

## 关键配置决策

- `markup.goldmark.extensions.passthrough`：Hugo 不继承主题 `markup`。开启块级 `$$…$$` / `\[…\]` 与行内 `\(…\)` / `$…$`（`$…$` 专为兼容旧文，`\(…\)` 为 OINK 推荐写法）。
- `params.ui.sidebar_root_menu: false`：隐藏左侧栏分区下拉切换器；侧栏标题通过各栏目 `_index.md` 的 `sidebar_root_for: self` 随博客/归档变化。
- `disableKinds: [RSS]` + `outputs.section` 去掉 `RSS`：全站关闭 RSS 与博客索引的 RSS 按钮。
- `params.ui.preset: slate`，`preset_menu: [paper, slate, github, ink, news, terminal]`，`dark_mode: true`。
- `params.offline_search: true`（`offline_search_index: content`）；`outputs` 为每个页面产出 `.md`、首页产出 `llms.txt`。
- 顶栏菜单为「博客 / 归档 / 算法 / GitHub」；「关于」「笔记」从菜单移除，页面文件与 `content/notes/` 外壳仍保留。「算法」菜单项 `url: algorithms/` 指向 CI 拉取的 `static/algorithms/index.html`。

## 新增博客文章

放在 `content/blog/<name>.md`（或 `content/blog/<group>/<name>.md`），URL 为 `/notes/blog/<name>/`。`type: blog` 与 `author: Tao` 由 `content/blog/_index.md` 的 `cascade` 继承，无需在单篇重复写。

```markdown
---
title: 文章标题
date: 2026-12-25
description: 一句话导语
categories: [工程实践]
tags: [后端, 数据库]
---

## 小节 {#section-id}

正文……
```

- `date` 决定排序；草稿用 `draft: true`（预览需 `hugo serve -D -d /tmp/hugo-dev`）。
- 标题建议写显式 `{#id}` 锚点；公式用 `$$…$$` / `\(…\)`，公式内中文文字放 `\text{…}`。
- 卡片封面：front matter 加 `images: [/images/xxx.webp]`，或用页面包内文件名含 `featured` / `cover` 的图片。
- 无需手工登记索引、侧栏、搜索或 `llms.txt`；首页最新 3 篇卡片也会自动更新。

### 图片与页面包 {#images}

单篇文章的本地图片用**页面包**：建 `content/blog/<name>/index.md`，把图片放在同一目录，Markdown 里用相对文件名引用：

```text
content/blog/my-post/
├── index.md
├── architecture.webp
└── featured.webp        # 可选封面
```

```markdown
![架构图](architecture.webp)
{caption="请求从网关进入缓存层"}
```

- 页面包图片能被 OINK 读出固有尺寸（写入 `width`/`height` 避免跳版）、懒加载，并支持 `{caption=}`、`{width=}`、`{command="Fit" options="600x300"}` 等块级属性行（本站 `hugo.yml` 已打开所需 Goldmark 选项）。
- 多页共用或需构建期处理的图放 `assets/images/...`，写 `![…](images/...)`；不需要处理的大图、下载物放 `static/images/...`，写 `![…](/images/...)`（主题量不到尺寸，必要时补 `width`/`height`）。尽量不用远程 URL，构建期不会下载或处理。
- 始终填写替代文字 `![替代文字](...)`，只有纯装饰图才留空。
- 封面图取 `images:` 第一项，或页面包内文件名含 `featured` / `cover`（其次 `thumbnail`）的图片；单篇不显示封面写 `images: []`。

### 数学公式与 Mermaid {#math-and-mermaid}

- 数学公式推荐 `$$…$$` 或 `\[…\]`（块级）、`\(…\)`（行内）；旧文的 `$…$` 行内也兼容。公式中的中文说明放进 `\text{…}`，避免全角标点与 `\boldsymbol` 不带花括号作下标等 KaTeX 不兼容写法。
- `hugo.yml` 已开启 Goldmark `extensions.passthrough`；`layouts/_partials/scripts/math.html` 是站点自有覆盖，给 `transform.ToMath` 加了 `"strict" "ignore"` 与 `"throwOnError" false`，使旧文里的不规范 TeX 也能渲染而非整段回退为源码。
- **构建 0 告警不代表公式都正确**：宽松模式下 KaTeX 把解析错误渲染成红色的 `<span class="katex-error" title="ParseError: …">`。发布前必须检查产物：

  ```bash
  hugo --cleanDestinationDir --gc --minify --environment production --printPathWarnings
  grep -rlo 'katex-error' public --include='*.html'   # 应为空；有则列出文件
  grep -rlo 'td-math-fallback' public --include='*.html' # 应为空
  ```

  也可在浏览器里搜红色错误文本，或核对含公式页面是否生成了 `katex` 节点。
- Mermaid 用 ` ```mermaid ` 围栏，主题内置本地 `mermaid.min.js`，进入视口时按需加载并渲染 SVG（跟随深浅色重绘，无需 CDN）。需要 JavaScript；禁用 JS、打印、Markdown 与 RSS 输出显示源码块。检查时确认 HTML 含 `td-diagram--mermaid` 与 `data-td-mermaid-config`，并在浏览器滚动到图表处确认 `.td-diagram__stage` 内出现 `<svg>`。

## 参考

OINK 建站技能与文档：<https://oink.pgsty.com/skill.zh.md>、<https://oink.pgsty.com/zh/docs/>。
