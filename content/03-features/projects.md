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

Renaming a project changes its name in the interface. The folder on disk keeps
the name it was created with, so links in your notes do not break.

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
- **Google Drive.** Pick a file from your Drive. Google Docs, Sheets and
  Slides work too: NOVA asks Google for them as Word, Excel and PowerPoint
  files.
- **OneDrive.** Pick a file from your OneDrive.

Drive and OneDrive need the matching account to be signed in first — see
[Connected services](/docs/connections). NOVA lists your most recent files and
lets you search by name.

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

- **Changes to the original are not picked up.** If the file changes, remove
  the document and add it again.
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
