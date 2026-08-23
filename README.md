# NOVA Docs

> The documentation for NOVA — the only copy of it.

Every page NOVA documents lives here as Markdown. Nothing else in the project
holds a second copy: the public site and the agent's own UI both render this
repository, so what you read on the web is what is in these files.

| Repository | What it is |
|------------|------------|
| **nova-docs** (this one) | The documentation |
| [nova-api](https://github.com/nova-ai-sys/nova-api) | The agent and the REST API |
| [nova-frontend](https://github.com/nova-ai-sys/nova-frontend) | The web UI |
| [nova-landing](https://github.com/nova-ai-sys/nova-landing) | The public site, nova.robyn.es |

Read it at **[nova.robyn.es/docs](https://nova.robyn.es/docs)**, or in
`content/` right here.

## Layout

```
content/
├── 01-getting-started/   setup · capabilities · faq
├── 02-core-concepts/     architecture · multi-agent · tools · memory
├── 03-features/          web-search · code-execution · scheduler · mcp · connections
└── 04-reference/         api · tokens · tech-stack
```

The numeric prefix on each directory sets the order its category appears in the
sidebar, so adding a category is a directory name — not a code change.

## Writing a page

Every file opens with frontmatter. All six fields are required:

```markdown
---
title: Scheduled Tasks
slug: scheduler
category: Features
order: 3
icon: Clock
summary: Cron-style automations that run the agent on a schedule.
---

Body starts here. No `# Heading` — the title above becomes the page heading.
```

| Field | What it does |
|-------|-------------|
| `title` | The page heading and its sidebar label |
| `slug` | The URL (`/docs/<slug>`). Must match the filename |
| `category` | The sidebar group. Use one that already exists unless you are adding a group |
| `order` | Position within the category |
| `icon` | A [lucide](https://lucide.dev) icon name, mapped by the reader |
| `summary` | One sentence, shown under the title and as the sidebar tooltip |

Two conventions the renderer depends on:

- **Link between pages as `/docs/<slug>`**, not as a filename. Those links
  navigate inside the site instead of triggering a page load.
- ` ```mermaid ` fences render as diagrams.

## Building the bundle

```bash
python scripts/build_docs_bundle.py --check   # validate, write nothing
python scripts/build_docs_bundle.py           # write dist/docs-bundle.json
```

No dependencies beyond the standard library. `--check` runs on every pull
request, so a page with broken frontmatter fails here rather than vanishing
from the sidebar of every site that renders it.

On a push to `main` the bundle is published to GitHub Pages, and the sites
fetch it from there. Both of them also ship the last bundle they built, so a
reader with no network still gets the documentation.
