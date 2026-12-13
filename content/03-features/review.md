---
title: Review panel
slug: review
category: Features
order: 3
icon: HelpCircle
summary: When two notes disagree, NOVA asks you which is right and remembers your answer.
---

Sometimes NOVA knows two things that cannot both be true. An old note says the
office is at 12 Oak Street; last week you said it moved to 7 Elm Road. The
review panel is where NOVA shows you such contradictions and where you settle
them.

## Why it exists

A memory that silently keeps two versions of a fact will sooner or later give
you the wrong one. NOVA cannot know which version is right. You can. So NOVA
asks instead of guessing, and from then on your answer wins.

## How a review appears

1. NOVA learns something new from a chat and writes it to
   [the brain](/docs/brain).
2. In the background it compares each new statement with the notes most
   similar to it and asks the model one question: *can both of these be true?*
3. If not, it opens a **review**: a one-sentence description of the conflict
   and the two passages, side by side, with the notes they come from.

The sidebar shows how many reviews are waiting for you.

What counts as a contradiction: two statements about the same thing that
cannot both be true — different dates, amounts, names, places or decisions.
Different topics, extra detail, or a later note that says it replaces an
earlier one do not count.

The check never delays a chat. It runs after the answer has been given.

## Settle a review

Open the review and do one of two things:

- **Resolve it** by writing a comment in your own words. For example: *"The
  office moved in November. 7 Elm Road is the right address."*
- **Dismiss it** if it is not a real contradiction or you do not care.

Either way, the same contradiction is never raised again.

### What happens when you resolve

Your comment is saved as a note in the brain, in `reviews/`:

```markdown
# The office address is given as 12 Oak Street and as 7 Elm Road

The office moved in November. 7 Elm Road is the right address.

## Settles

The user's ruling above replaces what these notes say on this point.

- [[memories/office|Office]]: The office is at 12 Oak Street
- [[conversations/2026/12/2026-12-10-moving-81b0c2d4|Moving]]: We moved to 7 Elm Road
```

From then on, whenever that topic comes up, NOVA recalls your ruling **ahead
of** the notes it settles and is told that, where they disagree, the ruling is
right.

**NOVA does not edit the two original notes.** They stay as they were, with
the ruling linked to both. If you would rather fix the source, open the note
and correct or delete the wrong line yourself — then there is nothing left to
contradict.

A ruling is an ordinary note. To change your mind, edit it. To withdraw it,
delete it.

## Ask NOVA to look again

Contradictions are checked when NOVA learns something from a chat. Notes you
wrote or changed yourself, and documents you added, are not checked at that
moment. You can ask NOVA to scan the brain: it checks the 200 most recently
changed notes against everything else.

A scan asks the model one question per statement, so it takes a while on a
local model. It runs in the background and you can keep chatting.

## Check it worked

1. In a chat, tell NOVA a fact: *"My gym membership costs 30 euros a month."*
   Exchange a few messages and wait a minute so NOVA writes the chat up.
2. In a **new** chat, say the opposite: *"My gym membership costs 45 euros a
   month."* Again, a few messages and a minute's wait.
3. Open the review panel. A review should describe the two prices.
4. Resolve it with a comment, then look in the brain: there is a new note
   under `reviews/`.
5. In a new chat, ask what your gym costs. NOVA should answer with your
   ruling.

## Limits to know about

- **The model decides what is a contradiction.** A small local model misses
  some and now and then flags two statements that are fine. Dismiss those.
- **Only new facts with something similar nearby are compared.** NOVA compares
  each statement with the four most similar passages, not with the whole
  brain.
- **Inside a project**, a statement is compared with that project's notes and
  with the notes that belong to no project.
- **Passwords and keys** in the passages or in your comment are replaced with
  `[redacted]` before anything is saved.
- The list of reviews (open, resolved, dismissed) is kept in NOVA's database.
  Your rulings are notes in the brain, so you keep them even without NOVA.
