---
title: The Brain
slug: brain
category: Core Concepts
order: 4
icon: Database
summary: Everything NOVA remembers is a folder of Markdown notes you can read, edit and open in Obsidian.
---

The brain is NOVA's memory. It is a folder of plain text notes on your own
disk. Nothing in it is hidden in a database: if NOVA remembers something, there
is a file you can open and read.

This page explains what the brain is, where it is, what each folder holds and
how to open it in Obsidian. How NOVA *uses* the notes in a chat is covered in
[Memory across chats](/docs/memory).

## What it is

- A folder called `brain`, full of Markdown files (`.md`). Markdown is plain
  text with a few marks for headings and lists. Any text editor opens it.
- Notes link to each other with `[[wikilinks]]`, the same links
  [Obsidian](https://obsidian.md) uses. A link is how you get from a fact to
  the conversation NOVA learnt it from.
- The files are the source of truth. NOVA reads them every time it needs them
  and keeps no second copy of what they say.

## Why it exists

Older versions kept memory in three separate places: a table of facts, a table
of conversation summaries and a knowledge base of uploaded files. You could not
read any of them without NOVA, and you could not correct them.

Now there is one place, and it is yours:

- You can **read** what NOVA knows about you.
- You can **correct** it: change a line, delete a note, add your own.
- You can **back it up** by copying a folder.
- You can **leave**: the notes stay readable without NOVA.

## Where it is

The brain lives in NOVA's system folder, `nova-sys`, which sits **next to the
repositories**, not inside them:

```
dev/
├── nova-api/
├── nova-frontend/
└── nova-sys/
    ├── brain/      <- your notes (this is the vault)
    └── .index/     <- NOVA's search index (safe to delete)
```

NOVA creates the folder the first time it starts. To put it somewhere else,
set `NOVA_SYS_DIR` in `.env` to the folder that should hold `brain` — see the
[configuration reference](/docs/configuration).

**Check where yours is.** With NOVA running, open this address in your
browser:

```
http://localhost:5173/api/v1/brain/status
```

It answers with the path, the number of notes and whether the brain is
available:

```json
{"path": "/Users/you/dev/nova-sys/brain", "notes": 14, "available": true}
```

If you run NOVA with Docker, the path shown is the one inside the container
(`/nova-sys/brain`). On your computer it is still `nova-sys/brain` next to
`nova-api`.

## What each folder holds

```
brain/
├── profile.md          what NOVA knows about you
├── instructions.md     how you want NOVA to behave
├── memories/           one note per topic NOVA has learnt about
├── conversations/      one note per chat: summary and decisions
├── projects/           one folder per project
│   └── tax-return/
│       ├── project.md      the project's own instructions
│       ├── documents/      the text of the documents you added
│       ├── conversations/  notes of the chats in this project
│       └── memories/       what NOVA learnt in this project
├── context/            your own notes, for anything you want NOVA to know
└── reviews/            your rulings on contradictions
```

| Path | What it holds | Who writes it |
|------|---------------|---------------|
| `profile.md` | Who you are, your tastes and preferences. NOVA reads it in every chat. | You, and NOVA: it adds what it learns under the heading `## Learnt by NOVA`. |
| `instructions.md` | How NOVA should behave: tone, language, length of answers. NOVA follows it in every chat. | You. See [Personalisation](/docs/personalisation). |
| `memories/` | One note per topic, for example `lisbon-trip.md`. Each line is one thing worth remembering, with a link to the conversation it came from. | NOVA. You can edit them. |
| `conversations/` | One note per chat, filed by year and month (`conversations/2026/12/`). It holds a title, a short summary, the decisions reached and links to related notes. It never holds the transcript. | NOVA. |
| `projects/<name>/` | Everything that belongs to one project. See [Projects and documents](/docs/projects). | NOVA and you. |
| `context/` | A place for notes you write yourself: reference material, lists, anything. NOVA does not write here on its own. | You. |
| `reviews/` | One note for each contradiction you settled in the [review panel](/docs/review). | NOVA, from your comment. |

Two notes cannot be renamed or deleted through NOVA: `profile.md` and
`instructions.md`. NOVA recreates them, empty, if they are missing.

### What a note looks like

A note NOVA writes starts with a small block of properties, called front
matter, and then the text:

```markdown
---
id: 5b0a6c1e-0c1f-4a55-9f0e-2a7a3a1d9c11
type: conversation
created: '2026-12-13T18:02:11+00:00'
updated: '2026-12-13T18:02:11+00:00'
origin: 3f2c9a7e-chat-id
title: Planning the Lisbon trip
---

# Planning the Lisbon trip

We compared flight dates and chose the first week of March.

## Decisions

- Fly out on 3 March and return on 9 March.

## Related

- [[memories/lisbon-trip|lisbon-trip]]
```

- `type` is one of `profile`, `instructions`, `memory`, `conversation`,
  `project`, `document`, `context`, `resolution` or `note`.
- `origin` says where the note came from, for example which chat.
- Properties NOVA does not know are kept as they are, so your own Obsidian
  properties survive.
- A note with no front matter, or with broken front matter, is still a note.
  NOVA reads it as plain text and nothing fails.

Your own notes need none of this. A file with a few lines of text is enough.

## Open your brain in Obsidian

Obsidian is a free note-taking app that works on folders of Markdown files. It
is optional: NOVA works the same without it. It is useful because it shows
every note, lets you edit them comfortably and draws the links as a graph.

1. **Install Obsidian** from [obsidian.md](https://obsidian.md) and open it.
2. **Find your brain folder.** It is `nova-sys/brain`, next to `nova-api`. If
   you are not sure, use the status address above.
3. In Obsidian choose **Open folder as vault**. (If Obsidian is already open
   on another vault, use the vault switcher and then *Open folder as vault*.)
4. **Select the `brain` folder** itself, not `nova-sys`, and confirm.
5. If Obsidian asks whether you trust the author of the vault, you can answer
   either way. The brain needs no plugins.
6. You should now see `profile.md`, `instructions.md` and the folders in the
   file list on the left. Click `profile` to open it.
7. Open the **graph view** to see the notes as dots and the links between them
   as lines. Conversations link to the topics they touched; topics link back
   to the conversations they came from.

Obsidian creates a hidden folder called `.obsidian` inside the brain for its
own settings. NOVA ignores hidden folders, so it never reads them as notes.

**Check it worked:**

1. In Obsidian, open `profile.md` and add a line of your own near the top,
   for example `I live in Valencia.`
2. Obsidian saves by itself.
3. In NOVA, start a new chat and ask *"Where do I live?"*

NOVA should answer from the line you wrote. You did not have to restart
anything.

You do not need Obsidian to do this. Any editor that saves a `.md` file into
the folder works the same way.

## Editing notes outside NOVA

NOVA watches the brain folder while it runs. When a note is created, changed
or deleted there, NOVA updates its search index about a second after the files
stop changing. There is nothing to restart and nothing to import.

Things that are safe to do:

- Edit any note, including `profile.md` and `instructions.md`.
- Add your own notes, in `context/` or in a project folder.
- Link notes with `[[Name of the note]]` or `[[folder/name]]`.
- Delete a note you do not want NOVA to remember. It stops being recalled.
- Move a note to another folder.

What NOVA does when you both touch the same note:

- **NOVA never overwrites a note that changed since it read it.** Before every
  write it checks that the file is still the version it read. If it is not,
  NOVA reads your version again and adds its lines to that.
- If you save a note in NOVA's own editor after it changed on disk, NOVA
  refuses and tells you to reload the note.
- When NOVA adds something to `profile.md` or to a memory note, it adds lines.
  It does not rewrite the lines you wrote.

Two things to know:

- **A conversation note is written again each time its chat continues.** If
  you add your own remarks to a note under `conversations/`, they are replaced
  the next time NOVA writes that chat up. Put remarks you want to keep in a
  separate note and link to the conversation.
- **The lines NOVA learnt end with a link**, such as
  `([[conversations/2026/12/…|source]])`. That link is how NOVA can later
  forget exactly what it learnt from one chat. If you remove the link, the
  line stays when the chat is forgotten.

Only `.md` files count as notes. Hidden folders (their names start with a dot)
and symbolic links are ignored.

## The search index is disposable

To find notes quickly NOVA keeps an index in `nova-sys/.index`, outside the
vault so Obsidian never shows it. The index is built from the notes and from
nothing else. You can delete it at any time and lose nothing.

- NOVA keeps the index up to date on its own: it compares each file with what
  it indexed last and re-reads only the files that changed.
- To rebuild it from scratch, stop NOVA, delete the `nova-sys/.index` folder
  and start NOVA again. The same can be asked of a running NOVA with
  `POST /api/v1/brain/reindex` — see the [API reference](/docs/api).
- Building the index needs the embedding model, `nomic-embed-text`, in Ollama.
  While Ollama cannot be reached, new and changed notes wait. NOVA tries them
  again the next time the folder changes or NOVA starts.

## Privacy

- **The notes are plain text, not encrypted**, like any Obsidian vault. Anyone
  who can read your user's files on this computer can read them. So can any
  backup or sync tool you point at the folder.
- **Tokens and API keys never go in the brain.** Sign-in tokens for connected
  services are stored encrypted in a separate database. API keys stay in
  `.env` or in NOVA's settings file.
- **NOVA removes anything that looks like a secret** before it writes what it
  learnt from a chat, before it saves a ruling and before it saves a note you
  edited in NOVA's own editor. Passwords, API keys, bearer tokens and private
  keys are replaced with `[redacted]`. The patterns are broad on purpose, so
  now and then a harmless code or number is redacted too.
- **That clean-up does not cover everything.** The text of a document you add
  to a project is stored as it was extracted, and notes you write yourself in
  Obsidian are saved by Obsidian, not by NOVA. Do not add documents full of
  passwords, and do not type secrets into your notes.
- **With a cloud model, notes leave your computer.** If you switch the
  provider to OpenAI or Anthropic, your profile, your instructions and the
  notes recalled for each message are part of what is sent to that provider.
  With the default local model nothing leaves the machine.
- In the Docker setup, the container that runs generated code does not get the
  brain folder, and NOVA's file tools can only read the
  [workspace folder](/docs/setup), which is a different place.

## If something looks wrong

| What you see | What to do |
|--------------|-----------|
| The status address shows `"available": false` | NOVA cannot create or read the folder. Check that the path in `detail` exists and that you may write to it. NOVA still chats, without memory. |
| A note you wrote is never recalled | Is it a `.md` file, outside any hidden folder? Is Ollama running with `nomic-embed-text` pulled? Try rebuilding the index. |
| A note belongs to a project but shows up nowhere else | That is on purpose: project notes are only recalled in that project's chats. See [Projects and documents](/docs/projects). |
| Obsidian shows a `.index` folder | You opened `nova-sys` instead of `nova-sys/brain`. Open the `brain` folder as the vault. |
| A value in a note became `[redacted]` | It looked like a secret. Edit the note in Obsidian or any editor to put it back. |
