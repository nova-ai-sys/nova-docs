---
title: What's new
slug: whats-new
category: Getting Started
order: 5
icon: Zap
summary: What changed in the new NOVA, and what happens to your data when you upgrade.
---

This release changes how NOVA remembers. Everything else follows from that.

## In one minute

| Before | Now | Read more |
|--------|-----|-----------|
| Memory hidden in database tables of facts and conversation summaries | **The brain**: a folder of Markdown notes you can read, edit and open in Obsidian | [The Brain](/docs/brain) |
| NOVA remembered a list of facts | NOVA reads your profile and instructions in every chat, recalls related notes and writes each chat up afterwards | [Memory across chats](/docs/memory) |
| Folders that grouped chats in the sidebar | **Projects**, with their own instructions, documents and memory | [Projects and documents](/docs/projects) |
| One global knowledge base of uploaded files | Documents belong to a project. NOVA keeps their text as notes and never a copy of the file. Word, Excel, PowerPoint, CSV, Google Drive and OneDrive are supported as well as PDF and text | [Projects and documents](/docs/projects) |
| The Intelligence panel | **Personalisation**: your initial prompt and your profile, both editable | [Personalisation](/docs/personalisation) |
| Contradictory facts lived side by side | The **review panel** asks you which is right and remembers your ruling | [Review panel](/docs/review) |
| Registering your own application with Google, Microsoft and GitHub before any sign-in | Sign-in flows that need no secret. See the note below about this release | [Connected services](/docs/connections) |
| Automations written as cron expressions | Automations described as a plain schedule: once, daily, weekly, monthly or every so often | [Automations](/docs/scheduler) |
| One fixed default model | A refreshed catalogue, a default chosen for your computer's memory, and a mark on the models that fit | [Choosing a model](/docs/models) |
| A long `.env` file to fill in | NOVA runs without one. Six settings cover most needs | [Configuration reference](/docs/configuration) |
| Reachable from the whole home network, keys stored in plain text next to the data | **Safer defaults**: this computer only unless you opt in, API keys encrypted, the encryption key in your keychain, generated code sandboxed on a Mac, no remote MCP server, A2A behind a token, disconnect revokes access | [Configuration reference](/docs/configuration) |

The interface was redesigned as well: light and dark themes and a sidebar on
the left with Chat, Projects, Brain, Automations, Connections, Personalisation
and Settings.

Two honest notes about this release:

- **One-click sign-in is built but not switched on by default.** The flows are
  in place, but this release ships without NOVA's own registered client ids.
  Until those are published you still set a client id once — see
  [Connected services](/docs/connections).
- **Voice is not available.** It is the next thing on the roadmap.

## Upgrading from an older version

**Security changes you may notice.** Nothing to do for most people; your
settings, keys and connections carry over.

- API keys in `data/settings.json` are encrypted in place on the first start,
  and `data/.connection_key` is moved to your keychain (or a key file outside
  `data/`) once NOVA has checked it opens your tokens. On a Mac you may be
  asked once whether Python may use the keychain: choose **Always Allow**.
- NOVA answers this computer only. If you used it from your phone, set
  `NOVA_ALLOW_LAN=true` (with Docker, also `NOVA_UI_BIND=0.0.0.0`).
- `mcp_servers.json` is no longer shipped. To keep the LangChain docs server,
  copy `mcp_servers.example.json` to `mcp_servers.json`.
- Agents on other machines need `NOVA_A2A_TOKEN` to send NOVA tasks; programs on your own computer need nothing.

Update the code of `nova-api` and `nova-frontend`, then start NOVA as usual
(`make up` or `make dev`). The move to the brain happens **on its own, the
first time the new version starts**. There is nothing to run.

### What the migration does

| What you had | What it becomes |
|--------------|-----------------|
| **Facts** NOVA had stored about you | Lines at the end of `profile.md`, under `## Learnt by NOVA`. Anything that looks like a password or key is replaced with `[redacted]`. |
| **Conversation summaries** (episodes) | One note each under `conversations/<year>/<month>/`, with the summary and its topics. |
| **Documents** in the knowledge base | Notes in a project called **General**, created for the purpose. NOVA reads each file again from `data/uploads` and keeps its text. If a file is gone or cannot be read, NOVA rebuilds the text from the old search index instead. |
| **Folders** in the sidebar | Projects with the same names, with their chats moved in. The interface does this the first time you open it, because folders were stored in your browser. Open NOVA in the browser you used before. |

When each part has been written, the old database table it came from is
removed. If the migration is interrupted, it simply runs again at the next
start and skips what is already there.

Your chats themselves are untouched: the messages stay in `data/sessions/`.

### Check it worked

1. Open the brain folder, `nova-sys/brain` next to `nova-api` (see
   [The Brain](/docs/brain)).
2. Open `profile.md`: your old facts are listed under `## Learnt by NOVA`.
3. Look in `conversations/`: there is one note per old conversation summary.
4. In NOVA, open **Projects → General**: your old documents are listed. Open a
   chat in that project and ask a question one of them answers.

In the API's log, the line `old memory moved into the brain` reports how many
facts, episodes and documents were moved. A line saying
`document could not be migrated` names a document that had neither a readable
file nor an entry in the old index; add that file to a project again by hand.

### What to clean up by hand

The migration never deletes your files. Two folders are left in place inside
`nova-api/data/`:

- **`data/uploads/`** — the copies of the files you had uploaded. NOVA no
  longer reads or needs them. Once you have checked that your documents are in
  the project **General**, you can delete this folder.
- **`data/chroma/`** — the old search index. Also no longer used once the
  migration is done, and safe to delete after the same check.

Until you delete them, those copies remain on your disk, so do not assume an
old upload is gone because NOVA no longer shows it.

### What behaves differently afterwards

- **Old documents are only searched inside the project General.** Before, every
  chat searched every document. Move a chat into General, or add the document
  to the project where you need it.
- **Old facts have no link to a chat.** Lines NOVA learns from now on end with
  a link to their conversation, so deleting that chat can also forget them.
  Migrated facts have no such link: delete them from `profile.md` by hand if
  you want them gone.
- **The memory and document endpoints of the API are gone.** `/memory/*` and
  `/documents*` were replaced by `/brain/*` and `/projects/*` — see the
  [API reference](/docs/api).
- **Some `.env` lines no longer do anything**, for example
  `RAG_CONTEXT_CHUNKS`. The [configuration reference](/docs/configuration)
  lists them. You can also delete your `.env` altogether if you never changed
  it.
- **Automations you already had keep running.** A schedule NOVA can express in
  plain terms is shown that way; anything else is shown as a custom schedule.

### Privacy after the upgrade

Your memory used to be rows in a database file. It is now readable text files
in `nova-sys/brain`, **not encrypted**, like any Obsidian vault. Anyone who
can read your files can read them, and so can any backup or sync tool that
covers that folder. Sign-in tokens and API keys are not part of this move:
they never go in the brain.
