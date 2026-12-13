---
title: Code Execution
slug: code-execution
category: Features
order: 7
icon: Code
summary: The sandbox NOVA runs generated Python in, and the limits that keep it contained.
---

## Where the code runs

`execute_python` runs whatever code the model writes. Where it runs is set by
`CODE_EXEC_MODE`:

| Mode | Where | Isolation |
|------|-------|-----------|
| `sandbox` | The `sandbox` container started by Docker Compose | No network, read-only filesystem, no view of your files except the workspace (read-only) |
| `subprocess` | A child process on your own machine | Resource limits and an empty environment only — it can read your files and use the network |
| `disabled` | Nowhere | The tool is not offered to the model |

`sandbox` is the default with Docker Compose and the only mode that actually
isolates anything. `subprocess` is the default when you run the API natively
with `make api`, and NOVA logs a warning at startup so the choice is never
silent.

## The sandbox container

The container exists for one reason: the model's code may have been written
under the influence of a web page, an email or a document someone else wrote.
It is locked down accordingly:

- **No network.** It sits on an internal-only Docker network. The API can
  reach it; it cannot reach the internet, your home network or Ollama.
- **Read-only filesystem**, with a small `tmpfs` for scratch files.
- **Your workspace, read-only**, at the path in the `NOVA_WORKSPACE`
  environment variable — so the model can analyse a CSV you put there, and
  can neither change it nor see anything else.
- **No secrets.** None of NOVA's data, tokens or `.env` is mounted into it.
- **Limits.** 1 GB of memory, 2 CPUs and 128 processes for the container;
  inside it, every run also gets a CPU-time limit, a file-size limit and its
  own process group, killed as a whole on timeout.
- **Unprivileged.** Runs as a non-root user with every Linux capability
  dropped and `no-new-privileges`.

numpy, pandas, matplotlib, scipy and openpyxl are installed.

## What each run gets

Whichever mode, every run:

- starts in a fresh temporary directory, deleted afterwards
- gets an empty environment — no API key or token can leak into it
- is killed, children included, when `CODE_EXEC_TIMEOUT` runs out
- has its output capped at 5,000 characters, so a print loop cannot flood
  the model's context

In `subprocess` mode a small import guard also refuses networking and
process modules (`socket`, `urllib`, `subprocess`…). It is a speed bump
against accidents, not a security boundary.

## Self-healing

A failed run comes back to the agent as the tool result, with the traceback
starting at the user's own code. The agent reads it, fixes the code and runs
it again as part of its normal loop.

## Configuration

| Variable | Values | Default |
|----------|--------|---------|
| `CODE_EXEC_MODE` | `sandbox`, `subprocess` or `disabled` | `subprocess` (`sandbox` under Docker Compose) |
| `NOVA_SANDBOX_URL` | URL of the sandbox | `http://sandbox:8080` |
| `CODE_EXEC_TIMEOUT` | Seconds per run | `30` |
