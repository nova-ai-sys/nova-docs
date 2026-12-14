# NOVA Docs — Claude Code Instructions

The documentation for NOVA, and the only copy of it. The public site
(`nova-landing`) and the agent's own UI (`nova-frontend`) both render this
repository, so a change here reaches both.

## Layout

```
nova-docs/
├── content/
│   ├── 01-getting-started/   setup · models · capabilities · faq · whats-new
│   ├── 02-core-concepts/     architecture · multi-agent · tools · brain · memory
│   ├── 03-features/          projects · personalisation · review · connections · scheduler · web-search · code-execution · mcp
│   └── 04-reference/         api · configuration · tokens · tech-stack
└── scripts/build_docs_bundle.py   # content/ -> dist/docs-bundle.json
```

The numeric directory prefix fixes the category order in the sidebar.

## Rules for editing content

- Every page needs frontmatter with all six fields: `title`, `slug`,
  `category`, `order`, `icon`, `summary`. The bundler rejects the build
  otherwise.
- `slug` must equal the filename stem. That is what makes a page reachable
  from its URL.
- Do not open a body with `# Heading` — `title` already renders as the page
  heading, and a second one reads as a duplicate.
- Link between pages as `/docs/<slug>`. A relative `.md` path would leave the
  site.
- ```mermaid fences render as diagrams; plain code fences get a copy button.
- `icon` is a lucide-react icon name. Adding a new one also needs it added to
  the `ICONS` map in `nova-frontend` and `nova-landing`, or it falls back.

## Commands

- `python scripts/build_docs_bundle.py --check` — validate every page, write nothing
- `python scripts/build_docs_bundle.py` — write `dist/docs-bundle.json`

Standard library only, no dependencies to install.

## Working agreements

- Documentation follows the code, not the other way round. Before documenting
  a behaviour, verify it against `nova-api` or `nova-frontend` — several pages
  here were once written from intent rather than from the source.
- Commits follow **Conventional Commits**.
- **Write short commit messages.** One line saying what changed. Add a body
  only when the reason is not obvious, and keep it to a sentence or two.
- **No `Co-Authored-By` trailers** and no tool attribution in commit messages.
- **Never push unless asked.** Committing finished work is fine; pushing is a
  separate decision that belongs to the user.
