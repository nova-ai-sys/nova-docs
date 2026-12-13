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
| not set (default) | The model's own default. For `qwen3` that is thinking on. |
| `true` | Thinking is forced on. |
| `false` | Thinking is off. Much faster, less careful. |

Turn it off only if you mostly chat and do not use tools or connected
services. It is set in `.env` — see the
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
  and select it. The change applies at once and is remembered.
- **In `.env`:** set `NOVA_MODEL_NAME=qwen3:8b` and restart NOVA. A model
  chosen in Settings takes priority over this line.

## Use a cloud model instead

NOVA can use OpenAI or Anthropic models instead of a local one. Choose the
provider in Settings → Models and enter your API key, or set `NOVA_PROVIDER`
and the key in `.env`.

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
| Answers are very slow | The model does not fit. Pick a smaller one, or one marked as fitting. |
| NOVA invents tool names or gets dates wrong | Use a `qwen3` model, keep reasoning on, and do not lower `NOVA_NUM_CTX`. |
| Answers stop with a timeout | A local model with reasoning can take longer than two minutes on a hard request. Raise `NOVA_LLM_TIMEOUT`, or use a smaller model. |
| NOVA does not recall notes | The embedding model is missing: `ollama pull nomic-embed-text`. |
