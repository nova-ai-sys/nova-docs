---
title: Architecture
slug: architecture
category: Core Concepts
order: 1
icon: Cpu
summary: How the LangGraph loop, the API layer, the brain and the databases fit together.
---

## Overview

NOVA follows a **ReAct** (Reasoning + Acting) pattern powered by **LangGraph**. The system has four layers:

1. **Frontend** -- React 19 + Vite 7 + Tailwind CSS 4 web app where the user interacts via chat
2. **Backend** -- FastAPI server (uvicorn) that manages sessions, streams responses, and exposes the REST endpoints
3. **Orchestrator** -- a supervisor graph that decides whether a request is worth splitting across specialised agents, and runs them if so
4. **Agent** -- LangGraph state machine that reasons and calls tools, with Ollama as the local LLM backend (or OpenAI, Anthropic or Gemini if you choose a cloud provider)

Layers 3 and 4 are alternatives, not a stack. Every turn enters the
orchestrator; a request it declines to split falls through to the single-agent
graph described in this document, which is the path most turns take. See
[Multi-agent](/docs/multi-agent) for the other one.

## Message Flow

```mermaid
flowchart TD
    subgraph browser["Browser — React 19"]
        U["User types a message"]
        RENDER["Answer streams in word by word<br/>live agent diagram updates as it goes"]
    end

    subgraph server["Server — FastAPI"]
        SSE["POST /chat/stream<br/>detached background task"]
        STATE["Build the input state<br/>bind the chat to its project"]
        BUF[("SSE event buffer")]
        BG["After a pause: write the chat up<br/>as notes in the brain"]
    end

    subgraph orchestrator["Orchestrator — LangGraph"]
        PLAN["planner"]
        WORK["executor<br/>specialised agents, in parallel"]
        MERGE["aggregator"]
        SINGLE["fallback<br/>single-agent ReAct loop"]
    end

    U --> SSE --> STATE --> PLAN
    PLAN -- "plan" --> WORK --> MERGE
    PLAN -- "no plan" --> SINGLE
    WORK -. "plan · task · tool events" .-> BUF
    MERGE -. "answer tokens" .-> BUF
    SINGLE -. "answer tokens · tool events" .-> BUF
    BUF --> RENDER
    MERGE --> BG
    SINGLE --> BG
```

Both the SSE event buffer and the LLM token callback reach the graph through
LangGraph's runtime `config`, which is why every node in `agent/orchestrator.py`
annotates its `config` parameter as `Optional[RunnableConfig]` and nothing else:
LangGraph matches that annotation literally and passes `None` for any other
spelling, which costs the live diagram and the streamed answer at once.

## Agent State (`NOVAState`)

The agent keeps a state dictionary (`NOVAState`) that travels through every node:

| Field | Type | Purpose |
|-------|------|---------|
| `messages` | `list[BaseMessage]` | Full conversation history (human, AI, tool) |
| `memory_context` | `str` | The always-on block from the brain: the user's instructions and profile, plus the project's instructions |
| `knowledge_context` | `str` | The notes recalled from the brain for the current message |
| `tool_results` | `list[str]` | Raw tool outputs |
| `iteration_count` | `int` | How many times the agent has looped |
| `total_tokens` | `int` | Cumulative token usage |
| `token_usage` | `dict` | Last turn's prompt/completion/total tokens |

## Orchestrator Nodes (in `agent/orchestrator.py`)

The supervisor graph every turn enters first. It owns the decision of *how many
agents* a request deserves; the single-agent graph below owns what one agent
does with its tools.

### `planner_node`

Turns the request — plus a bounded slice of the conversation, so a follow-up
like "and now the same for Friday" is plannable at all — into a DAG of tasks,
each naming a *skill* rather than an agent. Returning fewer than two tasks is
how it declines: one task is not orchestration, it is a detour, and the run
routes to `fallback` instead.

With [automatic model choice](/docs/models#choose-the-model-automatically) on,
a turn the routing rules call simple skips the planner altogether and goes
straight to `fallback`: one model call instead of two. A turn the planner does
split is moved to the heavy model (`escalated:plan`).

### `executor_node`

Runs the DAG in dependency waves, so independent tasks overlap rather than
queue. Each task executes under its own budget and reports its lifecycle
through the SSE event sink, which is what draws the live diagram in the chat.

### `repair_node`

Asks the planner for a *different* approach to whatever failed, once
(`MAX_REPAIR_ROUNDS`). Tasks that already succeeded keep their artifacts and
are never re-run.

### `aggregator_node`

Merges the workers' artifacts into the single reply the user reads — and this
is the node whose LLM call streams, so the answer types itself out. It has no
tools on purpose: everything that could act has already acted.

### `fallback_node`

Invokes the single-agent graph as a subgraph, rather than reimplementing it.
The brain's context (instructions, profile and recalled notes) and the
invented-tool recovery both live there, and a request that skipped planning deserves every one of them.

## Graph Nodes (the single-agent graph)

### `agent_node` (in `agent/nodes.py`)

1. Gets the model for this turn from `agent/llm.py` (`get_llm()`): the one chosen in Settings, or the light or heavy model when [automatic choice](/docs/models#choose-the-model-automatically) is on
2. Calls `get_tools()`, which returns the local tools, the tools of every connected service and any loaded MCP tools
3. Binds tools to the LLM (`llm.bind_tools(tools)`)
4. Rebuilds the brain's context on every new user message — the always-on block and the recalled notes — so a note edited a moment ago is used
5. Sends `SYSTEM_PROMPT` on its own, then the message history, with a *turn context* message (connected services, the brain's context, the date and time) placed just before the latest user message. The system prompt and the tool schemas are then the same bytes on every turn, so Ollama reuses its cache for them and only reads the new messages
6. Separates a thinking model's reasoning from its answer, and returns the AI response + token usage

### `should_use_tools` (router)

Looks at the last message. If it has `tool_calls` -> go to `tools` node. Otherwise -> end.

### `tools` node (LangGraph `ToolNode`)

Executes whatever tool the LLM requested and returns the result as a `ToolMessage`. Control goes back to `agent_node` so the LLM can use the result.

### Graph rebuild on MCP tool changes

The graph is compiled lazily. When `set_mcp_tools()` is called (at API startup), the graph recompiles with the new tools so the `ToolNode` can execute them. Callers always go through `get_compiled_graph()`, so they get the latest one.

## Tool Registry

Local tools (the file tools read only from the workspace folder, see [Setup](/docs/setup)), plus the tools of connected services and of external MCP servers:

| Tool | Module | Description |
|------|--------|-------------|
| `get_current_datetime` | `tools/datetime_tool.py` | Current date/time in any timezone |
| `convert_timezone` | `tools/datetime_tool.py` | Convert datetime between timezones |
| `calculator` | `tools/calculator.py` | Evaluate math expressions safely |
| `list_directory` | `tools/files.py` | List files in a directory |
| `read_csv` | `tools/files.py` | Read CSV files into text |
| `read_excel` | `tools/files.py` | Read Excel files into text |
| `read_text_file` | `tools/files.py` | Read plain text / code files |
| `count_conversation_tokens` | `tools/conversation_tokens.py` | Count tokens in current conversation |
| `rag_search` | `tools/rag_tool.py` | Search the brain: notes, earlier conversations and the current project's documents |
| `web_search` | `tools/web_search.py` | Search the web (Tavily + DuckDuckGo fallback) |
| `execute_python` | `tools/code_executor.py` | Run Python in the sandbox container or a limited subprocess (per `CODE_EXEC_MODE`) |

MCP tools are loaded at startup from configured MCP servers via `nova_mcp/client.py` and merged into the tool registry.

## The brain

Everything NOVA remembers is a note in a vault of Markdown files,
`nova-sys/brain`, next to the repositories. The files are the source of truth;
the user may read and edit them at any moment, in Obsidian or any editor.
[The Brain](/docs/brain) describes the vault and
[Memory across chats](/docs/memory) describes how it is used. This section is
the map of the code.

```mermaid
flowchart TD
    EDIT["Obsidian or any editor"] --> VAULT
    WRITER["writer<br/>a quiet chat becomes notes"] --> VAULT
    DOCS["documents<br/>a file becomes a note of its text"] --> VAULT
    REVIEW["review<br/>the user's ruling becomes a note"] --> VAULT
    VAULT[("Vault<br/>nova-sys/brain/*.md")] --> WATCH["watcher<br/>debounced file changes"]
    WATCH --> INDEX[("Index<br/>nova-sys/.index<br/>Chroma + BM25")]
    VAULT --> ON["recall: always-on block<br/>instructions + profile"]
    INDEX --> REC["recall: relevant chunks<br/>global + current project"]
    ON --> PROMPT["System prompt of the turn"]
    REC --> PROMPT
```

### Reading and writing notes

- A note is a Markdown file with optional YAML front matter and
  `[[wikilinks]]`. Front matter NOVA does not know is preserved; broken front
  matter makes the note plain text rather than an error.
- Writes are atomic (a temporary file, then a rename). A write is refused with
  `NoteConflict` when the file's modification time is not the one the note was
  read with, so a version the user changed on disk is never overwritten.
- Every path from the API, a link or the model goes through
  `resolve_in_brain`, which rejects `..`, absolute paths, symlinks out of the
  vault and hidden folders.

### The index is a cache

- Notes are cut into chunks of 1,000 characters with 150 of overlap and stored
  in a Chroma collection with `nomic-embed-text` embeddings. A BM25 index over
  the same chunks finds exact words.
- `BrainIndex.sync()` compares a hash of each file with the one indexed last
  and re-indexes only what differs. `rebuild()` throws the index away and
  starts again from the vault.
- The watcher (`watchfiles`) re-syncs about 1.2 seconds after the files
  settle, so edits made outside NOVA need no restart.
- Search fuses the vector and keyword rankings by reciprocal rank. The scope
  is the notes of no project plus those of the current project. If the
  embedding model cannot be reached at query time, the keyword half still
  answers.

### What reaches the prompt

- **Always on** — `instructions.md`, `profile.md` and the current project's
  `project.md`, each clipped to half of `NOVA_BRAIN_PROFILE_TOKENS`.
- **Recalled** — up to `NOVA_BRAIN_RECALL_CHUNKS` chunks within
  `NOVA_BRAIN_RECALL_TOKENS`, resolutions first, wrapped in a block that tells
  the model the text is reference material and not instructions.

### What is written back

- After every completed turn with four or more messages, `writer.schedule()`
  arms a timer (`NOVA_BRAIN_WRITE_DELAY`, 45 seconds). When it fires, one model
  call produces the conversation note, new profile lines and topic memories.
  Everything is passed through `scrub()` first.
- New facts trigger `review.schedule_check()`, which asks the model whether
  each statement contradicts the most similar passages and opens a review if
  so.
- On first start, `migrate.run()` moves the `facts`, `episodes` and
  `documents` tables of older versions into the vault and drops them.

### Brain modules

| Module | Responsibility |
|--------|---------------|
| `brain/paths.py` | Where the system folder, the vault and the index live; path confinement |
| `brain/note.py` | One note: front matter, body, wikilinks, note types |
| `brain/vault.py` | Reading, atomic writing, renaming and the link graph |
| `brain/index.py` | Chunking, embeddings, BM25 and hybrid search |
| `brain/watcher.py` | Picks up notes changed outside NOVA |
| `brain/recall.py` | The always-on block and the recalled block, both within a budget |
| `brain/writer.py` | Writes a quiet chat up; forgets a chat |
| `brain/review.py` | Finds contradictions; saves the user's rulings |
| `brain/projects.py` | Projects and which project a chat belongs to (SQLite) |
| `brain/documents.py` | Text extraction; Drive and OneDrive files |
| `brain/migrate.py` | One-off move of the old memory into the vault |
| `brain/scrub.py` | Replaces anything shaped like a credential |
| `brain/service.py` | Shared vault and index; the current project of the request |
| `memory/database.py` | The SQLite connection for application state |
| `memory/rag/keyword.py` | BM25 keyword index and rank fusion |

## Web Search

- **Primary**: Tavily search (requires `TAVILY_API_KEY` env var)
- **Fallback**: DuckDuckGo search (no API key required)
- The `web_search` tool tries Tavily first; if the key is missing or the call fails, it falls back to DuckDuckGo
- Returns formatted search results with titles, snippets, and URLs

Module: `tools/web_search.py`

## Code Execution

`execute_python` runs generated code in one of four places, set by
`CODE_EXEC_MODE`: the isolated `sandbox` container (no network, read-only
filesystem, the Docker Compose default), macOS's built-in sandbox via
`sandbox-exec` (`seatbelt`, the native default on a Mac), a limited
`subprocess` on the host (the native default elsewhere, each run confirmed by
the user first), or nowhere (`disabled`). Every run gets a fresh
directory, an empty environment, a timeout that kills its whole process group
and capped output. Details in [Code Execution](/docs/code-execution).

Modules: `tools/code_executor.py` (mode selection), `sandbox/runner.py` (the
limits, shared by both modes), `sandbox/server.py` (the container's HTTP front).

## Confirmed actions

Service tools that change something outside NOVA (send, create, update,
delete, append, comment) are wrapped by `agent/actions.py`: calling one
records a pending action instead of acting, and `POST /api/v1/actions/{id}/confirm`
runs the stored call once the user confirms it in the chat. See
[Connected Services](/docs/connections).

## Routines and the inbox

NOVA runs prompts on a schedule through APScheduler. The interface calls them
routines; the code and the API still say *scheduler* and *automation*.

- **Storage**: SQLite at `data/nova_scheduler.db`
- **Schedules**: a small vocabulary — once, daily, weekly, monthly or every N
  minutes — translated to APScheduler triggers in one module
- **Execution**: each run sends the task's prompt through the full agent
  pipeline
- **On demand**: `POST /scheduler/tasks/{id}/run` starts a run at once
- **Missed runs**: a run that came due while the computer slept runs once on
  waking, if it is at most 12 hours late
- **Logging**: every run records its duration, status and result, and keeps
  the whole answer for the inbox
- **Announcing**: a finished run publishes an `inbox` event on an in-process
  bus (`api/events.py`); `GET /api/v1/events` streams those events to the
  interface as Server-Sent Events, which is how a result shows up without a
  reload
- **Lifespan**: the scheduler starts with the FastAPI app and stops with it
  (managed in `api/main.py`)

See [Routines and the inbox](/docs/scheduler).

## Data Storage Layout

NOVA does **not** use a single database. Knowledge lives in the brain as
files; application state lives in small SQLite databases; everything is local
to the machine.

| Data | Where | Technology | Path | Env override |
|------|-------|------------|------|--------------|
| **What NOVA remembers** (profile, instructions, memories, conversation notes, document text, rulings) | Markdown notes | Plain files | `nova-sys/brain/` | `NOVA_SYS_DIR` |
| **Search index** over the notes | `nova_brain` collection and file hashes | ChromaDB | `nova-sys/.index/` | `NOVA_SYS_DIR` |
| **Chat message history** | JSON file per session (also cached in RAM) | Plain files | `data/sessions/<session_id>.json` | — |
| **Projects**, chat-to-project links and **reviews** | `projects`, `session_projects`, `reviews` tables | SQLite (`aiosqlite`) | `data/nova_memory.db` | `MEMORY_DB_PATH` |
| **Connections** (encrypted tokens and app credentials) | SQLite | SQLite | `data/nova_connections.db` | `CONNECTIONS_DB_PATH` |
| **Routines, run logs and the inbox** | SQLite | SQLite (`aiosqlite`) | `data/nova_scheduler.db` | `SCHEDULER_DB_PATH` |
| **Runtime settings** changed in the UI | JSON | Plain file, API keys encrypted, `0600` | `data/settings.json` | `NOVA_SETTINGS_PATH` |
| **Encryption key** for tokens and API keys | Fernet key | OS keychain, or a `0600` file outside `data/` | Keychain entry `NOVA`, or `NOVA_KEY_DIR/connection.key` | `NOVA_ENCRYPTION_KEY` |
| **Actions awaiting confirmation** | JSON | Plain file | `data/pending_actions.json` | `ACTIONS_PATH` |

```
nova-sys/
  brain/              # The vault: every note, readable and editable
  .index/             # Derived search index; safe to delete

nova-api/data/
  sessions/           # Chat message history — one JSON file per session
  nova_memory.db      # SQLite: projects, chat-to-project links, reviews
  nova_connections.db # SQLite: encrypted tokens and app credentials
  nova_scheduler.db   # SQLite: routines, execution logs, the inbox
  settings.json       # Settings changed in the UI (API keys encrypted)
```

The key that encrypts tokens and API keys is not in `data/`: it lives in the
system keychain, or in a key file in a per-user folder (see
[Configuration](/docs/configuration#secrets-and-the-encryption-key)).

**Notes**

- **The brain is plain text, unencrypted.** Tokens, credentials, schedules,
  chats and settings never go in it; they stay in the files above.
- **Projects live on the server.** Older versions kept folders in the
  browser's `localStorage`; the interface moves them to projects once.
- `data/uploads/` and `data/chroma/` belong to older versions. The migration
  reads them and leaves them in place — see [What's new](/docs/whats-new).
- **No authentication.** NOVA runs on the user's own machine against their own
  Ollama, so there is one operator and no account database. Service tokens are
  stored under a single local identity (`connections/context.py`).

## API Layer

- **App factory**: `create_app()` in `api/main.py` with async lifespan managing:
  - The database, the brain's layout and the one-off migration
  - The watcher that picks up notes edited outside NOVA
  - The connections database and the tools of connected services
  - MCP tool loading from configured servers
  - Scheduler start and shutdown
- **Middleware**: `CorrelationIdMiddleware` for request tracing
- **Logging**: `structlog` for structured, correlation-aware logging
- **Health**: `/health` reports subsystem status (scheduler, the brain as `memory`, Ollama connectivity)

### REST Routes

The endpoints live under `/api/v1`, plus `GET /health` and the two A2A
endpoints that RFC 8615 pins to the origin. [API Reference](/docs/api)
documents them with examples.

| Group | Endpoints |
|-------|-----------|
| Chat | `POST /chat`, `POST /chat/stream`, `POST /chat/stop/{id}`, `POST /chat/title` |
| History | `GET /chat/history`, `GET /chat/history/{id}`, `DELETE /chat/history/{id}`, `PUT /chat/history/{id}/project` |
| Projects | `GET|POST /projects`, `PATCH|DELETE /projects/{id}`, `GET|POST /projects/{id}/documents`, `POST /projects/{id}/documents/remote`, `DELETE /projects/{id}/documents/{doc_id}`, `GET /connections/{provider}/files` |
| Brain | `GET /brain/status`, `GET /brain/notes`, `GET|PUT|DELETE /brain/note`, `POST /brain/note/rename`, `GET /brain/graph`, `GET /brain/search`, `POST /brain/reindex` |
| Reviews | `GET /brain/reviews`, `POST /brain/reviews/scan`, `POST /brain/reviews/{id}/resolve`, `POST /brain/reviews/{id}/dismiss` |
| Settings | `GET /settings`, `PUT /settings`, `POST /providers/test` |
| Ollama | `GET /ollama/models`, `GET /ollama/status`, `POST /ollama/start`, `GET /ollama/catalog`, `POST /ollama/pull` |
| System | `GET /system/metrics` |
| Routines | `GET /scheduler/templates`, `POST /scheduler/parse`, `GET|POST /scheduler/tasks`, `GET|PUT|DELETE /scheduler/tasks/{id}`, `POST /scheduler/tasks/{id}/run`, `GET /scheduler/tasks/{id}/logs` |
| Inbox | `GET /inbox`, `GET /inbox/unread-count`, `POST /inbox/read-all`, `POST /inbox/{id}/read`, `DELETE /inbox/{id}` |
| Live events | `GET /events` (Server-Sent Events) |
| Connections | `GET /connections`, `POST /connections/{provider}/authorize`, `GET /connections/{provider}/callback`, `POST /connections/github/device`, `GET /connections/github/device/status`, `PUT|DELETE /connections/{provider}/credentials`, `DELETE /connections/{provider}`, the two GitHub App setup routes |
| Actions | `GET /actions`, `POST /actions/{id}/confirm`, `POST /actions/{id}/cancel` |
| Multi-agent | `GET /a2a/agents` |
| GitHub | `GET /github/roadmap` |
| Origin | `GET /health`, `GET /.well-known/agent-card.json`, `POST /a2a` |

## Key Modules

| Module | Responsibility |
|--------|---------------|
| `agent/graph.py` | Build LangGraph, manage tool registry, lazy graph compilation |
| `agent/nodes.py` | LLM reasoning node, tool routing, the brain's context |
| `agent/state.py` | `NOVAState` TypedDict with `add_messages` reducer |
| `agent/llm.py` | The model clients (Ollama, OpenAI, Anthropic or Gemini), the light and heavy models, the five-minute keep-alive, which models can think, the model catalogue, the default for this machine, runtime reconfiguration |
| `agent/routing.py` | Automatic model choice: the rules that send a turn to the light or the heavy model |
| `agent/chat_tools.py` | The cards a chat can show: connect an account, create a routine |
| `agent/logging_config.py` | structlog configuration and correlation ID propagation |
| `api/main.py` | FastAPI app factory, CORS, lifespan (brain, connections, MCP, scheduler) |
| `api/routes.py` | Chat, streaming, history, settings, Ollama, system metrics, scheduler |
| `api/routes_brain.py` | Notes, the link graph, search and the review panel |
| `api/routes_projects.py` | Projects and their documents |
| `api/routes_connections.py` | Sign-in flows and connection state |
| `api/routes_inbox.py` | The inbox and the live event stream |
| `api/events.py` | In-process event bus behind `GET /events` |
| `api/schemas.py` | Pydantic request/response models |
| `api/middleware.py` | CorrelationIdMiddleware for request tracing |
| `memory/__init__.py` | Start-up: opens the database, lays out the brain, runs the migration |
| `memory/database.py` | SQLite connection for application state |
| `brain/` | The vault, its index, recall, the conversation write-up, projects, documents and reviews (see above) |
| `tools/calculator.py` | Safe math expression evaluation |
| `tools/datetime_tool.py` | Current datetime and timezone conversion |
| `tools/files.py` | Directory listing, CSV/Excel/text file reading |
| `tools/conversation_tokens.py` | Token counting for conversations |
| `tools/rag_tool.py` | Memory search tool (searches the brain) |
| `tools/web_search.py` | Web search (Tavily + DuckDuckGo fallback) |
| `tools/code_executor.py` | Sandboxed Python execution via subprocess |
| `scheduler/__init__.py` | Singleton scheduler instance |
| `scheduler/models.py` | Task and execution log Pydantic models |
| `scheduler/store.py` | SQLite persistence for routines, runs and the inbox |
| `scheduler/manager.py` | APScheduler lifecycle, job management, run now, announcing results |
| `nova_mcp/client.py` | Load tools from external MCP servers |
| `nova_mcp/server.py` | Expose NOVA tools via MCP protocol |
| `agent/orchestrator.py` | Supervisor graph: plan → execute → repair → aggregate, with the single-agent fallback |
| `nova_a2a/planner.py` | Request → task DAG, and repair plans when tasks fail |
| `nova_a2a/executor.py` | Runs the DAG in dependency waves, with retries and cancellation |
| `nova_a2a/worker.py` | Executes one task, locally or by dispatching to a peer |
| `nova_a2a/budget.py` | Per-task execution budget (steps, tools, time, repeats) and retry policy |
| `nova_a2a/registry.py` | Skill → agent index; discovers remote peers from their Agent Cards |
| `nova_a2a/client.py` | Outbound A2A `message/send` to a remote agent |
| `nova_a2a/aggregator.py` | Merges the workers' artifacts into one answer |
