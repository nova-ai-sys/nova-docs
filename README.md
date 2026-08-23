<div align="center">

<img src=".github/nova-logo.png" alt="NOVA logo" width="160" />

# NOVA Docs

The documentation for **Neural Orchestration & Virtual Agent** — the only copy of it

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Follow-0A66C2?style=for-the-badge&logo=linkedin)](https://www.linkedin.com/in/thisisrobyn)
[![GitHub](https://img.shields.io/badge/GitHub-Follow-181717?style=for-the-badge&logo=github)](https://github.com/thisisrobyn)
[![Stars](https://img.shields.io/github/stars/nova-ai-sys/nova-docs?style=for-the-badge&color=f59e0b)](https://github.com/nova-ai-sys/nova-docs/stargazers)

</div>

## What this is

Every page NOVA documents, as Markdown. Nothing else in the project holds a
second copy: the public site and the agent's own UI both render this
repository, so what you read on the web is what is in these files.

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

The number on each folder sets the order its category appears in the sidebar,
so adding a category is a folder name — not a code change.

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
| `category` | The sidebar group |
| `order` | Position within the category |
| `icon` | A [lucide](https://lucide.dev) icon name |
| `summary` | One sentence, shown under the title |

Two rules the renderer depends on:

- **Link between pages as `/docs/<slug>`**, not as a filename. Those links stay
  inside the site.
- ` ```mermaid ` fences render as diagrams.

## Building the bundle

```bash
python scripts/build_docs_bundle.py --check   # validate, write nothing
python scripts/build_docs_bundle.py           # write dist/docs-bundle.json
```

No dependencies beyond the standard library. `--check` runs on every pull
request, so a broken page fails here rather than vanishing from the sidebar of
every site that renders it.

On a push to `main` the bundle is published to GitHub Pages and the sites fetch
it from there. Both also ship the last bundle they built, so a reader with no
network still gets the documentation.

## The rest of NOVA

| Repository | What it is |
|------------|------------|
| [nova-api](https://github.com/nova-ai-sys/nova-api) | The agent and the REST API |
| [nova-frontend](https://github.com/nova-ai-sys/nova-frontend) | The web UI |
| [nova-landing](https://github.com/nova-ai-sys/nova-landing) | The public site |

## License

MIT

---

<div align="center">
  Made with ❤️ by <a href="https://robyn.es">ROBYN</a>
</div>
