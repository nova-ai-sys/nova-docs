---
title: Personalisation
slug: personalisation
category: Features
order: 2
icon: Wrench
summary: Tell NOVA how to behave and what to know about you, in two notes it reads in every chat.
---

Personalisation is where you shape NOVA. It is two short texts that NOVA reads
at the start of every chat:

- **Initial prompt** — *how NOVA should behave.*
- **Profile** — *what NOVA should know about you.*

It replaces the Intelligence panel of older versions, which listed facts and
conversation summaries you could only delete. Now you can write, correct and
reorganise what NOVA knows.

## The two texts

| | Initial prompt | Profile |
|---|---|---|
| **Answers the question** | How should NOVA answer me? | Who am I? |
| **File in the brain** | `instructions.md` | `profile.md` |
| **Who writes it** | Only you | You, and NOVA as it learns |
| **Typical lines** | "Answer in Spanish." "Keep answers short." "Never use emojis." "Show the working for any calculation." | "I am a nurse and work night shifts." "I am allergic to milk." "My dog is called Tofu." |

A simple rule: if it is an order, it goes in the initial prompt. If it is a
fact about you, it goes in the profile.

## Why two notes and not a settings form

Because they are ordinary notes in [the brain](/docs/brain). That means:

- you can read exactly what NOVA is told about you, word for word;
- you can edit them in NOVA or in any text editor, including Obsidian;
- nothing about you is stored anywhere you cannot see.

## How to use it

### In NOVA

1. Open **Personalisation** in the sidebar.
2. Write your initial prompt. Plain sentences work best, one per line.
3. Read the profile. Correct anything that is wrong and add what is missing.
4. Save.

The change applies to your next message, in every chat. There is nothing to
restart.

### In Obsidian or any editor

Open `instructions.md` or `profile.md` in the brain folder, edit and save. See
[Open your brain in Obsidian](/docs/brain).

## What NOVA adds to your profile

When a chat goes quiet, NOVA writes down what it learnt (see
[Memory across chats](/docs/memory)). Lasting facts about you are added to the
end of the profile, under a heading NOVA manages:

```markdown
# Profile

I am a nurse and work night shifts.
I am allergic to milk.

## Learnt by NOVA

- Prefers short answers in Spanish ([[conversations/2026/12/2026-12-13-coffee-3f2c9a7e|source]])
- Has a border collie called Tofu ([[conversations/2026/12/2026-12-13-dog-food-81b0c2d4|source]])
```

- NOVA only **adds** lines under that heading. It does not rewrite what you
  wrote above it.
- Each line links to the conversation it came from, so you can see why NOVA
  believes it.
- If a line is wrong, delete it or correct it. If you move a line you want to
  keep for good above the heading, remove the link at its end as well:
  otherwise it is removed when you delete that chat and choose to forget it.
- NOVA keeps the 40 most recent learnt lines here. Older ones move to
  `memories/profile-archive.md` and are still recalled when relevant.

NOVA never writes to the initial prompt. That one is only yours.

## Keep them short

Both texts are part of every single message you send, so they have a size
limit: about 400 to 450 words each by default. **Anything beyond the limit is
cut off and NOVA does not see it.**

- Put the most important lines first.
- Prefer ten clear lines to three long paragraphs.
- Details that only matter sometimes belong in an ordinary note (for example
  in `context/`), where NOVA finds them when they are relevant.

The limit can be changed with `NOVA_BRAIN_PROFILE_TOKENS` — see the
[configuration reference](/docs/configuration). A bigger limit leaves less
room for the conversation, so raise it with care on a local model.

## Instructions for one project only

A [project](/docs/projects) can have its own instructions, which apply only to
its chats and are added on top of your initial prompt.

## Check it worked

1. In Personalisation, add this line to the initial prompt and save:
   `End every answer with the word NOVA-OK.`
2. Open a new chat and ask anything.
3. The answer should end with `NOVA-OK`. Remove the line again.

For the profile: add `My favourite colour is teal.`, open a new chat and ask
*"What is my favourite colour?"*

## Privacy

Both notes are plain text files on your disk, not encrypted. With the default
local model they never leave your computer. If you switch to a cloud model
(OpenAI or Anthropic), they are sent to that provider with every message,
because they are part of the prompt. Do not put passwords or keys in them.
