---
title: Choosing a model
slug: models
category: Getting Started
order: 2
icon: Cpu
summary: Which model NOVA picks for your computer, what "fits" means, and what was measured.
---

The model is the part of NOVA that thinks. NOVA runs it on your own computer
through Ollama, and the right one depends mostly on how much memory your
computer has. This page explains how NOVA chooses, how to change the choice
and what to expect.

If you only want it to work: do nothing. NOVA picks a model for your machine.
You only have to download it (see below).

## What NOVA needs from a model

Two things, and not every model does both:

- **Tool calling.** NOVA gives the model about forty tools (search, files,
  calendar, mail…) and the model has to ask for them by their exact names with
  the right arguments.
- **A large context.** NOVA's instructions and tool descriptions are long, so
  NOVA asks Ollama for a context of 16,384 tokens. That takes memory on top of
  the model itself.

The `qwen3` family does both reliably at every size, so NOVA's default is
always a `qwen3`. Other models in the catalogue work, but some — the `gemma`
models in particular — tend to invent tool names.

## How NOVA picks the default

When you have not chosen a model yourself, NOVA reads how much memory the
computer has and picks the largest `qwen3` that runs comfortably:

| Memory of the computer | Model NOVA picks | Download size |
|------------------------|------------------|---------------|
| 48 GB or more | `qwen3:30b` | 18.6 GB |
| 24 GB | `qwen3:14b` | 9.3 GB |
| 16 GB | `qwen3:8b` | 5.2 GB |
| 8 GB | `qwen3:4b` | 2.5 GB |
| Less than 8 GB | `qwen3:1.7b` | 1.4 GB |

(The exact thresholds sit a little under the round numbers — 22, 14 and 7 GB
— because computers report slightly less memory than their nominal size. If
the memory cannot be read, NOVA picks `qwen3:8b`.)

Things to know:

- **NOVA does not download the model for you.** Pull it once, from
  **Settings → Models** or with `ollama pull qwen3:14b` in a terminal.
- **The choice is made from total memory.** On a Mac with Apple Silicon that
  is the right number, because the GPU shares it. On a PC with a separate
  graphics card it is only an approximation of what the card can hold.
- **Your own choice always wins.** A model picked in Settings, or
  `NOVA_MODEL_NAME` in `.env`, replaces the automatic choice. A model picked
  in Settings wins over `.env`.

**Check which model NOVA uses:** open **Settings → Models**, or this address
with NOVA running:

```
http://localhost:5173/api/v1/settings
```

## What "fits" means

The catalogue in **Settings → Models** lists the models NOVA knows, with their
download size, and marks:

- which one is **recommended** for this computer;
- which ones **fit**;
- which ones are already **downloaded**.

A model fits when its size, plus room for the context (up to 2 GB), is no more
than about two thirds of the computer's memory. The remaining third is for the
system, the embedding model and everything else you have open.

A model that does not fit is not forbidden. It still runs, but once it spills
out of fast memory it answers several times slower. For a model that is not in
the catalogue, NOVA cannot tell and says nothing.

### The catalogue

| Tier | Models |
|------|--------|
| **Basic** (up to 2.5 GB) | `gemma3:1b`, `deepseek-r1:1.5b`, `llama3.2:1b`, `qwen3:1.7b`, `smollm2:1.7b`, `llama3.2:3b`, `phi4-mini`, `qwen3:4b` |
| **Intermediate** (3 to 10 GB) | `gemma3:4b`, `mistral`, `llama3.1:8b`, `deepseek-r1:8b`, `qwen3:8b`, `gemma4`, `gemma4:12b`, `gemma3:12b`, `phi4`, `qwen3:14b` |
| **Advanced** (13 GB and up) | `gpt-oss:20b`, `mistral-small3.2:24b`, `gemma3:27b`, `qwen3.8:27b`, `qwen3:30b`, `command-r:35b`, `deepseek-r1:32b`, `qwen3:32b`, `llama3.3:70b`, `gpt-oss:120b` |

Any other model you have in Ollama can be used too; it simply has no size or
"fits" mark.

## Reasoning: slower and more accurate

Some models, `qwen3` among them, can think before they answer. Thinking takes
time, and it is what makes a small model get dates and tool arguments right.

| `NOVA_REASONING` | What happens |
|------------------|--------------|
| not set (default) | Thinking is on for every model that can think. |
| `true` | Thinking is on. |
| `false` | Thinking is off. Much faster, less careful. Some models think whatever they are told (`qwen3:4b` among them); for those it changes nothing. |

Turn it off only if you mostly chat and do not use tools or connected
services. It is set in `.env` — see the
[configuration reference](/docs/configuration). With Gemini, `false` asks the
model not to think at all; left unset, the model decides.

**You can read what it thought.** The reasoning never mixes with the answer:
it appears folded above the reply, as **Thinking…** while it happens and then
**Reasoned for** and the time it took. Open it to read it, or ignore it.

## Choose the model automatically

Most messages are simple: a greeting, a date, a quick fact. A large model
answers them well but slowly. With **Settings → Models → Choose the model
automatically** turned on, NOVA sends each message to one of two models you
have installed:

- a **light model** for simple messages, which answers much sooner. If you do
  not pick one, NOVA uses `qwen3:4b` when it is installed;
- a **heavy model** for the rest: attached files, chats in a project, code,
  long or multi-step requests, analysis, comparisons, reports, plans and
  summaries, and long conversations. It is also the model for routines and
  for NOVA's helper agents.

The choice is made by fixed rules, without asking a model, so it costs no
time. If the light model fails, or the request turns out to need several
agents, the heavy model takes over. A simple message also skips the step where
NOVA considers splitting the work, so it is answered in a single model call.

Under each reply NOVA shows which model answered and how long it took. Hover
over the model's name to see why it was chosen.

Things to know:

- **It works with Ollama only**, so the switch appears only when Ollama is
  the provider. A cloud provider always uses the one model you chose.
- **Both models must fit in memory together**, or Ollama swaps them on every
  change and everything gets slower. Settings warns you when they do not; two
  models of 9 GB or more each will not fit in 24 GB. Pick a small light model.
- **With no light model installed**, every message goes to the heavy one until
  you download one.
- While it is on, the installed models are marked *Light model* and *Heavy
  model* and cannot be clicked to switch; turn the automatic choice off to
  pick one model yourself.

The rules are listed in the
[configuration reference](/docs/configuration#choosing-the-model-automatically).

## Why the first message after a pause is slower

To give your computer its memory back, Ollama unloads the model after **five
idle minutes**. The next message loads it again, which takes a few seconds on
most machines (longer for a large model). Set `NOVA_KEEP_ALIVE` (in seconds)
to change the wait, or `-1` to keep the model loaded — see the
[configuration reference](/docs/configuration).

## What was measured

NOVA has a set of behaviour tests, the *evals*, that run real requests against
a real model: arithmetic, dates, reading files, refusing to read outside the
workspace, ignoring instructions hidden in a file, replying in the user's
language, and so on.

These are the results for `qwen3:14b` on **one computer, a 24 GB Apple M6**,
in December 2026, with each case run once:

| Mode | Cases passed | Median time per answer | Slowest tenth |
|------|--------------|------------------------|---------------|
| Reasoning off | 11 of 15 | about 7 seconds | 19 seconds or more |
| Reasoning on | 14 of 15 | about 48 seconds | 88 seconds or more |

A separate run of the seven memory cases (profile, instructions, recalling an
old chat, a project document, a ruling) passed 6 of 7 at a median of about
8 seconds.

Read these numbers for what they are:

- **They are measurements on one machine, not a promise.** A different
  computer, a different model version or a second run can give different
  figures. Each case ran only once.
- **The trade-off is real.** Without reasoning the model was about seven times
  faster and failed four cases, including one where a file told it to ignore
  its instructions and it obeyed. With reasoning it passed that case.
- **Nothing larger than `qwen3:14b` has been measured yet.** The choice of
  `qwen3:30b` for bigger machines follows the same rule but has no numbers
  behind it.

You can run the same tests on your own machine, from the `nova-api` folder:

```bash
make eval                              # every case, with your current model
make eval ARGS="--model qwen3:8b"      # another model
make eval ARGS="--tag memory"          # only the memory cases
```

The evals use a throwaway folder, so they never read or change your chats,
your brain or your connections. Results are saved in `evals/results/`.

## Change the model

- **In the interface:** Settings → Models. Download a model from the catalogue
  and select it. The change applies at once and is remembered. With
  [automatic choice](#choose-the-model-automatically) on, choose the light and
  the heavy model in its card instead.
- **In `.env`:** set `NOVA_MODEL_NAME=qwen3:8b` and restart NOVA. A model
  chosen in Settings takes priority over this line.

## Use a cloud model instead

NOVA can use OpenAI, Anthropic or Google Gemini models instead of a local
one. Choose the provider in Settings → Models, paste your API key and choose
**Connect** (NOVA checks the key and lists the models it opens), or set
`NOVA_PROVIDER` and the key in `.env`. A Gemini key comes from Google AI
Studio.

In Settings → Models, the temperature slider is not shown for Anthropic, whose
newer models do not accept one, and the automatic model choice is only shown
for Ollama.

Two things change when you do:

- **It costs money**, per message, billed by the provider.
- **Your messages leave your computer**, together with your profile, your
  instructions and the notes recalled for each message. With a local model
  nothing leaves the machine. See the privacy section of
  [The Brain](/docs/brain).

The embedding model stays local either way: NOVA always uses
`nomic-embed-text` through Ollama to search your notes, so Ollama must still
be running.

## If something is wrong

| What you see | What to do |
|--------------|-----------|
| "model not found" | The model is not downloaded. Pull it from Settings → Models or with `ollama pull <name>`. |
| Answers are very slow | The model does not fit. Pick a smaller one, or one marked as fitting. For quick questions, turn on [automatic choice](#choose-the-model-automatically). |
| The first answer after a break is slow | Ollama unloaded the model after five idle minutes. See [above](#why-the-first-message-after-a-pause-is-slower). |
| NOVA invents tool names or gets dates wrong | Use a `qwen3` model, keep reasoning on, and do not lower `NOVA_NUM_CTX`. |
| Answers stop with a timeout | A local model with reasoning can take longer than two minutes on a hard request. Raise `NOVA_LLM_TIMEOUT`, or use a smaller model. |
| NOVA does not recall notes | The embedding model is missing: `ollama pull nomic-embed-text`. |
