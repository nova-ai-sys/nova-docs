---
title: Code Execution
slug: code-execution
category: Features
order: 7
icon: Code
summary: The sandboxes NOVA runs generated Python in, and the limits that keep it contained.
---

## Where the code runs

`execute_python` runs whatever code the model writes. Where it runs is set by
`CODE_EXEC_MODE`:

| Mode | Where | Isolation |
|------|-------|-----------|
| `sandbox` | The `sandbox` container started by Docker Compose | No network, read-only filesystem, no view of your files except the workspace (read-only) |
| `seatbelt` | A child process on your Mac, inside macOS's built-in sandbox | No network, nothing in your home folder readable except Python and the workspace, writes only to its own scratch folder |
| `subprocess` | A child process on your own machine | Resource limits and an empty environment only — it can read your files and use the network. **Each run waits for your confirmation.** |
| `disabled` | Nowhere | The tool is not offered to the model |

The default is the safest mode that works without installing anything:

- **Docker Compose:** `sandbox`.
- **Natively on macOS:** `seatbelt`. It uses `sandbox-exec`, which ships with
  every Mac. Apple marks it as deprecated for third-party use, but it is what
  the system's own services are confined with and it works on current macOS.
- **Natively on Linux and Windows:** `subprocess`. There is no sandbox that
  works there without installing something, so NOVA logs a warning at startup and shows
  each piece of code as a card you confirm before it runs, the same way it
  asks before sending an email. Confirming runs exactly the code shown. The
  agent does not see the output until the next message, so it cannot fix
  failed code on its own in this mode. `NOVA_CONFIRM_ACTIONS=off` removes the
  question. On Windows the code also runs without the CPU-time and file-size
  limits, which Windows' Python cannot set: the timeout, which ends the run
  and everything it started, is what bounds it there.

The model is told which of these applies: the tool's description ends with
where its code runs in the active mode (NOVA's container, macOS's sandbox, or
your computer once you confirm), so it does not claim more isolation than
there is.

## The macOS sandbox (`seatbelt`)

Each run gets its own policy:

- **No network** at all, local sockets included.
- **Nothing under your home folder or the temporary folder is readable**,
  except the run's own scratch folder, the Python installation NOVA runs on
  and your workspace (`~/NOVA`). NOVA's `data/` folder, `.env`, the brain and
  the encryption key folder stay unreadable even if they sit inside one of
  those.
- **Writes only to the scratch folder**, deleted after the run.

Python's standard library, numpy, pandas and openpyxl are available — whatever
is installed in NOVA's own environment.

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
- gets an empty environment — no API key or token can leak into it (on
  Windows, only what Python needs to start: `SYSTEMROOT`, a `PATH` with
  Python's folder, and `TEMP` pointing into the run's folder)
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
| `CODE_EXEC_MODE` | `sandbox`, `seatbelt`, `subprocess` or `disabled` | `seatbelt` on macOS, `subprocess` elsewhere (`sandbox` under Docker Compose) |
| `NOVA_SANDBOX_URL` | URL of the sandbox | `http://sandbox:8080` |
| `CODE_EXEC_TIMEOUT` | Seconds per run | `30` |
