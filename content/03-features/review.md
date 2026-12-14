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

1. NOVA learns a lasting fact from a chat and writes it to your profile or a
   topic note in [the brain](/docs/brain).
2. In the background it compares each new statement with the most similar
   lasting facts in *other* notes and asks the model one question: *can both
   of these be true?*
3. If not, it opens a **review**: a one-sentence description of the conflict
   and the two passages, side by side, with the notes they come from.

The sidebar shows how many reviews are waiting for you.

What counts as a contradiction: two statements about **the same thing, at the
same time**, that cannot both be true — different dates, amounts, names,
places or decisions. The model has to name the subject, what is said about it
and the two values, and the subject has to appear in both texts; otherwise
nothing is raised. Different topics, extra detail, plans ("we might move"),
something missing, and questions do not count.

**Only lasting facts are compared:** your profile, NOVA's topic notes, your own
notes and files you asked NOVA to keep. Chat summaries, project documents,
instructions and earlier rulings are never checked, so a chat in which you
changed your mind, or a document that quotes an old figure, does not raise a
review. Two lines of the same note are not compared with each other either.

**One question per pair of notes.** While a review between two notes is
waiting for you, NOVA does not open a second one about the same two notes.

### When the newer fact simply wins

Often the two facts are not a disagreement but a change: *"The office is at 12
Oak Street"* and, later, *"We moved to 7 Elm Road in March."* NOVA does not
ask about those. It keeps the newer fact, writes a ruling of its own in
`reviews/` (named `auto-…`) saying which note had the newer information, and
files the item under **Resolved**, headed **Newer information, kept by NOVA**.
Which one is newer is what the texts say; when they do not say, the dates of
the two notes decide, and if those are the same NOVA asks you after all.

To overrule it, open the ruling note and edit or delete it, like any ruling.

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

- [[memories/office|Office]]
- [[profile|Profile]]
```

The ruling links the notes it settles but does not quote them, so the claim
you rejected is not repeated in a note NOVA treats as your answer.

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

The review panel has two buttons for this.

**Check now** looks for new contradictions. They are checked when NOVA learns
something from a chat; notes you wrote or changed yourself are not checked at
that moment. Check now takes the 200 most recently changed notes, keeps the
lasting facts among them and compares them with everything else.

**Check again** appears when reviews are waiting. It looks at each waiting
review once more, under the current rules, and:

- **sets it aside** if one of the notes is gone, it is no longer a lasting
  fact, or the model no longer finds a real conflict. The item moves to
  *Dismissed* and says *NOVA checked again and found these two notes do not
  disagree*;
- **settles it** if it turns out to be a newer fact replacing an older one,
  as [above](#when-the-newer-fact-simply-wins);
- **keeps it** otherwise.

When it finishes it tells you how many it set aside, settled and kept. Reviews
raised by older versions, which compared more loosely, are what this button is
for. Without a model it can still apply the rules that need none.

Both ask the model one question per statement, so they take a while on a
local model. They run in the background, one at a time, and you can keep
chatting.

## Check it worked

Two lines of the same note are never compared, so the test needs two notes.

1. In the brain, create a note of your own, `context/gym.md`, with the line
   *"My gym membership costs 30 euros a month."*
2. In a chat, tell NOVA: *"My gym membership costs 45 euros a month."* Wait a
   minute so NOVA writes the chat up and adds the fact to your profile.
3. Open the review panel. A review should describe the two prices. (If NOVA
   read the second as a price change, it settles it instead: look under
   **Resolved** for *Newer information, kept by NOVA*.)
4. Resolve it with a comment, then look in the brain: there is a new note
   under `reviews/`.
5. In a new chat, ask what your gym costs. NOVA should answer with your
   ruling.

## Limits to know about

- **The model decides what is a contradiction.** A small local model misses
  some and now and then flags two statements that are fine. Dismiss those.
- **Only new facts with something similar nearby are compared.** NOVA compares
  each statement with the four most similar lasting passages in other notes,
  not with the whole brain.
- **Inside a project**, a statement is compared with that project's notes and
  with the notes that belong to no project.
- **Passwords and keys** in the passages or in your comment are replaced with
  `[redacted]` before anything is saved.
- The list of reviews (open, resolved, dismissed) is kept in NOVA's database.
  Your rulings are notes in the brain, so you keep them even without NOVA.
