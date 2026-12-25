# Tao 的笔记

> Code is cheap, show me your agent!

个人站点，基于 [Hugo](https://gohugo.io/) 与 [OINK](https://oink.pgsty.com/) 主题构建，部署在 GitHub Pages：<https://tao31415.github.io/notes/>。

默认 Slate 风格，支持深色模式与六套外观预设（Paper / Slate / GitHub / Ink / News / Terminal）、本地全文搜索、每页 Markdown 输出与 `llms.txt`，公式由 KaTeX 在构建期渲染（无需前端脚本）。

## 本地预览与构建

需要 **Hugo 0.172.4**（与 OINK v1.9.1 兼容；0.173.0 会导致模板报错）和 **Go**。

```bash
# 预览（使用独立输出目录，避免污染 public/）
hugo serve -d /tmp/hugo-dev
# 打开 http://localhost:1313/notes/

# 生产构建与告警检查
export GOWORK=off HUGO_MODULE_WORKSPACE=off
hugo --cleanDestinationDir --gc --minify --environment production --printPathWarnings
```

> 提示：不要同时运行 `hugo serve` 与生产构建；两者共用 `public/` 时会混写开发态与生产态 HTML，导致旧文章样式丢失。

「算法」栏目的内容来自 [MIT-6.046J-Algorithms](https://github.com/Tao31415/MIT-6.046J-Algorithms)，由 CI 在构建时拉取到 `static/algorithms/`。本地已有该仓库时，不需要复制或软链接到 `static/`，用仓库内已备好的本机配置 `hugo.local.yml`（已 gitignore）直接挂载即可：

```bash
hugo serve --config hugo.yml,hugo.local.yml -d /tmp/hugo-dev
```

若没有本地仓库，也可手动克隆一次：`git clone --depth 1 https://github.com/Tao31415/MIT-6.046J-Algorithms.git static/algorithms && rm -rf static/algorithms/.git`。

## 目录结构

```text
.
├── hugo.yml                   # 站点配置（OINK 模块、Goldmark、菜单、外观、输出）
├── go.mod / go.sum            # 固定 github.com/pgsty/oink v1.9.1
├── data/home/zh.yaml          # 首页 Hero 与最新文章卡片配置
├── content/
│   ├── blog/                  # 博客栏目（新文章放这里）
│   ├── notes/                 # Docs 阅读外壳（长期笔记，暂未进顶栏）
│   ├── dev/                   # 历史文章归档
│   └── about.md               # 关于页
├── layouts/_partials/         # 站点自有扩展（最新文章分区、KaTeX 兼容覆盖）
├── static/                    # favicon 图标
└── .github/workflows/deploy.yml
```

## 写新文章

在 `content/blog/` 下新建 `.md` 文件，例如 `content/blog/my-post.md`：

```markdown
---
title: 文章标题
date: 2026-12-25
description: 一句话导语
categories: [工程实践]
tags: [后端, 数据库]
---

## 小节标题 {#section-id}

正文……
```

- URL 为 `/notes/blog/my-post/`；索引、侧栏、搜索索引、`llms.txt` 与首页「最近写了什么」卡片都会自动生成，无需额外登记。
- `type: blog` 与 `author: Tao` 由 `content/blog/_index.md` 继承；未发布内容可加 `draft: true`。
- 数学公式用 `$$…$$`（块级）或 `\(…\)`（行内），旧文的 `$…$` 也兼容；公式中的中文请写进 `\text{…}`。
- 想要卡片封面，在 front matter 写 `images: [/images/xxx.webp]`。

## 发布

推送到 `main` 即触发 `.github/workflows/deploy.yml`：使用 Hugo 0.172.4 与稳定版 Go 构建，并自动部署到 GitHub Pages。

Agent 协作约束与站点自有扩展说明见 [AGENTS.md](AGENTS.md)。
