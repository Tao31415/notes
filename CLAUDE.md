# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A Chinese-language Hugo-based technical blog using the PaperMod theme. The blog covers topics on algorithms (algo), computer science (cs), development (dev), networking (net), operating systems (os), and source code (src).

## Build Commands

```bash
hugo              # Build site to public/ directory
hugo server      # Start dev server with live reload at http://localhost:1313
hugo server -D    # Start server including draft posts
hugo new content/<section>/<name>.md  # Create new post (e.g., hugo new content/dev/my-post.md)
```

## Architecture

- **Configuration**: `hugo.yaml` - Site config including locale (zh-cn), pagination, theme settings (PaperMod via Hugo modules), menu structure, and Fuse.js search options
- **Content**: `content/` directory organized by category (algo/, cs/, dev/, net/, os/, src/) - each post is a markdown file with frontmatter
- **Theme**: Hugo-PaperMod loaded via `go.mod` module import, not in themes/ directory
- **Output**: `public/` directory (gitignored) - generated static site
- **Archetypes**: `archetypes/default.md` defines the frontmatter template for new posts (title from filename, draft: true)
- **Frontmatter**: Posts should include `tags` and `description` fields alongside the standard `date`, `draft`, `title`

## Key Config Notes

- Chinese locale configured (`locale: zh-cn`, `DateFormat: "2006年1月2日"`)
- Edit links in posts point to GitHub: `https://github.com/<path_to_repo>/content`
- Search uses Fuse.js with keys: title, permalink, summary, content
- Cover images are hidden globally but structured data is maintained

## Agent skills

### Issue tracker

Issues for this repo live in GitHub Issues (`Tao31415/notes`), accessed with the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Five canonical triage roles map to same-named labels: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context repo: one root `GLOSSARY.md` and `docs/adr/`. See `docs/agents/domain.md`.
