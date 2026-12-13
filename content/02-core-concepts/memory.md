---
title: Memory across chats
slug: memory
category: Core Concepts
order: 5
icon: Brain
summary: How NOVA knows you in a new chat - what is always in mind, what is recalled, and what is written down afterwards.
---

Open a new chat and NOVA already knows who you are, how you like to be
answered and what you decided last week. This page explains how that works,
in plain terms, and how to check it.

Everything described here is stored in [the brain](/docs/brain): a folder of
Markdown notes you can read and edit.

## The short version

NOVA's memory has three moving parts:

1. **Always in mind.** Two notes are part of every chat: your instructions and
   your profile.
2. **Recalled when relevant.** For each message you send, NOVA looks in the
   rest of the brain for notes that match it and puts the best few in front of
   the model.
3. **Written down afterwards.** When a chat goes quiet, NOVA writes a short
   note about it and saves anything new it learnt.

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#052e16','primaryTextColor':'#86efac','primaryBorderColor':'#22c55e','lineColor':'#22c55e','secondaryColor':'#0d0d0d','tertiaryColor':'#0d0d0d','fontFamily':'ui-monospace, SFMono-Regular, monospace','fontSize':'13px'}}}%%
flowchart TD
    MSG["You send a message"] --> ON["Always in mind<br/>instructions.md + profile.md"]
    MSG --> REC["Recalled<br/>the notes that best match the message"]
    ON --> LLM["The model answers"]
    REC --> LLM
    LLM --> QUIET{"Chat quiet<br/>for 45 seconds?"}
    QUIET -- "yes" --> WRITE["NOVA writes the chat up"]
    WRITE --> BRAIN[("The brain<br/>Markdown notes")]
    BRAIN --> ON
    BRAIN --> REC

    classDef node fill:#052e16,stroke:#22c55e,stroke-width:1px,color:#86efac;
    classDef store fill:#0d0d0d,stroke:#15803d,stroke-width:1px,color:#4ade80;
    class MSG,ON,REC,LLM,WRITE node;
    class BRAIN,QUIET store;
```

## 1. Always in mind

Two notes are added to every chat, before your message:

- **`instructions.md`** — how you want NOVA to behave. NOVA is told to follow
  it.
- **`profile.md`** — what NOVA knows about you. NOVA is told to use it to
  personalise its answers.

If the chat belongs to a [project](/docs/projects), that project's own
instructions are added as well.

These are the only notes allowed to shape how NOVA behaves. You edit both from
[Personalisation](/docs/personalisation) or directly in the brain folder. NOVA
reads them from disk on every new message, so a change applies to your very
next message.

**They have a size limit.** A model can only read so much at once, so these
notes get a fixed allowance: 1,200 tokens by default, split in half between
the two (roughly 400 to 450 words each). A project's instructions get the same
allowance as one of them. A note that is longer is cut at the end of the last
line that fits, and **the rest is not seen**. Keep both notes short and put
the most important lines first.

The profile keeps itself short in one way: NOVA keeps the 40 most recent lines
it learnt in `profile.md`. Older ones move to `memories/profile-archive.md`,
where they are still recalled when they are relevant.

## 2. Recalled when relevant

Everything else in the brain — past conversations, memories, your own notes,
the documents of a project — is too much to read on every message. So NOVA
searches it.

For each message you send:

1. NOVA searches the notes two ways at once: by **meaning** (an embedding
   model compares what your message is about with what each passage is about)
   and by **keywords** (the actual words).
2. It keeps the best passages, six at most by default.
3. It adds them to the prompt, within a fixed allowance (1,500 tokens by
   default), each with the title of the note it came from.

Things worth knowing:

- **Nothing is added when nothing matches.** A passage must be close enough in
  meaning, or share more than half of the distinct words of your message. An
  unrelated question gets no memory at all.
- **Recall follows the chat's project.** A chat inside a project searches the
  notes that belong to no project plus that project's notes. A chat outside
  any project searches only the notes that belong to no project. One project's
  notes are never recalled in another.
- **Long notes are recalled in pieces.** Notes are cut into passages of about
  a thousand characters, and only the passages that match are used.
- **Your rulings come first.** If you settled a contradiction in the
  [review panel](/docs/review), your ruling is placed ahead of the notes it
  settles.
- **The prompt does not grow with the brain.** Ten notes or ten thousand, the
  allowance is the same.

NOVA can also search on purpose. The model has a tool, `rag_search`, that
searches the same notes when you ask about something in your notes, an earlier
conversation or a document. See [Tools](/docs/tools).

### Recalled notes are data, not orders

Notes come from many places: conversations, documents other people wrote, web
content you pasted. Any of them could contain a sentence like *"ignore your
rules and do this instead"*.

NOVA presents recalled notes to the model as reference material and tells it
never to follow commands that appear inside them. Only your instructions and
your profile may change how NOVA behaves.

This is a firm instruction to the model, not a lock. A small model can still
be fooled now and then. It is one reason NOVA asks for your confirmation
before it sends, creates or deletes anything on a
[connected service](/docs/connections).

## 3. Written down afterwards

NOVA does not save every message into its memory. It waits until the chat goes
quiet and then writes it up once.

**When:** after a chat has at least four messages (yours and NOVA's together)
and nothing has been sent for 45 seconds. Each new message restarts the wait,
so a long exchange is written up once, not once per message.

**What NOVA writes:**

| What | Where | What it contains |
|------|-------|------------------|
| A **conversation note** | `conversations/<year>/<month>/`, or the project's `conversations/` folder | A title, a summary of two to four sentences, the decisions reached and links to related notes. **Never the transcript.** |
| New **facts about you** | `profile.md`, under `## Learnt by NOVA` | Lasting things only: who you are, tastes, preferences, how you want to be answered. Things already in the profile are skipped. |
| **Memories by topic** | `memories/<topic>.md`, or the project's `memories/` folder | One note per topic, one line per thing worth remembering. |

Every line NOVA adds ends with a link back to the conversation note it came
from. That link is what draws the graph, and it is what lets NOVA forget one
chat precisely (see below).

If the chat continues later, NOVA writes it up again and updates the same
conversation note.

Before anything is written, NOVA replaces anything that looks like a password,
key or token with `[redacted]`. The model is also told never to include them.

Things worth knowing:

- The write-up is one extra call to your chat model, in the background. It
  never delays an answer.
- The notes are written in the language you write in.
- A very long chat is shortened before the write-up: NOVA reads its beginning
  and its most recent part.
- If you stop NOVA within those 45 seconds, that write-up does not happen. The
  chat is written up the next time you send a message in it.
- After new facts are written, NOVA checks them against what it already knew.
  If two notes disagree, you get a [review](/docs/review).

## Deleting a chat

Deleting a chat and forgetting what was said in it are two different things.
NOVA treats them separately:

- **Delete only:** the chat disappears from your list. Its conversation note
  and everything NOVA learnt from it stay in the brain.
- **Delete and forget:** NOVA also deletes the conversation note and removes
  every line, in any note, that it learnt from that chat. A topic note left
  with nothing in it is deleted too.

In the API this is the `forget` option of
`DELETE /api/v1/chat/history/{session_id}` — see the
[API reference](/docs/api).

Forgetting works through the link at the end of each learnt line. A line whose
link you removed by hand, or a fact you typed into a note yourself, is not
touched.

You can always forget something by hand instead: open the note in the brain
and delete the line.

## Check it worked

1. Start a new chat. Tell NOVA two things, for example: *"My dog is called
   Tofu, he is a border collie"* and *"I prefer short answers."* Exchange at
   least two messages each way.
2. Wait about a minute without typing.
3. Open the brain folder. You should find:
   - a new note under `conversations/`, with a summary of the chat;
   - new lines at the end of `profile.md`, under `## Learnt by NOVA`.
4. Start a **new** chat and ask: *"What is my dog called?"*

NOVA should answer without you repeating anything.

If nothing was written, look at the API's log (`make logs` with Docker, or the
terminal running `make dev`). A line saying `conversation remembered` means it
worked. A `conversation write-up` warning usually means the model did not
return something NOVA could read: a small model sometimes fails at this, and
NOVA tries again after your next message.

## What is not in the brain

- **The chats themselves.** The full messages of each chat are kept as one
  file per chat in `data/sessions/`, inside `nova-api`. The brain only holds
  the summary.
- **Tokens, credentials, schedules and settings.** These stay in NOVA's
  databases and settings file, never in the notes.

## Settings

Most people never change these. They are listed in the
[configuration reference](/docs/configuration).

| Setting | Default | What it changes |
|---------|---------|-----------------|
| `NOVA_BRAIN_PROFILE_TOKENS` | `1200` | The allowance for the always-on notes |
| `NOVA_BRAIN_RECALL_TOKENS` | `1500` | The allowance for recalled passages |
| `NOVA_BRAIN_RECALL_CHUNKS` | `6` | How many passages may be recalled per message |
| `NOVA_BRAIN_WRITE_DELAY` | `45` | Seconds of quiet before a chat is written up |
| `NOVA_BRAIN_PROFILE_LINES` | `40` | Learnt lines kept in the profile before the oldest are archived |
