---
title: 用 CI 把外部仓库挂进 Hugo 站点，而不侵入代码
date: 2026-12-25
description: 不建 submodule、不拷几百个文件，只在 GitHub Actions 构建时把另一个仓库拉到 static/ 下，再给顶栏加一个入口。
author: Tao
categories: [工程实践]
tags: [Hugo, GitHub Pages, CI, OINK]
---

我想把另一个持续更新的资料库（[MIT-6.046J-Algorithms](https://github.com/Tao31415/MIT-6.046J-Algorithms)，约 112 MB、453 个文件，入口是根目录的 `index.html`）完整挂到本站的「算法」栏目下。要求是 notes 仓库本身别背这份体积，也别因为上游更新而反复改 notes 代码。

## 先比较三种做法 {#options}

1. **拷贝进 `static/`**：最直观，但 notes 仓库立刻多出 453 个文件，且每次上游更新都要手工同步。
2. **git submodule**：仓库里只留一个 gitlink，但多出 `.gitmodules`，需要同步固定 commit，本地和 CI 都要记得初始化子模块；上游更新还得 `git submodule update --remote` 再提交一次 gitlink。
3. **CI 构建时拉取**：notes 仓库完全不跟踪这些文件，只在 GitHub Actions 里 checkout 到 `static/algorithms/`，Hugo 构建时原样复制进 `public/`。这是我最想要的效果。

## 关键实现 {#implementation}

在 `.github/workflows/deploy.yml` 的主 Checkout 之后、Hugo 构建之前加两步：

```yaml
- name: Fetch algorithms archive
  uses: actions/checkout@v4
  with:
    repository: Tao31415/MIT-6.046J-Algorithms
    ref: main
    path: static/algorithms
    fetch-depth: 1
- name: Remove nested .git
  run: rm -rf static/algorithms/.git
```

`ref: main` 让构建始终跟随算法仓库的最新分支——它持续更新，但 `index.html` 的结构不变，所以不需要在 notes 里钉死某个 commit。

然后只需两处小改动：

- `hugo.yml` 顶栏菜单加一项 `- { name: 算法, url: algorithms/, weight: 50 }`，指向 `/notes/algorithms/index.html`
- `.gitignore` 加 `/static/algorithms/`，避免本地预览时克隆出来的文件被误提交

## 一个容易踩的坑：删掉嵌套的 .git {#nested-git}

Hugo 会把 `static/` 下的文件原样复制到 `public/`，**包括 `.git`**。我用最小站点验证过：在 `static/sub/.git/HEAD` 放一个文件，构建后 `public/sub/.git/HEAD` 会照常出现。

那个算法仓库的 `.git` pack 约 100 MB，如果不删，既会让 Pages 产物翻倍，也把子仓库的 git 历史一起发布出去了。所以 `Remove nested .git` 这一步不能省。

## 效果与代价 {#tradeoffs}

改动只落在 workflow、菜单配置、`.gitignore` 和文档上，没有新增模板、没有 `.gitmodules`、没有把外部内容复制进 Git 历史；算法仓库保持独立演进，下次 notes 部署时自动带上它的最新 `main`。

代价也很明确：

- 本地 `hugo serve` 不会执行 CI 的拉取步骤，要预览「算法」页得手动克隆一次到 `static/algorithms/` 并删掉 `.git`
- 算法仓库有新提交时不会自动触发 notes 重建，需要推一次 notes 或手动触发 workflow
- 部署产物仍然包含那 112 MB 静态文件，CI 上传时间变长，但仍在 GitHub Pages 的限额内
- 外部 `index.html` 是独立页面，不继承 OINK 的外观预设；其中 7 个以 `/` 结尾的目录链接在 Pages 上会 404（没有目录列表），`.md` 链接以纯文本打开

> [!TIP]
> 如果哪天不需要整库了，把 workflow 里那两步和菜单项删掉即可，notes 仓库不会留下任何残留配置。
