---
title: Capabilities
slug: capabilities
category: Getting Started
order: 3
icon: Zap
summary: What NOVA can actually do, from tool calls and memory to projects and routines.
---

This document covers all major capabilities of the NOVA agent, how they work, and how to use them.

---

## 1. Conversational AI

**What it does:** NOVA is a multi-turn conversational agent that reasons about tasks, selects tools when needed, and produces coherent responses. It uses a ReAct (Reason + Act) loop implemented as a LangGraph state graph.

**How it works:** Each user message enters the orchestrator graph, which first asks whether the request is worth splitting across several agents (capability 10). Most are not, and those fall through to the single-agent ReAct loop described here: the agent node calls the LLM, which decides whether to respond directly or invoke a tool. If a tool is called, the result feeds back into the graph for another reasoning step. This loop continues until the agent produces a final answer. Token usage is tracked across all iterations.

**How to use it:**
- Send messages via the web UI, or straight to the REST API (`POST /api/v1/chat`).
- For real-time output, use the streaming endpoint (`POST /api/v1/chat/stream`), which delivers tokens via Server-Sent Events as they are generated, with a thinking model's reasoning in separate events.
- Provide a `session_id` to maintain conversation continuity across requests.

**Configuration:**
- The model is chosen for your computer's memory, and can be changed in Settings. With Ollama, NOVA can also choose per message between a light and a heavy model. OpenAI, Anthropic and Google Gemini can be used instead of a local model. See [Choosing a model](/docs/models).
- `temperature` -- Controls response randomness.
- `ollama_base_url` -- URL of the Ollama instance. Defaults to `http://localhost:11434`.

---

## 2. Memory across chats

**What it does:** NOVA knows you in a new chat. It remembers who you are, how you like to be answered and what was decided in earlier conversations.

**How it works:** Everything NOVA remembers is a note in [the brain](/docs/brain), a folder of Markdown files on your disk. Two notes — your instructions and your profile — are part of every chat. For each message NOVA also recalls the few notes that match it, by meaning and by keywords, within a fixed size. When a chat goes quiet, NOVA writes a short note about it (a summary and the decisions, never the transcript) and saves anything new it learnt, with a link back to that conversation.

**How to use it:**
- It works on its own. Chat as usual.
- Read or correct what NOVA knows by opening the brain folder in any editor, or in Obsidian.
- When you delete a chat you can also have NOVA forget what it learnt from it.

**Configuration:** the size limits and the write-up delay are `NOVA_BRAIN_*` settings. See [Memory across chats](/docs/memory).

---

## 3. Projects and documents

**What it does:** A project groups related chats and gives them their own instructions, documents and memory. Documents belong to a project: there is no global knowledge base.

**How it works:** Adding a document reads it once, extracts its text and saves that text as a note in the project's area of the brain. NOVA never keeps a copy of the file. In a chat inside the project, NOVA searches those notes for every message and can also search them on request with the `rag_search` tool. Notes of one project are never recalled in another.

**How to use it:**
- Create a project from **Projects** in the sidebar and start a chat in it.
- Add documents from your computer, Google Drive or OneDrive.
- Ask about them in a chat inside the project.

**Configuration:**
- Supported formats: PDF, Word (`.docx`), Excel (`.xlsx`), PowerPoint (`.pptx`), CSV, text and Markdown, up to 50 MB each.
- Indexing uses the `nomic-embed-text` model through Ollama.

See [Projects and documents](/docs/projects).

---

## 4. Web Search

**What it does:** The agent can search the web in real time to answer questions about current events, look up documentation, or verify information.

**How it works:** The agent has access to a web search tool backed by Tavily or DuckDuckGo. When the agent determines that a question requires up-to-date or external information, it invokes the search tool, receives results, and incorporates them into its response.

**How to use it:**
- Ask the agent any question that requires current information. The agent decides autonomously when to search.
- You can also explicitly request a web search (e.g., "Search the web for...").

**Configuration:**
- `TAVILY_API_KEY` -- Set this environment variable to enable Tavily search. If not set, DuckDuckGo is used as a fallback.
- Search result count and other parameters are configurable in the tools module.

---

## 5. Code Execution

**What it does:** The agent can write and execute Python code to perform calculations, analyse data from files in your workspace, and other programmatic tasks.

**How it works:** When the agent decides to run code, it writes a Python script and runs it in a sandbox: the sandbox container under Docker, macOS's built-in sandbox natively on a Mac (no network, no access to your files outside the workspace), with a time limit either way. On Linux or Windows without the container the code would run with your permissions, so NOVA asks you to confirm each run. Standard output and errors are captured and returned to the agent, which fixes and re-runs failing code on its own.

**How to use it:**
- Ask the agent to perform any computation or data task. It will write and run code as needed.
- Results (stdout, stderr, return values) are included in the agent's response.

**Configuration:** `CODE_EXEC_MODE` and `CODE_EXEC_TIMEOUT` (default 30 seconds). See [Code Execution](/docs/code-execution).

---

## 6. Routines and the inbox

**What it does:** NOVA can run a prompt on a schedule, with nobody watching: a morning briefing, a weekly summary, a reminder.

**How it works:** A routine (called an *automation* in earlier versions) is a prompt plus a schedule. When it is due, the prompt goes through the same agent as a chat message, and the run is recorded with its status, result and duration. Anything that would send, create or delete on a connected service still waits for your confirmation.

Every finished run lands in the **Inbox**, in full, the moment it finishes — with a soft chime and, if you turn them on, a system notification.

**How to use it:** open **Routines** in the sidebar, or ask in a chat (*"every morning at 8, summarise my email"*) and confirm the card NOVA shows. **Run now** tries a routine at once. Read the results in **Inbox**. See [Routines and the inbox](/docs/scheduler).

---

## 7. MCP Integration

**What it does:** NOVA can connect to external tool servers using the Model Context Protocol (MCP). This allows the agent to access tools provided by third-party services without modifying its core codebase.

**How it works:** The MCP client discovers and connects to MCP-compatible servers. Each server exposes a set of tools with defined schemas. These tools are registered with the agent at runtime and become available for use in the ReAct loop alongside built-in tools.

**How to use it:**
- None is connected by default. Add servers to `mcp_servers.json` (copy `mcp_servers.example.json`).
- Once connected, the agent can use external tools transparently. They appear in `tools_used` in the response just like built-in tools.

**Configuration:**
- MCP server URLs and authentication are defined in `mcp_servers.json`. See [MCP](/docs/mcp).
- Multiple MCP servers can be connected simultaneously.

---

## 8. Session Management

**What it does:** NOVA maintains persistent conversation sessions on disk. Each session preserves the full message history, allowing users to resume conversations and review past interactions.

**How it works:** Sessions are identified by a `session_id`. Conversation history (all user and assistant messages) is stored persistently. When a session ID is reused, the full history is loaded and provided to the LLM as context. Titles can be generated automatically from the first message.

**How to use it:**
- Include a `session_id` in chat requests to maintain continuity.
- Retrieve history via `GET /api/v1/chat/history/{session_id}`.
- Generate a title for a session via `POST /api/v1/chat/title`.
- Delete a session via `DELETE /api/v1/chat/history/{session_id}`. Add `?forget=true` to also forget what NOVA learnt from it.
- If no `session_id` is provided, a new session is created automatically.

**Configuration:**
- Sessions are stored as one file each in `data/sessions/`.
- There is no hard limit on session count or history length, though very long histories may affect performance due to context window constraints.

---

## 9. Connected Services

**What it does:** NOVA can act on your behalf in Google, Microsoft and GitHub — reading and sending mail, managing calendar events, browsing Drive and OneDrive, creating spreadsheets and documents, and working with repositories, issues and pull requests.

**In the 1.0 beta**, NOVA's own sign-in applications are not registered yet, so each service shows **Coming soon** unless you [use your own app](/docs/connections#use-your-own-app).

**How it works:** You sign in from **Connections** in the sidebar. NOVA signs in as a public client, with flows that need no client secret: a browser sign-in protected by PKCE for Google and Microsoft, and a short code typed at github.com for GitHub. The tokens are encrypted and stored in a local database, and expired ones are refreshed automatically.

Only services you are signed in to contribute tools. Tool descriptions are large, and binding all of them would fill a local model's context on its own. The tools are re-bound on connect and disconnect, with no restart.

**How to use it:**
- Open **Connections** and sign in to the service.
- Ask in plain words: *"What is on my calendar tomorrow?"*
- Reading is immediate. Anything that changes something shows a card in the chat and waits for you to confirm it.

**Configuration:** `NOVA_PUBLIC_URL`, `NOVA_ENCRYPTION_KEY` and, for your own app, the client ids. Disconnecting also asks the service to revoke NOVA's access. See [Connected services](/docs/connections).

---

## 10. Multi-Agent Orchestration (A2A)

**What it does:** A request containing several independent jobs — *"book me a slot on Friday, research the competition and draft a summary"* — is decomposed into a task graph and worked on by specialised agents in parallel, then merged into a single reply. The chat shows the run as it happens: each helper, drawn as a small animated character, what it is doing right now in plain words, and what each one cost.

**How it works:** A planner turns the request into a DAG of tasks, each naming a *skill* rather than an agent. The executor runs the DAG in dependency waves, so independent tasks overlap instead of queueing. Every task runs under a budget (steps, tool calls, wall clock, repeated calls); hitting a limit stops the tool loop but does not fail the task — the agent answers from what it already gathered. Failures are contained per task: transient ones are retried, wrong approaches are replanned once, and a task whose dependency produced nothing is skipped rather than sent to invent an answer. The aggregator then merges the artifacts, reporting honestly on whatever did not work.

Splitting is not free, so the planner is allowed to decline. A plan of fewer than two tasks routes the turn to the single-agent graph instead — the path most turns take. See [Multi-agent](/docs/multi-agent) for the graph, the budgets and the failure modes.

**How to use it:**
- Nothing to switch on. Ask for several things at once and the split happens by itself.
- Watch it live in the chat, or expand the diagram to see the full activity log per agent.
- `GET /api/v1/a2a/agents` lists the internal agents and whether their provider is connected.
- Point `NOVA_A2A_PEERS` at other A2A-speaking agents to add their skills to the planner's catalogue; matching tasks are then dispatched over JSON-RPC instead of running in-process.

**Configuration:**
- `NOVA_TASK_MAX_STEPS`, `NOVA_TASK_MAX_TOOL_CALLS`, `NOVA_TASK_MAX_SECONDS`, `NOVA_TASK_MAX_REPEATS` — the per-task budget.
- `NOVA_TASK_MAX_ATTEMPTS` — how many times a transient failure is retried.
- `NOVA_A2A_PEERS` — comma-separated base URLs of remote agents; `NOVA_A2A_PEER_TOKENS` — their bearer tokens.
- `NOVA_A2A_TOKEN` — the token agents on other machines must send to give NOVA a task. Unset, `POST /a2a` takes tasks only from programs on this computer.
