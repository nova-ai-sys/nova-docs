---
title: Configuration reference
slug: configuration
category: Reference
order: 2
icon: Wrench
summary: Every setting NOVA reads, with its default and what it does - and the six most people ever need.
---

**NOVA works without any configuration.** Every setting has a default, and the
ones people change most — the provider, the model, the API keys — can be set
from **Settings** in the interface.

This page lists every environment variable NOVA reads. You will probably never
need more than the first table.

## Where settings go

Settings are read from a file called `.env` in the `nova-api` folder. The file
is optional.

1. To create it, copy the example: `cp .env.example .env`
2. Open `.env` in any text editor. Each line is `NAME=value`. A line that
   starts with `#` is a comment and is ignored.
3. **Restart NOVA** after changing it: `make down && make up` with Docker, or
   `Ctrl+C` and `make dev` natively.

Three things to know:

- **Settings changed in the interface win.** The provider, model, temperature,
  Ollama address, API keys and the automatic model choice you set in Settings are saved to
  `data/settings.json` and take priority over `.env` from then on.
- **API keys in that file are encrypted.** An API key typed into Settings is
  stored in `data/settings.json` encrypted, with the same key as your sign-in
  tokens (see [Secrets and the encryption key](#secrets-and-the-encryption-key)),
  and the file is readable by your user only. A file written by an older
  version is encrypted in place the first time NOVA starts. Keys you put in
  `.env` stay in `.env` as you wrote them.
- **An empty value counts as not set** for most settings, so `NAME=` is the
  same as leaving the line out.

## The settings most people need

| Setting | Default | What it does |
|---------|---------|--------------|
| `NOVA_PROVIDER` | `ollama` | Where the model runs: `ollama` (on this computer), `openai`, `anthropic` or `gemini`. |
| `NOVA_MODEL_NAME` | chosen for your computer | The chat model. Leave it unset and NOVA picks one for the computer's memory — see [Choosing a model](/docs/models). |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Where Ollama is. Change it only if Ollama runs on another machine or port. |
| `OPENAI_API_KEY` | _(none)_ | Your OpenAI key. Only needed when the provider is `openai`. |
| `ANTHROPIC_API_KEY` | _(none)_ | Your Anthropic key. Only needed when the provider is `anthropic`. |
| `GEMINI_API_KEY` | _(none)_ | Your Google AI Studio key. Only needed when the provider is `gemini`. `GOOGLE_API_KEY` is read if this is not set. |
| `TAVILY_API_KEY` | _(none)_ | A key for better [web search](/docs/web-search). Without it NOVA uses DuckDuckGo. |

Everything below is optional.

## The model

| Setting | Default | What it does |
|---------|---------|--------------|
| `NOVA_TEMPERATURE` | `0.7` | How varied the answers are. Lower is more predictable. Not sent to Anthropic models. |
| `NOVA_NUM_CTX` | `16384` | The context size asked of Ollama, in tokens. Smaller values make the model lose its instructions and tools. Lower it only if memory is tight. |
| `NOVA_REASONING` | _(on)_ | For models that can think (`qwen3`, `deepseek-r1`): unset or `true` thinks, `false` does not. Models that always think ignore `false`. With Gemini, `false` asks for no thinking and unset lets the model decide. See [Choosing a model](/docs/models). |
| `NOVA_KEEP_ALIVE` | `300` | Seconds Ollama keeps the model loaded after an answer; then it frees the memory and the next message loads it again. `-1` keeps it loaded. |
| `NOVA_LLM_TIMEOUT` | `120` | Seconds NOVA waits for the model before giving up. |
| `NOVA_OPENAI_BASE_URL` | `https://api.openai.com/v1` | The OpenAI endpoint. Change it only to use a proxy or a compatible gateway. |
| `NOVA_ANTHROPIC_BASE_URL` | `https://api.anthropic.com` | The Anthropic endpoint. Same remark. |
| `NOVA_GEMINI_BASE_URL` | `https://generativelanguage.googleapis.com` | The Gemini endpoint. Same remark. |
| `NOVA_MODELS_PATH` | _(none)_ | Where the model files are stored. Only used by the system monitor, to mark the disk that holds them. Falls back to `OLLAMA_MODELS`, then to `~/.ollama/models`. |
| `OLLAMA_MODELS` | _(none)_ | Ollama's own variable for its model folder. NOVA reads it only as the fallback above. |

### Choosing the model automatically

**Settings → Models → Choose the model automatically** sends each message to
one of two local models: a light one for simple messages, which answers
faster, and a heavy one for the rest. It works only with Ollama, so the switch
is shown only when Ollama is the provider; a cloud provider always uses its
one model. These are set only in the interface and
saved to `data/settings.json`:

| Setting | Default | What it does |
|---------|---------|--------------|
| `routing_enabled` | `false` | Turns automatic choice on. |
| `light_model` | `qwen3:4b` if installed | The model for simple messages. With none installed, every message goes to the heavy model. |
| `heavy_model` | the active model | The model for everything else, and for routines and other agents. |

A message goes to the heavy model when files are attached, the chat is in a
project, the previous reply came from several agents, it contains code, it is
longer than 400 characters, it asks for several steps ("y luego", "and then",
a numbered list), it asks for analysis, a comparison, a report, a plan, a
summary, programming or debugging, or a long translation, or the conversation
already has 40 messages. Anything else — greetings, short questions, dates,
quick facts, a reminder or a routine — goes to the light model. The rules
make no model call of their own.

If the light model fails, or the turn turns out to need several agents, it
moves to the heavy model. Under each reply NOVA shows which model answered
and how long it took; hover over it to see why. See
[Choosing a model](/docs/models#choose-the-model-automatically). Two large models (9 GB or more each) do not fit in
24 GB together, and Ollama would swap them on every change: pick a small light
model.

## The brain and memory

See [The Brain](/docs/brain) and [Memory across chats](/docs/memory).

| Setting | Default | What it does |
|---------|---------|--------------|
| `NOVA_SYS_DIR` | `nova-sys`, next to the repositories | NOVA's system folder. The notes are in its `brain` folder and the search index in `.index`. |
| `NOVA_BRAIN_PROFILE_TOKENS` | `1200` | Tokens your instructions and profile may take in every prompt. Each gets half; a project's instructions get the same half again. |
| `NOVA_BRAIN_RECALL_TOKENS` | `1500` | Tokens of recalled notes added to each message, at most. |
| `NOVA_BRAIN_RECALL_CHUNKS` | `6` | Passages recalled per message, at most. |
| `NOVA_BRAIN_WRITE_DELAY` | `45` | Seconds a chat must be quiet before NOVA writes it up in the brain. |
| `NOVA_BRAIN_PROFILE_LINES` | `40` | Lines NOVA has learnt that stay in the profile. Older ones move to an archive note. |
| `MEMORY_DB_PATH` | `data/nova_memory.db` | The database for projects, reviews and which project a chat belongs to. Not knowledge, so not in the brain. |
| `CHROMA_PERSIST_DIR` | `data/chroma` | Where the **old** document index was. Read only once, by the migration from an older version. See [What's new](/docs/whats-new). |

## Tools, files and generated code

See [Code Execution](/docs/code-execution) and [Tools](/docs/tools).

| Setting | Default | What it does |
|---------|---------|--------------|
| `NOVA_WORKSPACE_DIR` | `~/NOVA` | The only folder the file tools may read. |
| `CODE_EXEC_MODE` | `seatbelt` on macOS, `subprocess` elsewhere | Where generated Python runs: `seatbelt` (macOS's built-in sandbox: no network, no access to your files outside the workspace), `sandbox` (the isolated container), `subprocess` (on this computer, limited but not isolated; every run asks for your confirmation) or `disabled`. Docker always uses `sandbox`. |
| `CODE_EXEC_TIMEOUT` | `30` | Seconds a piece of generated code may run. |
| `NOVA_SANDBOX_URL` | `http://sandbox:8080` | Where the sandbox container answers. Only read in `sandbox` mode. Running natively against the container, use `http://localhost:8080`. |
| `NOVA_CONFIRM_ACTIONS` | `on` | Ask for your confirmation before sending, creating or deleting anything on a connected service, and before running code in `subprocess` mode. `off` removes the question. |
| `ACTIONS_PATH` | `data/pending_actions.json` | Where actions waiting for your confirmation are kept. |

The sandbox container reads three settings of its own. They are set on the
container, not in `.env`:

| Setting | Default | What it does |
|---------|---------|--------------|
| `SANDBOX_PORT` | `8080` | Port the sandbox listens on. |
| `SANDBOX_MAX_TIMEOUT` | `120` | The longest run the sandbox accepts, in seconds, whatever it is asked. |
| `SANDBOX_CONCURRENCY` | `2` | How many pieces of code may run at once. |

## Connected services

See [Connected services](/docs/connections).

| Setting | Default | What it does |
|---------|---------|--------------|
| `NOVA_PUBLIC_URL` | `http://localhost:5173` | The address you open NOVA at. Sign-in return addresses are built from it: `{NOVA_PUBLIC_URL}/api/v1/connections/{provider}/callback`. |
| `NOVA_ENCRYPTION_KEY` | _(generated)_ | The key that encrypts stored sign-in tokens and the API keys saved from Settings. Left empty, a key is created once and kept in your system's keychain, or in a key file outside `data/` (see [below](#secrets-and-the-encryption-key)). Changing it makes every stored connection and saved API key unreadable. |
| `NOVA_KEYCHAIN` | `on` | `off` keeps the generated key in the key file instead of the system keychain. |
| `NOVA_KEY_DIR` | _(per user)_ | The folder for the key file: `~/Library/Application Support/NOVA` on macOS, `%APPDATA%\NOVA` on Windows, `~/.config/nova` on Linux. |
| `CONNECTIONS_DB_PATH` | `data/nova_connections.db` | The database holding the encrypted tokens. |

Sign-in without a secret. These are client **ids**, which are not secrets:

| Setting | Default | What it does |
|---------|---------|--------------|
| `NOVA_GOOGLE_CLIENT_ID` | _(none)_ | The public client NOVA signs in to Google with. |
| `NOVA_MICROSOFT_CLIENT_ID` | _(none)_ | The same for Microsoft. |
| `NOVA_GITHUB_CLIENT_ID` | _(none)_ | The same for GitHub, used with a device code. |
| `NOVA_GOOGLE_CLIENT_SECRET` | _(none)_ | Google only. A "Desktop app" client comes with a secret that Google documents as not confidential, and Google may ask for it. Leave it empty unless sign-in fails without it. |
| `NOVA_GITHUB_APP_SLUG` | _(none)_ | GitHub only. The short name of the client when it is a GitHub App, so NOVA can link to the page where you install it on your account. |

Your own application with a secret. Normally you enter these in the interface,
where they are stored encrypted; the variables are for scripted installs:

| Setting | Default | What it does |
|---------|---------|--------------|
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | _(none)_ | Your own Google application. Both must be set. |
| `MICROSOFT_CLIENT_ID`, `MICROSOFT_CLIENT_SECRET` | _(none)_ | Your own Microsoft application. Both must be set. |
| `MICROSOFT_TENANT_ID` | `common` | `common` accepts any personal or work account. A tenant id restricts sign-in to that organisation. |
| `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET` | _(none)_ | Your own GitHub application. Both must be set. |

Order of priority, for each service: an application saved in the interface,
then these variables, then the `NOVA_*_CLIENT_ID` public client.

## Routines

| Setting | Default | What it does |
|---------|---------|--------------|
| `SCHEDULER_DB_PATH` | `data/nova_scheduler.db` | The database of [routines](/docs/scheduler), their run history and the inbox. |

## Multi-agent

See [Multi-agent](/docs/multi-agent).

| Setting | Default | What it does |
|---------|---------|--------------|
| `NOVA_PLANNER_GATE` | `on` | Skips the planner for short, single-job messages. `off` sends every message to the planner. |
| `NOVA_TASK_MAX_STEPS` | `6` | Model calls one task may make. |
| `NOVA_TASK_MAX_TOOL_CALLS` | `8` | Tool calls one task may make. |
| `NOVA_TASK_MAX_SECONDS` | `180` | Time one task may take. |
| `NOVA_TASK_MAX_REPEATS` | `1` | Times the same tool call, with the same arguments, may repeat before the task is stopped. |
| `NOVA_TASK_MAX_ATTEMPTS` | `2` | Attempts per task, retries included. |
| `NOVA_TASK_RETRY_BACKOFF` | `1.0` | Seconds to wait before a retry. |
| `NOVA_A2A_PEERS` | _(none)_ | Addresses of other A2A agents, separated by commas. Their skills are added to the planner's catalogue. |
| `NOVA_A2A_PEER_TOKENS` | _(none)_ | Bearer tokens for those agents, as `<address>=<token>` pairs separated by commas. A NOVA peer expects its own `NOVA_A2A_TOKEN`. |
| `NOVA_A2A_TOKEN` | _(none)_ | The bearer token agents on other machines must send to give NOVA a task (`POST /a2a`). Programs on this computer need none. Unset, NOVA takes tasks only from this computer. |

The six `NOVA_TASK_*` values must be positive numbers. Zero, a negative number
or anything that is not a number is ignored and the default is used.

## The API, logs and network

| Setting | Default | What it does |
|---------|---------|--------------|
| `NOVA_ENV` | `development` | `production` writes logs as JSON instead of the coloured console format. |
| `NOVA_LOG_LEVEL` | `INFO` | `DEBUG` shows much more detail in the logs. |
| `NOVA_ALLOW_LAN` | `false` | NOVA has no login, so by default it answers this computer only: the API listens on `127.0.0.1` and refuses requests addressed to anything but this computer. `true` opens the API and the development interface to your local network (a phone on the same Wi-Fi, for example). Anyone on that network can then use NOVA. |
| `NOVA_HOST` | `127.0.0.1` | The address `make dev` and `make api` listen on. `0.0.0.0` when `NOVA_ALLOW_LAN=true`. |
| `NOVA_CORS_ORIGINS` | _(none)_ | Extra web addresses allowed to call the API directly, separated by commas. This computer is always allowed, the home network only with `NOVA_ALLOW_LAN=true`; `*` is ignored. |
| `MCP_TRANSPORT` | `stdio` | How NOVA's own [MCP servers](/docs/mcp) talk when you start them by hand: `stdio` or `http`. |

Tracing with LangSmith. These three are read by the LangChain library, not by
NOVA's own code:

| Setting | Default | What it does |
|---------|---------|--------------|
| `LANGCHAIN_TRACING_V2` | `false` | `true` sends traces of every model call to LangSmith. That sends your conversations to LangSmith. |
| `LANGCHAIN_API_KEY` | _(none)_ | Your LangSmith key. |
| `LANGCHAIN_PROJECT` | _(none)_ | The LangSmith project the traces go to. |

The roadmap widget:

| Setting | Default | What it does |
|---------|---------|--------------|
| `GITHUB_TOKEN` | _(none)_ | A GitHub personal access token with the `read:project` scope. |
| `GITHUB_PROJECT_OWNER` | `thisisrobyn` | The owner of the GitHub project shown. |
| `GITHUB_PROJECT_NUMBER` | `3` | The number of that project. |

## Docker only

These are read by `docker compose`, from `.env` or from your shell. They decide
what the containers are given; NOVA itself does not read them.

| Setting | Default | What it does |
|---------|---------|--------------|
| `NOVA_UI_PORT` | `5173` | The port you open NOVA on. |
| `NOVA_UI_BIND` | `127.0.0.1` | The address that port is published on. `0.0.0.0`, together with `NOVA_ALLOW_LAN=true`, opens NOVA to your local network. |
| `NOVA_DATA_DIR` | `./data` | The folder for chats, databases and settings. |
| `NOVA_WORKSPACE` | `~/NOVA` | The folder shared with NOVA as its workspace, read-only. |
| `NOVA_SYS_DIR` | `../nova-sys` | The system folder that holds the brain. The same folder NOVA uses natively. |
| `NOVA_DOCKER_OLLAMA_URL` | `http://host.docker.internal:11434` | Where Ollama is, as seen from inside the container. |

Under Docker these are fixed by `compose.yaml` and a value in `.env` is
overridden: `OLLAMA_BASE_URL`, `CODE_EXEC_MODE` (`sandbox`),
`NOVA_SANDBOX_URL`, `NOVA_WORKSPACE_DIR`, the path NOVA sees for
`NOVA_SYS_DIR`, and `NOVA_KEYCHAIN` (`off`) with `NOVA_KEY_DIR`: a container
has no keychain, so the encryption key lives in its own Docker volume
(`keys`), apart from `data/`.

The API listens on `0.0.0.0` inside its container, which is how the interface
container reaches it, but publishes no port of its own. To call it directly
from this computer, publish it on loopback only, `127.0.0.1:8000:8000`, never
plain `8000:8000`.

## Development only

| Setting | Default | What it does |
|---------|---------|--------------|
| `NOVA_FRONTEND_DIR` | `../nova-frontend` | Where `make dev` looks for the web interface. |
| `EVAL_CODE_EXEC_MODE` | `subprocess` | Where generated code runs during `make eval`. |

## The web interface

These belong to `nova-frontend`, not to the API. They are read when the
interface is built or served by its development server, from a `.env` file in
the `nova-frontend` folder.

| Setting | Default | What it does |
|---------|---------|--------------|
| `VITE_API_URL` | _(empty)_ | The address of the API. Empty means the same address as the interface, which is right for both ways of running NOVA. |
| `VITE_API_PROXY_TARGET` | `http://127.0.0.1:8000` | Where the development server forwards `/api`. |
| `VITE_DOCS_BUNDLE_URL` | _(none)_ | An address to load this documentation from. Without it the copy shipped with the interface is used. |
| `VITE_ALLOWED_HOSTS` | _(none)_ | Extra host names allowed to reach the development server, separated by commas. |
| `VITE_TUNNEL_HOST` | _(none)_ | The public host name of an HTTPS tunnel in front of the development server. |
| `NOVA_ALLOW_LAN` | `false` | The same switch as the API's: the development server listens on `127.0.0.1` unless it is `true`. |

## Settings that are no longer read

If your `.env` comes from an older version, these lines do nothing now and can
be deleted:

| Setting | What happened |
|---------|---------------|
| `RAG_CONTEXT_CHUNKS`, `RAG_CONTEXT_MAX_DISTANCE` | The knowledge base they tuned was replaced by the brain. Use `NOVA_BRAIN_RECALL_CHUNKS`. |
| `NOVA_API_HOST`, `NOVA_API_PORT` | Nothing reads them. The API listens on port 8000; under Docker you reach NOVA on `NOVA_UI_PORT`. |
| `VITE_GITHUB_TOKEN`, `VITE_GITHUB_PROJECT_OWNER`, `VITE_GITHUB_PROJECT_NUMBER` | They belong to the public site (`nova-landing`), not to NOVA. |

## Secrets and the encryption key

Sign-in tokens, your own applications' client secrets and the API keys saved
from Settings are encrypted before they are written to disk. The key that
opens them is kept apart from them, so a copy of the `data/` folder alone
does not expose them:

1. `NOVA_ENCRYPTION_KEY`, when you set it.
2. Otherwise your system's keychain: Keychain on macOS, Credential Manager on
   Windows, Secret Service on Linux. The first time NOVA reads it, macOS may
   ask whether Python may use it; choose **Always Allow**.
3. Without a keychain, a key file readable by your user only, in
   `NOVA_KEY_DIR`.

Older versions kept the key in `data/.connection_key`. NOVA moves it on its
first start: it checks that the key opens your stored tokens, saves it in the
keychain (or the key file), reads it back, and only then deletes the old file.
A key that does not open the tokens is left where it is. Nothing needs to be
done by hand.

If the keychain is locked or access is denied, NOVA does not make a new key
(that would orphan the old one): connections read as signed out until the
keychain can be read again.

## Files NOVA keeps

Not settings, but useful to know when you back up or reset:

| Path | What it holds |
|------|---------------|
| `nova-sys/brain/` | The brain: every note. Plain text. |
| `nova-sys/.index/` | The search index. Safe to delete; NOVA rebuilds it. |
| `nova-api/data/sessions/` | The full messages of each chat. |
| `nova-api/data/settings.json` | Settings changed in the interface. API keys in it are encrypted. |
| `nova-api/data/nova_memory.db` | Projects and reviews. |
| `nova-api/data/nova_connections.db` | Sign-in tokens, encrypted. |
| System keychain, entry `NOVA` / `connection-encryption-key` | The key those tokens and API keys are encrypted with, unless `NOVA_ENCRYPTION_KEY` is set. Without a keychain: `connection.key` in the `NOVA_KEY_DIR` folder. Back it up separately from `data/`: without it the tokens cannot be read. |
| `nova-api/mcp_servers.json` | The [MCP servers](/docs/mcp) you added. Not there until you create it. |
| `nova-api/data/nova_scheduler.db` | Routines, their history and the inbox. |
| `nova-api/data/pending_actions.json` | Actions waiting for your confirmation. |
