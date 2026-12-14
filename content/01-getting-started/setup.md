---
title: Setup Guide
slug: setup
category: Getting Started
order: 1
icon: Rocket
summary: Run NOVA on your own computer from scratch, step by step, with what each step does and how to check it worked.
---

> **NOVA 1.0 is a public beta.** Everything in this guide works. One-click
> sign-in to Google, Microsoft and GitHub is not switched on yet, so those
> services say *Coming soon* in Connections. See
> [What's new in 1.0 Beta](/docs/whats-new).

This guide takes you from a computer with nothing installed to NOVA answering
in your browser. It assumes no previous experience with Ollama, Python tooling
or Node.js: every step says what it does, why NOVA needs it, and how to check
that it worked before you move on.

The commands are for **macOS** with [Homebrew](https://brew.sh). On
**Windows 10 or 11** the steps are the same, in PowerShell: each step has its
Windows commands under *On Windows*, and [Before you start on
Windows](#before-you-start-on-windows) comes first. On **Linux** the steps are
the same as on macOS; *On Linux* notes say how to install the tools.

## How NOVA fits together

NOVA is four pieces that run on your machine. Knowing them makes every later
step make sense:

| Piece | What it is | Where it comes from |
|-------|------------|---------------------|
| **Ollama** | The program that runs the AI models. It does the "thinking". | Installed on your computer |
| **The models** | The AI itself: one model to chat, one to search your notes and documents. | Downloaded through Ollama |
| **nova-api** | NOVA itself: the agent, its tools, its memory and the API. Written in Python. | The `nova-api` repository |
| **nova-frontend** | The web page you chat in. Written in TypeScript. | The `nova-frontend` repository |
| **The brain** | Everything NOVA remembers, as a folder of notes you can read. | Created by NOVA in `nova-sys`, next to the two repositories |

Nothing leaves your computer unless you ask for it (a web search, a connected
Gmail account): there is no NOVA server and no account to create.

There are two ways to run the last two pieces:

- **With Docker** (recommended): one command starts the API, the web page and
  the code sandbox in containers. Fewer tools to install, and code the agent
  writes runs isolated from your files.
- **Natively**: you install Python and Node.js tooling and start the API and
  the web page in two terminals. Best if you want to change NOVA's own code.

Either way, **Ollama always runs directly on your computer**, never in a
container: containers on a Mac cannot use the GPU, and without it every answer
would be many times slower.

## Before you start on Windows

Skip this on macOS and Linux.

**Use PowerShell.** Open it from the Start menu (type *PowerShell*). An
ordinary window is enough: nothing in this guide needs *Run as
administrator*. The tools are installed with **winget**, which comes with
Windows 10 and 11; if `winget --version` says it is not recognised, install
*App Installer* from the Microsoft Store.

**Open a new PowerShell window after each install.** A window that was already
open does not see a tool installed after it started, and says the command
is not recognised.

**Let PowerShell run scripts.** By default Windows refuses to run PowerShell
scripts, and both NOVA's launcher (`dev.ps1`) and npm (`npm.ps1`) are
scripts. Allow them for your own user, once:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

`RemoteSigned` runs scripts that are on your computer, including the ones you
clone with Git, and still refuses unsigned scripts downloaded from the internet
in a browser. It changes nothing for other users and needs no administrator.
If you would rather leave the policy alone, start NOVA with
`powershell -ExecutionPolicy Bypass -File .\dev.ps1` and type `npm.cmd`
wherever this guide says `npm`.

## Step 1. Install and start Ollama

**What it does:** Ollama downloads AI models and runs them on your computer's
GPU. NOVA talks to it the way a website talks to a server, at
`http://localhost:11434`.

```bash
brew install ollama
```

Two settings make the model's working memory (its *context*) take half the
space, so NOVA's long conversations fit in the GPU even on a laptop:

```bash
launchctl setenv OLLAMA_FLASH_ATTENTION 1
launchctl setenv OLLAMA_KV_CACHE_TYPE q8_0
```

`launchctl setenv` only lasts until you restart your Mac. After a restart, run
those two lines again before starting Ollama.

Now start Ollama in the background, so it keeps running when you close the
terminal:

```bash
brew services start ollama
```

**Check it worked:**

```bash
curl localhost:11434/api/version
```

You should see something like `{"version":"0.x.y"}`. If you get *Connection
refused*, Ollama is not running: try `brew services restart ollama`.

To stop Ollama later: `brew services stop ollama`. To watch what it is doing
(useful when something goes wrong), stop the service and run it in the
foreground instead, where its log scrolls past:

```bash
OLLAMA_FLASH_ATTENTION=1 OLLAMA_KV_CACHE_TYPE=q8_0 ollama serve
```

**On Windows:**

```powershell
winget install Ollama.Ollama
```

Ollama starts by itself once installed, and again every time you sign in to
Windows; its icon sits in the notification area, by the clock. The two memory
settings are user environment variables. `setx` keeps them across restarts:

```powershell
setx OLLAMA_FLASH_ATTENTION 1
setx OLLAMA_KV_CACHE_TYPE q8_0
```

Ollama reads them when it starts, so quit it (right-click its icon → *Quit
Ollama*) and open it again from the Start menu. To check it worked, open a new
PowerShell window and type `curl.exe`, not `curl`, which in Windows PowerShell
is a different command:

```powershell
curl.exe localhost:11434/api/version
```

If you get *Failed to connect*, Ollama is not running: open it from the Start
menu.

**On Linux:** Ollama's install script sets it up as a service that starts on
its own:

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

## Step 2. Download the models

NOVA needs two models.

**The embedding model** turns text into numbers so NOVA can find the right
notes and the right passages of your documents. It is small and required:

```bash
ollama pull nomic-embed-text
```

**The chat model** is the one that talks to you and decides which tools to
use. NOVA chooses it for you from how much memory (RAM) your computer has —
on a Mac, Apple menu → About This Mac; on Windows, Settings → System → About,
*Installed RAM* — but you have to download it:

| Your computer's memory | Model NOVA will use | Download size |
|-------------------|---------------------|---------------|
| 8 GB | `qwen3:4b` | 2.5 GB |
| 16 GB | `qwen3:8b` | 5.2 GB |
| 24 GB | `qwen3:14b` | 9.3 GB |
| 48 GB or more | `qwen3:30b` | 18.6 GB |

Pull the one on your row, for example:

```bash
ollama pull qwen3:8b
```

Bigger models answer better but need more memory and run slower. A model that
does not fit in memory still works, but very slowly. You can switch model at
any time from NOVA's settings, and download more models from there too.
[Choosing a model](/docs/models) explains the choice and what was measured.

**Check it worked:**

```bash
ollama list
```

Both models should be listed. To try the chat model on its own:
`ollama run qwen3:8b "Say hello"` (type `/bye` to leave).

## Step 3. Get NOVA's code

**What it does:** downloads NOVA's source code. The API and the web page live
in separate repositories; put them **side by side in the same folder**, because
the Docker setup looks for the web page next to the API.

```bash
mkdir -p ~/dev && cd ~/dev
git clone https://github.com/nova-ai-sys/nova-api.git
git clone https://github.com/nova-ai-sys/nova-frontend.git
```

**On Windows,** install Git first, then clone in a new PowerShell window:

```powershell
winget install Git.Git
```

```powershell
mkdir -Force ~\dev
cd ~\dev
git clone https://github.com/nova-ai-sys/nova-api.git
git clone https://github.com/nova-ai-sys/nova-frontend.git
```

That is all the preparation there is. **NOVA needs no settings file**: every
setting has a default, and the model is chosen for your computer.

If you later want to change something — use a cloud model, add a web search
key — you can do most of it from Settings in the interface. The rest goes in
an optional file called `.env`; see the
[configuration reference](/docs/configuration).

```bash
cd nova-api
```

Now choose **step 4a (Docker)** or **step 4b (natively)**.

## Step 4a. Run NOVA with Docker

**What Docker does:** it runs programs in *containers* — sealed boxes with
everything the program needs already inside. You do not install Python or
Node.js; the containers bring their own.

**Install a container engine.** Any of these works with NOVA:

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) — the
  easiest. Check its licence terms if you use it on a work computer.
- [Colima](https://github.com/abiosoft/colima) — free and open source, used
  from the terminal: `brew install colima docker docker-compose`, then
  `colima start`.
- [Podman](https://podman.io) — also free; use `podman compose` wherever this
  guide says `docker compose`.

**Check it worked:** `docker compose version` prints a version number.

**Start NOVA** (from the `nova-api` folder):

```bash
make up
```

The first run takes several minutes: Docker is building NOVA's three
containers. Later runs start in seconds.

**Check it worked:** open http://localhost:5173. You should see NOVA's chat
page. Say hello.

What `make up` started:

| Container | What it does |
|-----------|--------------|
| `ui` | Serves the chat page, and passes its requests on to the API |
| `api` | NOVA itself. It reaches Ollama on your Mac |
| `sandbox` | A sealed box where code the agent writes runs: no internet, no access to your files beyond the workspace — see [Code Execution](/docs/code-execution) |

Day-to-day commands, all from the `nova-api` folder:

| Command | What it does |
|---------|--------------|
| `make up` | Start NOVA (and rebuild it after you update the code) |
| `make down` | Stop NOVA. Your chats and settings are kept |
| `make logs` | Watch what NOVA is doing; `Ctrl+C` to stop watching |

Your chats, settings and connections are kept in the `data/` folder inside
`nova-api`, and what NOVA remembers is kept in `nova-sys/brain`, next to
`nova-api`. Both are folders on your Mac, not inside the containers, so they
survive stopping and rebuilding.

**On Windows,** install Docker Desktop (it runs on WSL 2, which its installer
sets up). There is no `make` on Windows, so run what `make up` runs. The
compose file finds your workspace through `HOME`, which Windows does not set,
so name it first:

```powershell
mkdir -Force ~\NOVA, ..\nova-sys, data
$env:NOVA_WORKSPACE = "$HOME\NOVA"
docker compose up -d --build
```

Instead of `make down` and `make logs`: `docker compose down` and
`docker compose logs -f --tail=100`. Set `NOVA_WORKSPACE` again in each new
window before `docker compose up`, or put `NOVA_WORKSPACE=C:\Users\<you>\NOVA`
in `.env`.

**From your phone:** NOVA has no login, so it answers this computer only. To
open it from a phone on the same Wi-Fi, add both lines to `.env` in
`nova-api` and run `make up` (on Windows, `docker compose up -d`) again:

```bash
NOVA_UI_BIND=0.0.0.0
NOVA_ALLOW_LAN=true
```

Then open `http://<this-computer's-address>:5173` on the phone
(*Finding this computer's address*, in step 4b below, shows where to look).
**Anyone on that Wi-Fi can then use NOVA**, with your connections and your memory, so only do
it on a network you trust, and remove the two lines when you are done.

## Step 4b. Or run NOVA natively

**Install the tools:**

```bash
brew install uv node
```

- **uv** installs and runs Python programs and their libraries. It reads
  NOVA's list of libraries (`pyproject.toml`) and sets them up in a private
  folder, `.venv`, so they never clash with anything else on your Mac.
- **Node.js** comes with **npm**, which does the same for the web page's
  JavaScript libraries (`package.json` → the `node_modules` folder).

**On Windows:**

```powershell
winget install astral-sh.uv
winget install OpenJS.NodeJS.LTS
```

**On Linux:** install uv with its script, and Node.js 20.19 or newer (the
current LTS) from your package manager or https://nodejs.org:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Check it worked:** `uv --version` and `npm --version` both print a version.

**Install NOVA's Python libraries** (first time only, in `nova-api`):

```bash
make install
```

**Start NOVA:**

```bash
make dev
```

This one command starts both halves in the same terminal: the API on port
8000 and the chat page on port 5173. The first time, it also downloads the
chat page's libraries (`npm install` in `nova-frontend`), which takes a minute.
If Ollama is not answering it tells you so, but starts anyway — Ollama is
started separately, as in step 1.

Both halves reload by themselves when you edit their code. **Press `Ctrl+C`
once to stop both.**

**On Windows,** there is no `make`, and NOVA's Windows launcher, `dev.ps1`,
starts only the API: the chat page runs in a second PowerShell window. In the
first, from `nova-api`:

```powershell
uv sync
.\dev.ps1
```

`uv sync` installs NOVA's Python libraries (first time only; uv also fetches a
suitable Python if you have none). `dev.ps1` starts the API on port 8000 and
reloads it when you edit its code. It does not check Ollama, so if NOVA cannot
answer, look at step 1 again. In a second window:

```powershell
cd ~\dev\nova-frontend
npm install
npm run dev
```

`npm install` is needed the first time only. Stop each half with `Ctrl+C` in
its own window.

**Check it worked:**

- http://localhost:8000/health should show `"status":"ok"` and
  `"ollama":"connected"`. If Ollama says `unreachable`, go back to step 1.
- http://localhost:5173 should show NOVA's chat page. Say hello. (If something
  else already uses port 5173, the page opens on the next free port; the
  terminal shows which, on the line starting with `Local:`.)

If you prefer the two halves in separate terminals — to read each one's log
on its own — run `make api` in `nova-api` and `npm run dev` in
`nova-frontend` instead. The chat page forwards everything under `/api` to
port 8000, so both must be running.

Natively, NOVA answers this computer only (`127.0.0.1`). To use it from a
phone on the same Wi-Fi, start it with `NOVA_ALLOW_LAN=true` set in the same
terminal, which opens both the API and the chat page to your network:

```bash
NOVA_ALLOW_LAN=true make dev
```

On Windows, set it in **both** PowerShell windows before starting each half:

```powershell
$env:NOVA_ALLOW_LAN = "true"; .\dev.ps1        # nova-api window
$env:NOVA_ALLOW_LAN = "true"; npm run dev      # nova-frontend window
```

Putting it in `.env` is not enough here: the launchers read it from the
terminal. Then open `http://<this-computer's-address>:5173` on the phone.
**NOVA has no login: anyone on that Wi-Fi can use it**, with your connections
and your memory, so only do this on a network you trust. Start NOVA without
the setting to close it again.

**Finding this computer's address** (it looks like `192.168.1.20`): on a Mac,
System Settings → Wi-Fi → Details; on Windows, `ipconfig` in PowerShell, the
*IPv4 Address* line; on Linux, `hostname -I`. Windows may ask whether to let
Python and Node.js through its firewall the first time: allow them on
private networks only.

One difference from Docker: natively, code the agent writes runs on your
computer. On a Mac it runs inside macOS's own sandbox (no internet, no access
to your files outside the workspace), with nothing to install. On Linux and
Windows it runs **with your permissions**, limited but not isolated, so NOVA
shows you the code and asks you to confirm each run first, and warns about it
in the API's log. To isolate it there, run only the sandbox container and
point NOVA at it, or set `CODE_EXEC_MODE=disabled` — see
[Code Execution](/docs/code-execution).

## Step 5. Give NOVA files to read

NOVA's file tools can read **one folder only**, `~/NOVA` (the `NOVA` folder in
your home folder), created the first time NOVA starts. Copy a file there and
ask about it by name:

> What's the total of the revenue column in sales.csv?

NOVA refuses to read anything outside that folder, even when asked. That is on
purpose: NOVA reads web pages and emails other people wrote, and one of them
could try to make it read your private files.

That folder is for files you want NOVA to work on once. For documents NOVA
should *know* — a contract, a manual, your notes — create a project and add
them there instead. See [Projects and documents](/docs/projects).

## Step 6. See what NOVA remembers

NOVA keeps its memory as plain notes in a folder called the brain. After your
first few chats, have a look:

```bash
ls ~/dev/nova-sys/brain
```

You should see `profile.md`, `instructions.md` and a few folders. Open
`profile.md` in any text editor: it is what NOVA knows about you, and you can
change it. To tell NOVA how to behave, open **Personalisation** in the
sidebar.

- [The Brain](/docs/brain) explains the folder and how to open it in Obsidian.
- [Memory across chats](/docs/memory) explains how NOVA uses it.
- [Personalisation](/docs/personalisation) explains the two notes NOVA reads
  in every chat.

## Step 7. Optional extras

- **Web search** works out of the box through DuckDuckGo. For better results,
  get a free key at https://tavily.com and set `TAVILY_API_KEY` in `.env`.
- **Gmail, Outlook, calendars and GitHub:** open **Connections** in the
  sidebar; the walkthrough is in [Connected services](/docs/connections).
  NOVA asks for your confirmation before it sends, creates or deletes anything.
- **Routines:** have NOVA do something on a schedule, with the results in
  your inbox — see [Routines and the inbox](/docs/scheduler).
- **Cloud models:** to use OpenAI, Anthropic or Gemini instead of Ollama, set the key in
  NOVA's settings.

To create a `.env`, copy the example (`cp -n .env.example .env` in
`nova-api`; `-n` never overwrites one you already have) and edit it. In
PowerShell: `if (-not (Test-Path .env)) { Copy-Item .env.example .env }`, then
`notepad .env`. After
changing `.env`, restart NOVA: `make down && make up` with Docker, or `Ctrl+C`
and `make dev` natively (on Windows, `.\dev.ps1` and `npm run dev`).

## Reference: the settings people change

Every setting, with its default, is in the
[configuration reference](/docs/configuration). These are the common ones:

| Setting | Default | What it does |
|---------|---------|--------------|
| `NOVA_PROVIDER` | `ollama` | `ollama`, `openai` or `anthropic` |
| `NOVA_MODEL_NAME` | chosen for your computer | Chat model (also selectable in the UI) |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Where Ollama is, when running natively |
| `NOVA_NUM_CTX` | `16384` | How much conversation the model sees at once. Smaller values make it forget its tools |
| `NOVA_REASONING` | _(on)_ | `false` turns thinking off for models that can think: faster, less careful |
| `NOVA_TEMPERATURE` | `0.7` | Creativity, 0–2 |
| `TAVILY_API_KEY` | _(none)_ | Better web search |
| `CODE_EXEC_MODE` | `seatbelt` on macOS, otherwise `subprocess` | Where generated code runs: `seatbelt`, `sandbox`, `subprocess` or `disabled` (Docker always uses `sandbox`) |
| `NOVA_WORKSPACE_DIR` | `~/NOVA` | The only folder the file tools may read |
| `NOVA_SYS_DIR` | `nova-sys`, next to the repositories | The folder that holds the brain |
| `NOVA_CONFIRM_ACTIONS` | `on` | Ask before sending, creating or deleting anything on a connected service |
| `NOVA_ALLOW_LAN` | `false` | `true` opens NOVA to your local network; it has no login |
| `NOVA_PLANNER_GATE` | `on` | Skip the multi-agent planner for short, single-job messages |
| `NOVA_PUBLIC_URL` | `http://localhost:5173` | Base URL for sign-in redirects of connected services |
| `NOVA_LOG_LEVEL` | `INFO` | `DEBUG` for much more detail in the logs |

Docker-only settings, read from `.env` or your shell:

| Setting | Default | What it does |
|---------|---------|--------------|
| `NOVA_UI_PORT` | `5173` | Port of the chat page |
| `NOVA_UI_BIND` | `127.0.0.1` | Address that port is published on; `0.0.0.0` (with `NOVA_ALLOW_LAN=true`) for your network |
| `NOVA_WORKSPACE` | `~/NOVA` | Folder shared with NOVA as its workspace (read-only) |
| `NOVA_DATA_DIR` | `./data` | Where NOVA keeps chats, settings and connections |
| `NOVA_SYS_DIR` | `../nova-sys` | The folder that holds the brain |
| `NOVA_DOCKER_OLLAMA_URL` | `http://host.docker.internal:11434` | Ollama, as seen from inside the container |

For multi-agent budgets (`NOVA_TASK_MAX_*`) and connecting other agents
(`NOVA_A2A_PEERS`, `NOVA_A2A_TOKEN`), see [Multi-agent](/docs/multi-agent).
NOVA connects to no external tool server until you add one to
`mcp_servers.json` — see [MCP](/docs/mcp).

## Troubleshooting

| What you see | What to do |
|--------------|-----------|
| `curl localhost:11434/api/version` → *Connection refused* | Ollama is not running: `brew services restart ollama` |
| Windows: *running scripts is disabled on this system* | Allow scripts once, as in [Before you start on Windows](#before-you-start-on-windows) |
| Windows: *The term 'uv' (or `git`, `npm`, `winget`) is not recognized* | Open a new PowerShell window after installing; if `winget` itself is missing, install *App Installer* from the Microsoft Store |
| Windows: `curl.exe localhost:11434/api/version` → *Failed to connect* | Ollama is not running: open it from the Start menu |
| The chat page says the API is unreachable | Docker: `make logs`. Natively: is `make dev` still running? Look for an error above its last lines |
| `/health` shows `"ollama":"unreachable"` under Docker | Ollama must be running on the Mac itself, not in Docker. Check with the `curl` above |
| "model not found" | `ollama pull <model>`, or pick an installed one in settings |
| Answers are very slow | The model is too big for your memory: try a smaller one. Check you ran the two `launchctl setenv` lines |
| The agent invents tool names or wrong dates | Its context is too small: raise `NOVA_NUM_CTX` |
| "outside the NOVA workspace" | Copy the file into `~/NOVA` |
| "the code sandbox is not reachable" | `docker compose up -d sandbox` in `nova-api` |
| Port 5173 is already in use | Another program uses it: stop it, or set `NOVA_UI_PORT=5174` |
| NOVA does not remember anything between chats | Is `nomic-embed-text` pulled? Did the chat have at least four messages and a minute of quiet? See [Memory across chats](/docs/memory) |
| `redirect_uri_mismatch` when connecting an account | `NOVA_PUBLIC_URL` must match the address registered with the provider — see [Connected services](/docs/connections) |

More answers in the [FAQ](/docs/faq).
