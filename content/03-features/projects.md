---
title: Projects and documents
slug: projects
category: Features
order: 1
icon: FileText
summary: Group related chats, give them their own instructions and documents, and keep what NOVA learns there separate.
---

A project keeps related chats together. It has its own instructions, its own
documents and its own corner of [the brain](/docs/brain). Use one for anything
you come back to: a tax return, a trip, a client, a course.

Projects replace the folders older versions had. Folders only grouped chats in
the sidebar. A project also changes what NOVA knows while you are in it.

## What a project gives you

| | Outside a project | Inside a project |
|---|---|---|
| **Your profile and instructions** | Used | Used |
| **The project's own instructions** | — | Added to every chat in the project |
| **The project's documents** | Not seen | Searched for every message |
| **What NOVA learnt in the project** | Not seen | Recalled when relevant |
| **Notes that belong to no project** | Recalled when relevant | Recalled when relevant |

So what NOVA knows about *you* applies everywhere, and what belongs to one
project stays in that project. The tax return never leaks into the holiday
plans.

## Create a project

1. Open **Projects** in the sidebar and choose **New project**.
2. Give it a name, for example *Tax return*, and optionally a colour.
3. Start a chat inside it.

You can also move an existing chat into a project, or take it out again, from
the chat's actions in the sidebar.

**What happens on disk:** NOVA creates a folder for the project in the brain,
named after it in lower case with hyphens (`projects/tax-return/`), with a
note called `project.md` inside. If the name is already taken, a number is
added (`tax-return-2`).

Renaming a project changes its name in the interface and the title of its
`project.md`. The folder on disk keeps the name it was created with, so links
in your notes do not break.

## Give a project instructions

Each project can have instructions that apply only to its chats, on top of
your general ones. For example: *"All amounts are in euros. Cite the document
each figure comes from."*

- Edit them from the project in the interface, or
- open `projects/<name>/project.md` in Obsidian or any editor and write under
  the heading.

The first line of `project.md` is its title. Everything after it is the
instructions. Like your general instructions, they have a size limit of
roughly 400 to 450 words; anything beyond it is not seen. See
[Memory across chats](/docs/memory).

## Add documents

Documents belong to a project. There is no global knowledge base any more: a
document you add is searched in that project's chats and nowhere else.

### What you can add

| Kind | Extensions | How NOVA reads it |
|------|-----------|-------------------|
| PDF | `.pdf` | The text of each page, under a `Page N` heading |
| Word | `.docx` | Headings, paragraphs, lists and tables |
| Excel | `.xlsx` | Each sheet as a table, up to 5,000 rows per sheet |
| PowerPoint | `.pptx` | The text and tables of each slide, plus the speaker notes |
| CSV | `.csv` | One table, up to 5,000 rows |
| Text and Markdown | `.txt`, `.md` | As it is |

A file can be up to 50 MB. Older Office formats (`.doc`, `.xls`, `.ppt`) are
not supported: save them in the newer format first.

### Where they can come from

- **Your computer.** Add a file from the project in the interface.
- **Google Drive.** Browse your Drive and tick files, whole folders, or both
  (see below). Google Docs, Sheets and Slides work too: NOVA asks Google for
  them as Word, Excel and PowerPoint files.
- **OneDrive.** Pick a file from your OneDrive: NOVA lists your most recent
  files and lets you search by name. Browsing folders is Google Drive only
  for now.

Drive and OneDrive need the matching account to be signed in first — see
[Connected services](/docs/connections). If it is not, the dialog says so and
links to Connections.

### Add from Google Drive

**Add from Google Drive** opens a browser of your Drive:

- **Places** on the left (a menu on a phone): My Drive, Shared with me,
  Starred, Recent, and each of your shared drives by name.
- **Folders first, then files**, with their type, when they last changed and
  whose they are. Click a folder's name to open it; the path above the list
  takes you back. **Load more** (or scrolling to the end) brings the next page.
- **Search** looks by name in the place you are in. Inside a folder it looks
  in that folder only, not the folders below it.
- **Tick** files and folders, in as many places as you like, or tick
  everything on the page. Files NOVA cannot read (videos, images…) cannot be
  ticked. Then press **Add to project**.

The import runs in the background. The project's documents show it as it
goes ("Importing «Marketing» · 37/120"), with a **Cancel** button, and end
with a summary: how many documents were added or updated, what was skipped
and why ("12 videos skipped: type not supported"), and which files could not
be read. Cancelling keeps what was read before it.

A ticked folder is read with everything inside it:

- **Up to five levels** of folders below it are opened; deeper folders are
  counted in the summary and left out.
- **Up to 500 files** are read per import; the rest are counted and left out.
- **Files that are already in the project** (the same Drive file) are not
  added twice. One that has not changed since is skipped; one that changed is
  updated in place.
- Each document remembers where it came from, for example
  "From Google Drive › Marketing › 2026".

Folders you import are listed under **Linked Drive folders**. **Sync again**
reads such a folder once more and brings what is new or changed in Drive.
Files deleted in Drive stay in the project until you remove them; **Unlink**
stops syncing a folder and keeps its documents.

### NOVA keeps the text, never the file

When you add a document NOVA reads it once, takes the text out and saves that
text as a note in `projects/<name>/documents/`. **The original file is not
copied or stored anywhere by NOVA.** For a Drive or OneDrive file, the note
also remembers the link to the original.

Because a document is now a note:

- you can open it in Obsidian and see exactly what NOVA can read;
- you can correct it, or delete the parts you do not want NOVA to use;
- it appears in the graph with the rest of the project;
- deleting the note removes the document.

What this means in practice:

- **Changes to the original are not picked up on their own.** For a Drive
  folder, press **Sync again**; for any other file, add it again (a Drive file
  is then updated, not duplicated).
- **Pictures and layout are lost.** Only text and tables are kept.
- **A scanned PDF has no text.** NOVA tells you so and adds nothing. Run it
  through OCR first.
- **The text is stored as it is.** NOVA does not remove passwords or keys from
  documents. Do not add files that contain secrets.

## Ask about a document

In a chat inside the project, just ask:

> What is the budget ceiling in the launch plan?

NOVA finds the passages that match and answers from them, naming the document.
You do not need to attach the file to the chat or mention its name.

## Check it worked

1. Create a project and add a document to it.
2. Open the brain folder. Under `projects/<name>/documents/` there is a note
   with the document's name. Open it: you should see its text.
3. In a chat **inside the project**, ask a question only that document can
   answer. NOVA should answer and name the document.
4. Ask the same question in a chat **outside the project**. NOVA should not
   know.

If step 3 fails, check that Ollama is running and that the embedding model is
installed (`ollama pull nomic-embed-text`). Without it the document cannot be
indexed yet.

## Remove things

- **Remove a document:** from the project in the interface, or delete its note
  from `projects/<name>/documents/`.
- **Remove several at once:** tick the documents in the project's list (or
  **Select all**), then **Remove the selected documents**. NOVA asks first,
  naming up to five of them. It deletes the text it read from them, which is
  their notes in the brain, and stops using them; your original files and
  other notes are not touched. If some cannot be removed, NOVA says how many
  were, and the rest stay selected so you can try again. **Esc** clears the
  selection.
- **Delete a project:** its chats are kept and go back to your list of recent
  chats. NOVA asks whether to also forget what it learnt in the project:
  - **No:** the project disappears from the interface, and its folder of notes
    stays in the brain. You can read it or delete it by hand. NOVA no longer
    recalls those notes in any chat.
  - **Yes:** the whole `projects/<name>/` folder is deleted, documents
    included. This cannot be undone.

## Privacy

Project notes are plain text files on your disk, not encrypted, like the rest
of the brain. Files from Drive and OneDrive are downloaded to read them and
only their text is kept. See the privacy section of [The Brain](/docs/brain).
