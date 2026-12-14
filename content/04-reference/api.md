---
title: API Reference
slug: api
category: Reference
order: 1
icon: FileText
summary: Every REST endpoint the frontend uses: request shapes, responses and streaming events.
---

Base URL: `http://localhost:8000/api/v1`

All endpoints return JSON unless otherwise noted. Errors follow the format `{"detail": "error message"}`.

---

## Table of Contents

- [Chat](#chat)
- [Settings](#settings)
- [Ollama](#ollama)
- [Connections](#connections)
- [Projects](#projects)
- [Brain](#brain)
- [Review panel](#review-panel)
- [Scheduler](#scheduler)
- [Inbox](#inbox)
- [Live events](#live-events)
- [A2A (agent-to-agent)](#a2a-agent-to-agent)
- [Health](#health)

---

## Chat

### POST /api/v1/chat

Send a message and receive a complete response.

**Request Body:**

```json
{
  "message": "What is the capital of France?",
  "session_id": "optional-session-id",
  "project_id": "optional-project-id"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `message` | string | Yes | User message |
| `session_id` | string | No | Session identifier: letters, digits, `_`, `-` and `:`. Defaults to `default`. |
| `project_id` | string | No | The [project](/docs/projects) this chat belongs to. Omitted, the chat stays where it is. An unknown id answers `404`. |

**Response:**

```json
{
  "response": "The capital of France is Paris.",
  "tools_used": [],
  "token_usage": {
    "prompt_tokens": 42,
    "completion_tokens": 12,
    "total_tokens": 54
  },
  "total_tokens": 54,
  "iteration_count": 1
}
```

**Example:**

```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is the capital of France?", "session_id": "my-session"}'
```

---

### POST /api/v1/chat/stream

Send a message and receive the response as a Server-Sent Events (SSE) stream.

**Request Body:** Same as `POST /api/v1/chat`.

**SSE Event Types:**

| Event | Data | Description |
|-------|------|-------------|
| `token` | `{"content": "..."}` | A piece of the answer. Answer text only: a thinking model's reasoning never arrives here |
| `reasoning` | `{"content": "..."}` | A piece of the model's reasoning, shown apart from the answer |
| `reset` | `{"content": "...", "reasoning": "..."}` | Replaces everything received so far, when text that streamed as answer turns out to be reasoning (or the other way round) |
| `tool_start` | `{"name": "calculator", "task_id": "T1"}` | Tool invocation started. `task_id` is present only during an orchestrated run |
| `tool_end` | `{"name": "calculator", "result": "...", "task_id": "T1"}` | Tool invocation completed |
| `status` | `{"message": "..."}` | Status update |
| `done` | `{"response": "...", "reasoning": "...", "reasoning_seconds": N, "tools_used": [...], "token_usage": {...}, "total_tokens": N, "iteration_count": N, "elapsed_seconds": N, "model": "qwen3:4b", "route_reason": "simple", "cancelled": false}` | Final complete response. `model` is the model that answered; `route_reason` says why it was chosen when [automatic choice](/docs/models#choose-the-model-automatically) is on (`simple`, `attachments`, `project`, `code`, `long`, `keyword:…`, `escalated:plan`, `escalated:error`…). `reasoning` and `reasoning_seconds` are `null` when the model did not think |
| `error` | `{"message": "..."}` | Error occurred |
| `cancelled` | `{}` | Emitted just before `done` when the user pressed stop |

**Orchestration events.** A request that the planner splits across several
agents also emits the events below, each carrying the `run_id` of that turn.
A single-agent turn emits none of them. See
[Multi-agent](/docs/multi-agent) for the mechanics.

| Event | Data | Description |
|-------|------|-------------|
| `plan` | `{"tasks": [{"id": "T1", "skill": "web.research", "goal": "...", "depends_on": []}]}` | The task DAG, before anything runs |
| `task_start` | `{"id": "T1", "agent": "research", "skill": "...", "goal": "..."}` | An agent picked up a task |
| `task_end` | `{"id": "T1", "state": "completed", "artifact": "...", "elapsed_seconds": N, "token_usage": {...}, "note": "..."}` | A task settled. `state` is `completed`, `failed` or `canceled`; `note` explains which execution budget stopped it, when one did |
| `task_retry` | `{"id": "T1", "attempt": 2, "of": 2, "error": "..."}` | A transient failure is being attempted again |
| `replan` | `{"round": 1, "tasks": [{"id": "T1r", "repairs": "T1", ...}]}` | The planner replaced failed tasks with a different approach |

**Example:**

```bash
curl -N -X POST http://localhost:8000/api/v1/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"message": "Explain quantum computing", "session_id": "my-session"}'
```

---

### GET /api/v1/chat/history/{session_id}

Retrieve the conversation history for a session.

**Path Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `session_id` | string | Session identifier |

**Response:**

```json
{
  "session_id": "my-session",
  "messages": [
    {"role": "user", "content": "Hello"},
    {"role": "assistant", "content": "Hi there!"}
  ]
}
```

An assistant message can also carry `elapsed_seconds`, `token_usage`, `model`
and `route_reason` (as in the `done` event) and `reasoning` and
`reasoning_seconds`, the reasoning kept apart from `content`. Replies saved
before reasoning was separated are split when the history is loaded.

An assistant message produced by an orchestrated turn also carries `run_id` and
the `plan` behind it, so a reloaded conversation can redraw each reply's agent
diagram — including the tools each agent called and what it cost:

```json
{
  "role": "assistant",
  "content": "Here you go.",
  "run_id": "8f2c1a9b4d0e",
  "plan": [
    {
      "id": "T1",
      "skill": "web.research",
      "goal": "Find competitor announcements",
      "depends_on": [],
      "agent": "research",
      "state": "completed",
      "artifact": "…",
      "elapsed_seconds": 12.4,
      "tools": [{"name": "web_search", "result": "…"}],
      "token_usage": {"total_tokens": 1840},
      "budget_note": null
    }
  ]
}
```

---

### DELETE /api/v1/chat/history/{session_id}

Delete a chat. Deleting a chat does not have to mean forgetting what was said
in it, so that is a separate choice.

**Path Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `session_id` | string | Session identifier |

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `forget` | bool | `false` | Also delete the chat's conversation note and every line the brain learnt from it |

**Response:** `200 OK`

```json
{
  "status": "cleared",
  "session_id": "abc123",
  "forgotten_notes": 3
}
```

`forgotten_notes` counts the notes that were deleted or edited; it is `0`
without `forget`.

---

### POST /api/v1/chat/stop/{session_id}

Cancel the in-flight generation for a session. Whatever was streamed before the
stop is kept as a partial assistant message, so the history matches what the
user saw on screen. `stopped` is `false` when there was nothing running.

**Response:** `200 OK`

```json
{
  "session_id": "abc123",
  "stopped": true
}
```

---

### GET /api/v1/chat/history

List every stored session with its title, last-activity timestamp and the
`project_id` of the project it belongs to (`null` for none).

---

### PUT /api/v1/chat/history/{session_id}/project

Move a chat into a project, or out of any project with `null`.

```json
{"project_id": "9d6f…"}
```

**Response:** `{"session_id": "abc123", "project_id": "9d6f…"}`. An unknown
project answers `404`.

---

### POST /api/v1/chat/title

Generate a short title from the first message of a conversation.

**Request Body:**

```json
{
  "message": "Can you help me write a Python script to parse CSV files?"
}
```

**Response:**

```json
{
  "title": "Python CSV Parsing Script"
}
```

---

## Settings

### GET /api/v1/settings

Get the current LLM configuration.

**Response:**

```json
{
  "provider": "ollama",
  "model_name": "qwen3:14b",
  "temperature": 0.7,
  "ollama_base_url": "http://localhost:11434",
  "model_tiers": {"basic": ["…"], "intermediate": ["…"], "advanced": ["…"]},
  "openai_key_set": false,
  "anthropic_key_set": false,
  "openai_key_masked": "",
  "anthropic_key_masked": "",
  "gemini_key_set": false,
  "gemini_key_masked": "",
  "routing_enabled": false,
  "light_model": "qwen3:4b",
  "heavy_model": "qwen3:14b"
}
```

API keys are never returned, only whether one is set and a masked form.
`provider` is `ollama`, `openai`, `anthropic` or `gemini`. With Ollama,
`light_model` comes back as `qwen3:4b` when none was chosen and that model is
installed, and empty when no light model is available; `heavy_model` is the
model that will actually be used (the active one when none was chosen).

---

### PUT /api/v1/settings

Update LLM configuration. All fields are optional; only provided fields are
updated. The model is rebuilt with the new values first; if that fails,
nothing changes and the answer is `400`. Changes are saved to
`data/settings.json` (API keys encrypted) and take priority over `.env`. No
endpoint ever returns an API key: `GET /api/v1/settings` says only whether
each one is set, with a masked hint.

**Request Body:**

```json
{
  "provider": "ollama",
  "model_name": "qwen3:8b",
  "temperature": 0.5,
  "ollama_base_url": "http://localhost:11434",
  "openai_api_key": "sk-…",
  "anthropic_api_key": "sk-ant-…",
  "gemini_api_key": "AIza…",
  "routing_enabled": true,
  "light_model": "qwen3:4b",
  "heavy_model": "qwen3:14b"
}
```

`light_model` and `heavy_model` are Ollama model names, up to 200 characters;
an empty string means "choose for me". `POST /api/v1/providers/test` checks a
key for `openai`, `anthropic` or `gemini` and lists the models it opens.

**Response:** Updated settings object (same shape as GET).

---

## Ollama

### GET /api/v1/ollama/models

List all models available in the connected Ollama instance.

**Response:**

```json
{
  "models": [
    {"name": "qwen3:14b", "size": 9276198565, "modified_at": "2026-12-01T10:30:00Z", "tier": "intermediate"},
    {"name": "nomic-embed-text:latest", "size": 274302450, "modified_at": "2026-11-20T08:00:00Z", "tier": "unknown"}
  ]
}
```

### Other Ollama endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/ollama/status` | Whether the Ollama service is reachable |
| `POST` | `/api/v1/ollama/start` | Start the local Ollama service |
| `GET` | `/api/v1/ollama/catalog` | The models NOVA knows. Each has `name`, `tier`, `size_gb`, `downloaded`, `fits` (`true`, `false`, or `null` when unknown) and `recommended` (the default for this machine). See [Choosing a model](/docs/models) |
| `POST` | `/api/v1/ollama/pull` | Pull a model (streamed progress) |
| `POST` | `/api/v1/providers/test` | Validate credentials for a provider |

---

## Connections

Sign-in to Google, Microsoft and GitHub. See
[Connected services](/docs/connections) for the flows these endpoints
implement.

### GET /api/v1/connections

Return the connection state of every supported provider, and how to sign in
to each.

**Response:**

```json
{
  "connections": [
    {
      "provider": "google",
      "label": "Google",
      "description": "Gmail, Calendar, Drive, Sheets and Docs",
      "sign_in": "pkce",
      "configured": true,
      "credentials_source": "builtin",
      "connected": true,
      "account_email": "you@gmail.com",
      "account_name": "You",
      "scopes": ["https://www.googleapis.com/auth/gmail.readonly"],
      "required_scopes": ["https://www.googleapis.com/auth/gmail.readonly"],
      "expires_at": "2026-12-13T13:40:00Z",
      "redirect_uri": "http://localhost:5173/api/v1/connections/google/callback",
      "console_url": "https://console.cloud.google.com/apis/credentials",
      "supports_auto_setup": false
    }
  ]
}
```

| Field | Meaning |
|-------|---------|
| `sign_in` | `pkce`: open the authorisation URL in a popup. `device`: GitHub with a code the user types. `setup_required`: there is no client id to sign in with yet. |
| `credentials_source` | Where the client came from: `database` (saved in the interface), `environment` (`*_CLIENT_ID` and `*_CLIENT_SECRET`), `builtin` (a public client id, no secret) or `null`. |

### POST /api/v1/connections/{provider}/authorize

Return the provider's authorisation URL for the UI to open in a popup. The
request carries a PKCE challenge; the verifier stays in the API.

**Query parameters:** `lang` — UI language for the callback page (default `en`).

**Response:**

```json
{
  "provider": "google",
  "authorize_url": "https://accounts.google.com/o/oauth2/v2/auth?...",
  "state": "cf3f...9a1"
}
```

Answers `409` when the provider signs in with a device code instead, and `400`
when it is not set up.

### GET /api/v1/connections/{provider}/callback

The provider's redirect target. Exchanges the code for tokens, stores them
encrypted and returns a small HTML page that closes the popup. Not called
directly by clients.

### POST /api/v1/connections/github/device

Start a GitHub device sign-in.

```json
{
  "user_code": "WDJB-MJHT",
  "verification_uri": "https://github.com/login/device",
  "expires_in": 900,
  "interval": 5
}
```

The user types `user_code` at `verification_uri`. The API polls GitHub in the
background; the secret half of the flow never leaves it. Answers `400` when
GitHub is not set up, `409` when GitHub is configured with an application of
your own (use `/authorize`), and `502` when GitHub cannot be reached.

### GET /api/v1/connections/github/device/status

```json
{"status": "pending", "error": null}
```

`status` is `pending`, `connected`, `expired` or `denied`. With no sign-in in
progress the answer is `expired`.

### DELETE /api/v1/connections/{provider}

Disconnect the account. NOVA first asks the provider to revoke its access
(best effort, five seconds at most), then deletes its copy of the tokens
whatever the provider answered.

```json
{
  "provider": "google",
  "disconnected": true,
  "revoked": true,
  "revocation": "revoked",
  "manage_url": "https://myaccount.google.com/permissions"
}
```

`revocation` is `revoked`, `failed` (the provider did not confirm),
`unsupported` (Microsoft, and GitHub through NOVA's built-in client, which has
no secret to revoke with) or `none` (nothing was connected). When `revoked` is
false, `manage_url` is the page where the user removes NOVA's access by hand
(it is sent when `revoked` is true as well).

### Your own application

The interface no longer has a form for these; they remain for scripts and for
applications saved by older versions. See
[Use your own app](/docs/connections#use-your-own-app).

| Method | Endpoint | Description |
|--------|----------|-------------|
| `PUT` | `/api/v1/connections/{provider}/credentials` | Store an application's `client_id` and `client_secret` (plus `tenant_id` for Microsoft), encrypted |
| `DELETE` | `/api/v1/connections/{provider}/credentials` | Forget that application. Connections made through it are dropped; a connection made through a public client id stays |
| `POST` | `/api/v1/connections/github/setup/manifest` | Build the GitHub App manifest for one-click registration |
| `GET` | `/api/v1/connections/github/setup/callback` | GitHub's manifest redirect target |

Credential changes re-bind the agent's service tools immediately — no restart.

---

## Projects

A project groups chats and gives them their own instructions, documents and
area of the brain. See [Projects and documents](/docs/projects).

```
Project {
  id, name, slug, color: string|null, created_at,
  instructions: string, chat_count: number, document_count: number
}
```

| Method | Endpoint | Body | Answers |
|--------|----------|------|---------|
| `GET` | `/api/v1/projects` | — | `{ "projects": Project[] }` |
| `POST` | `/api/v1/projects` | `{ "name", "color"? }` | `Project` |
| `PATCH` | `/api/v1/projects/{id}` | `{ "name"?, "color"?, "instructions"? }` | `Project` |
| `DELETE` | `/api/v1/projects/{id}?forget=true\|false` | — | `{ "deleted": true }` |

- `name` is 1 to 80 characters; `color` is a hex colour such as `#22c55e`.
- `slug` is the folder name in the brain (`projects/<slug>/`). It is set when
  the project is created and does not change when the project is renamed.
- `instructions` is the body of `projects/<slug>/project.md`, up to 20,000
  characters.
- `DELETE` keeps the project's chats (they leave the project). With
  `forget=true` the project's folder in the brain is deleted too, documents
  included; without it the notes stay on disk.

### Documents

```
ProjectDocument {
  id, project_id, name, kind: "upload"|"drive"|"onedrive", mime, size,
  chunks, note_path, source_url: string|null,
  source_path: string|null,   // Drive folders it came from: "Marketing › 2026"
  status: "ready", added_at
}
```

| Method | Endpoint | Body | Answers |
|--------|----------|------|---------|
| `GET` | `/api/v1/projects/{id}/documents` | — | `{ "documents": ProjectDocument[] }` |
| `POST` | `/api/v1/projects/{id}/documents` | multipart `file` | `ProjectDocument` |
| `POST` | `/api/v1/projects/{id}/documents/remote` | `{ "provider": "google"\|"microsoft", "file_id" }` | `ProjectDocument` |
| `DELETE` | `/api/v1/projects/{id}/documents/{document_id}` | — | `{ "deleted": true }` |
| `POST` | `/api/v1/projects/{id}/documents/delete` | `{ "ids": [...] }`, 1 to 200 | `{ "deleted": [...], "failed": [...] }`. Removes several documents at once; duplicates are ignored, and an id that is not a document of this project is listed in `failed`. The index is updated once |
| `GET` | `/api/v1/connections/{provider}/files?q=` | — | `{ "files": [{ "id", "name", "mime", "modified", "url" }] }` |

- Accepted types: `pdf`, `txt`, `md`, `docx`, `xlsx`, `csv`, `pptx`. Anything
  else, or a file with no readable text, answers `400`. More than 50 MB
  answers `413`.
- The file is read, its text becomes the note at `note_path`, and the bytes
  are dropped. Nothing else is stored.
- `/connections/{provider}/files` lists up to 30 files of the user's Google
  Drive or OneDrive, most recent first, filtered by name with `q`. It answers
  `409` when that service is not signed in.

**Example:**

```bash
curl -X POST http://localhost:8000/api/v1/projects/$PROJECT_ID/documents \
  -F "file=@report.pdf"
```

### Google Drive: browse and import

| Method | Endpoint | Body | Answers |
|--------|----------|------|---------|
| `GET` | `/api/v1/connections/google/places` | — | `{ "places": [{ "id", "kind", "name" }] }` |
| `GET` | `/api/v1/connections/google/browse?place=&folder=&q=&page_token=&with_path=` | — | `{ "items": DriveItem[], "next_page_token", "incomplete", "path" }` |
| `POST` | `/api/v1/projects/{id}/imports` | `{ "provider": "google", "ids": [...], "label"? }` | `202` `DriveImport` |
| `GET` | `/api/v1/projects/{id}/imports` | — | `{ "imports": DriveImport[] }`, newest first |
| `GET` | `/api/v1/projects/{id}/imports/{job_id}` | — | `DriveImport` |
| `POST` | `/api/v1/projects/{id}/imports/{job_id}/cancel` | — | `DriveImport` |
| `GET` | `/api/v1/projects/{id}/linked-folders` | — | `{ "folders": [{ "id", "name", "drive_id", "linked_at", "last_synced_at" }] }` |
| `POST` | `/api/v1/projects/{id}/linked-folders/sync` | `{ "ids"? }` | `202` `DriveImport`; `404` if none is linked |
| `DELETE` | `/api/v1/projects/{id}/linked-folders/{folder_id}` | — | `{ "unlinked": true }` |

```
DriveItem {
  id, name, mime, folder: bool, supported: bool, modified, size, owner,
  icon_link, url, drive_id, shortcut: bool
}
DriveImport {
  id, project_id, provider, label,
  status: "listing"|"importing"|"saving"|"done"|"cancelled"|"failed",
  found, total, done, imported, updated, skipped: { reason: count },
  failed, failures: [{ name, reason }], current, capped, too_deep,
  limits: { max_depth: 5, max_files: 500 }, folders, error,
  started_at, finished_at
}
```

- `place` is `my-drive`, `shared-with-me`, `starred`, `recent` or
  `drive:<shared drive id>`. Pages hold 50 items, folders first. Every request
  includes shared drives; inside one it is scoped to it. `q` searches names
  in the place, or in the open folder only. `with_path=true` adds the
  folders from the place down to `folder`, for breadcrumbs.
- An import takes up to 200 file and folder ids. Folders are read
  recursively, five levels deep at most, and an import reads 500 files at
  most. Files already in the project (same Drive id) are skipped when
  unchanged and updated in place when changed. Skip reasons: `video`,
  `image`, `audio`, `archive`, `other` (types NOVA cannot read),
  `unchanged`, `too_large`, `no_text`, `limit`.
- A failure on one file does not stop the others; rate limits (`429`, or
  `403` with a rate-limit reason) are retried with a growing wait. The brain
  is indexed once, at the end.
- Progress is also sent on `GET /api/v1/events` as
  `{ "type": "import", "job": DriveImport }`, a few times a second at most.
- Imports are kept in memory: a restart of the API forgets running and
  finished ones (what they added stays). Linked folders are kept.
- Each of these answers `409` when Google is not signed in.

---

## Brain

Notes, the link graph and search over [the brain](/docs/brain). Paths are
relative to the vault, use forward slashes and end in `.md`. A path that
leaves the vault, or points into a hidden folder, answers `400`.

```
NoteSummary { path, title, type, project: string|null, updated: string|null }
Note        { ...NoteSummary, meta: object, body: string, mtime: string }
type: "profile"|"instructions"|"memory"|"conversation"|"project"|
      "document"|"context"|"resolution"|"note"
```

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/brain/status` | `{ "path", "notes", "available" }` — where the brain is and whether it can be used |
| `GET` | `/api/v1/brain/notes?project=&type=` | `{ "notes": NoteSummary[] }`. `project` is a project's slug |
| `GET` | `/api/v1/brain/note?path=` | One `Note` |
| `PUT` | `/api/v1/brain/note` | Create or update a note |
| `POST` | `/api/v1/brain/note/rename` | `{ "path", "new_path" }` → `Note`. `409` if the target exists |
| `DELETE` | `/api/v1/brain/note?path=` | `{ "deleted": true }` |
| `GET` | `/api/v1/brain/graph?project=` | `{ "nodes": [{ "id", "title", "type", "project" }], "edges": [{ "source", "target" }] }` |
| `GET` | `/api/v1/brain/search?q=&project=&limit=` | `{ "results": [{ "path", "title", "snippet", "score" }] }`, one result per note, `limit` 1 to 50 (default 10) |
| `POST` | `/api/v1/brain/reindex` | Throw the search index away and rebuild it from the notes. `{ "notes": number }` |

### PUT /api/v1/brain/note

```json
{
  "path": "context/gym.md",
  "body": "# Gym\n\nThe membership costs 45 euros a month.\n",
  "mtime": "1765648931000000000"
}
```

- Omit `mtime` to create a note. To update one, send back the `mtime` you
  received when you read it: it is an opaque token.
- If the file changed on disk since then, the answer is `409` and nothing is
  written. Read the note again and retry.
- `meta` is optional. When given it replaces the note's front matter, except
  `id` and `created`, which NOVA keeps.
- Anything in `body` that looks like a credential is replaced with
  `[redacted]` before saving.
- `profile.md` and `instructions.md` can be edited but not renamed or deleted.

[Personalisation](/docs/personalisation) is these two notes, read and written
through this endpoint.

In the graph, a link resolves by path first, then by a file name that is
unique in the vault; anything else is left out. With `project`, the graph
holds that project's notes and the notes they link to, and every note of a
project is joined to its `project.md`.

---

## Review panel

Contradictions between notes, and the user's rulings. See
[Review panel](/docs/review).

```
Review {
  id, status: "open"|"resolved"|"dismissed", summary,
  sources: [{ path, title, excerpt }], comment: string|null,
  created_at, resolved_at: string|null,
  resolved_by: "user"|"nova"|null   // "nova": settled as newer information, or set aside by Check again
}
```

| Method | Endpoint | Body | Answers |
|--------|----------|------|---------|
| `GET` | `/api/v1/brain/reviews?status=` | — | `{ "reviews": Review[], "open": number }`. `status` is `open`, `resolved` or `dismissed`; omitted lists all |
| `POST` | `/api/v1/brain/reviews/{id}/resolve` | `{ "comment" }` | `Review`. Saves the comment as a note in `reviews/` |
| `POST` | `/api/v1/brain/reviews/{id}/dismiss` | — | `Review` |
| `POST` | `/api/v1/brain/reviews/scan` | — | `{ "started": bool }`. Checks the lasting facts among the 200 most recently changed notes in the background; `false` if a scan is already running |
| `GET` | `/api/v1/brain/reviews/scan` | — | `{ "running": bool }` |
| `POST` | `/api/v1/brain/reviews/recheck` | — | `{ "checked", "kept", "dismissed", "resolved" }`. Judges every open review again under the current rules: sets aside those that are no longer a conflict, settles those that are a newer fact, keeps the rest |

---

## Scheduler

[Routines](/docs/scheduler): prompts that run on a schedule. The interface
calls them routines; these endpoints keep their older names. Every endpoint
that returns text for people accepts `?lang=en` or `?lang=es` for the wording
of `human` and of failure reasons.

```
Schedule {
  kind: "once"|"daily"|"weekly"|"monthly"|"interval",
  time?: "HH:MM",          // daily, weekly, monthly — 24-hour
  days?: number[],         // weekly — 0 = Monday … 6 = Sunday
  day_of_month?: number,   // monthly — 1 to 31; 31 means the last day
  every_minutes?: number,  // interval — at least 1
  at?: string              // once — ISO date and time, in the future
}

Task {
  id, name, prompt, enabled,
  schedule: Schedule|null,     // null: old trigger arguments a plain schedule cannot express
  human: string,               // "Every Friday at 09:00"
  timezone: string|null,       // IANA name; null means the machine's zone
  next_run: string|null,       // ISO date-time; null when disabled or finished
  next_run_at: string|null,    // same value, the name older clients read
  last_run_at, created_at, updated_at,
  trigger_type, trigger_args   // kept for older clients; informational when schedule is set
}
```

Fields that do not belong to a schedule's `kind` are dropped, so a form can
send its whole state.

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/scheduler/tasks` | `{ "tasks": Task[], "count" }` |
| `POST` | `/api/v1/scheduler/tasks` | Create a task. `201` with the `Task` |
| `GET` | `/api/v1/scheduler/tasks/{task_id}` | One `Task` |
| `PUT` | `/api/v1/scheduler/tasks/{task_id}` | Partial update. Fields left out or sent as `null` stay as they are |
| `DELETE` | `/api/v1/scheduler/tasks/{task_id}` | Delete the task, with its run history and its inbox results |
| `POST` | `/api/v1/scheduler/tasks/{task_id}/run` | Run it now. `202` with `{ "started": true, "task_id" }`; `409` if it is already running. The result arrives in the [inbox](#inbox) |
| `GET` | `/api/v1/scheduler/tasks/{task_id}/logs` | The task's run history, newest first |
| `GET` | `/api/v1/scheduler/templates` | The ready-made routines. Creates nothing |
| `POST` | `/api/v1/scheduler/parse` | Read a routine out of a sentence. Creates nothing |

### POST /api/v1/scheduler/tasks

```json
{
  "name": "Check the invoices",
  "prompt": "Check the invoices",
  "schedule": {"kind": "weekly", "time": "09:00", "days": [4]},
  "timezone": "Europe/Madrid",
  "enabled": true
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | Yes | 1 to 200 characters |
| `prompt` | string | Yes | The prompt sent to the agent on each run |
| `schedule` | Schedule | Yes, unless the trigger pair is given | When it runs |
| `timezone` | string | No | IANA time zone of the schedule. Defaults to the machine's zone |
| `enabled` | bool | No | Defaults to `true` |

**Response:** `201 Created`

```json
{
  "id": "0b9f…",
  "name": "Check the invoices",
  "prompt": "Check the invoices",
  "schedule": {"kind": "weekly", "time": "09:00", "days": [4]},
  "human": "Every Friday at 09:00",
  "timezone": "Europe/Madrid",
  "enabled": true,
  "next_run": "2026-12-18T09:00:00+01:00",
  "next_run_at": "2026-12-18T09:00:00+01:00",
  "trigger_type": "cron",
  "trigger_args": {"hour": 9, "minute": 0, "timezone": "Europe/Madrid", "day_of_week": "4"}
}
```

A schedule that cannot run — a one-off in the past, an unknown time zone, a
missing time — answers `422` with a message meant for the user.

**Older clients.** `trigger_type` (`"cron"` or `"interval"`) and
`trigger_args` (raw APScheduler arguments) are still accepted in place of
`schedule`, and tasks stored that way keep running from them. Sending the
trigger pair in an update drops the task's `schedule`, so the two never
disagree. New clients should send `schedule`.

### POST /api/v1/scheduler/parse

```json
{"text": "every Friday at 9 check the invoices", "timezone": "Europe/Madrid"}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `text` | string | Yes | The sentence, up to 1,000 characters |
| `timezone` | string | No | IANA time zone. Defaults to the machine's zone |
| `lang` | string | No | `en` or `es` for the wording. Defaults to the language of the sentence |

**Response:**

```json
{
  "name": "Check the invoices",
  "prompt": "Check the invoices",
  "schedule": {"kind": "weekly", "time": "09:00", "days": [4]},
  "human": "Every Friday at 09:00"
}
```

Nothing is created: show the result, let the user confirm, then call
`POST /scheduler/tasks`. A sentence that only says when ("every weekday at
9") answers `200` with an empty `name` and `prompt`: ask the user what NOVA
should do. A sentence NOVA cannot turn into a routine answers `422` with a
suggestion in `detail` and a stable `code`: `no_schedule`, `past`,
`need_time` or `bad_timezone`.

### GET /api/v1/scheduler/templates

```json
{
  "templates": [
    {
      "id": "weekly-review",
      "name": "Weekly review",
      "prompt": "Review what we worked on this week using your memory and notes: …",
      "schedule": {"kind": "weekly", "time": "17:00", "days": [4]},
      "human": "Every Friday at 17:00",
      "requires": null
    }
  ]
}
```

`requires` names the connection a template needs (`"google"`, `"microsoft"`)
or is `null`.

### GET /api/v1/scheduler/tasks/{task_id}/logs

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `limit` | int | 20 | 1 to 100 |
| `offset` | int | 0 | Runs to skip |
| `status` | string | — | Only runs with this status: `running`, `success` or `error` |

**Response:**

```json
{
  "executions": [
    {
      "id": "exec-1",
      "task_id": "0b9f…",
      "started_at": "2026-12-18T09:00:00+01:00",
      "finished_at": "2026-12-18T09:00:21+01:00",
      "duration_seconds": 21.4,
      "status": "success",
      "succeeded": true,
      "result": "Three invoices are due this week…",
      "failure_reason": null,
      "result_summary": "Three invoices are due this week…",
      "error": null,
      "tokens_used": 5120
    }
  ],
  "count": 1
}
```

- `succeeded` is `true` or `false` once the run has ended and `null` while it
  is running.
- `result` is the answer shortened for a list; `result_summary` keeps up to
  2,000 characters. The whole answer is served by the [inbox](#inbox).
- `failure_reason` says why a run failed in plain language; `error` keeps the
  raw text. A run cut short because NOVA was closed has the error
  `interrupted`.

---

## Inbox

The finished runs of every routine, with their whole answer. See
[Routines and the inbox](/docs/scheduler#the-inbox). Every endpoint accepts
`?lang=en` or `?lang=es` for the wording of failure reasons.

```
InboxItem {
  id,                       // the run's id
  task_id, task_name,
  status: "success"|"error",
  started_at, finished_at,
  text,                     // the whole answer, or a plain reason for a failure
  read: bool
}
```

| Method | Endpoint | Answers |
|--------|----------|---------|
| `GET` | `/api/v1/inbox?limit=30&offset=0` | `{ "items": InboxItem[], "total", "unread" }`, newest first. `limit` is 1 to 200 |
| `GET` | `/api/v1/inbox/unread-count` | `{ "count" }` |
| `POST` | `/api/v1/inbox/read-all` | `{ "updated" }` |
| `POST` | `/api/v1/inbox/{id}/read` | `{ "read": true }`; `404` if it is not in the inbox |
| `DELETE` | `/api/v1/inbox/{id}` | `{ "deleted": true }`. Removes it from the inbox only: the run stays in the routine's logs |

A run still under way is not in the inbox. A run cut short because NOVA was
closed appears, unread, as a failure.

---

## Live events

### GET /api/v1/events

A Server-Sent Events stream the interface keeps open to hear about things that
happen outside a chat. Each message is one `data:` line of JSON with a `type`;
there are no named SSE events.

| `type` | Data | When |
|--------|------|------|
| `ping` | `{ "type": "ping" }` | At once, then after every 20 seconds without another event |
| `inbox` | `{ "type": "inbox", "id", "task_id", "task_name", "status", "preview" }` | A routine run finished. `preview` is the start of the result (or of the reason it failed), at most 120 characters |
| `import` | `{ "type": "import", "job": DriveImport }` | Progress of a [Google Drive import](#google-drive-browse-and-import) |

A client that falls too far behind is dropped and its stream ends; reconnect
and fetch the unread count again. The interface retries with a growing wait,
up to 30 seconds.

```bash
curl -N http://localhost:8000/api/v1/events
```

---

## A2A (agent-to-agent)

Endpoints another AI agent talks to. See [Multi-agent](/docs/multi-agent) for how
NOVA discovers and dispatches to peers.

### GET /.well-known/agent-card.json

NOVA's public Agent Card. Not under `/api/v1`: RFC 8615 pins the path to the
origin, and a card anywhere else is not discoverable.

The advertised skills reflect *this* deployment — a fresh install offers
research and advice, and gains calendar and document skills the moment an
account is connected. Advertising a skill that would fail on every call is
worse than advertising none.

```json
{
  "protocolVersion": "1.0",
  "name": "NOVA",
  "description": "Neural Orchestration & Virtual Agent — …",
  "url": "http://localhost:5173/a2a",
  "version": "0.7.0",
  "capabilities": {"streaming": true, "pushNotifications": false},
  "skills": [
    {"id": "web.research", "name": "Research a topic", "description": "…"}
  ]
}
```

---

### POST /a2a

The JSON-RPC endpoint the card advertises. Also at the origin, because the URL
a peer reads from the card must be the URL it can post to.

**A program on the same computer needs nothing**: a request straight to
`127.0.0.1` or `localhost`, with no proxy headers, is accepted. Anything else
(another machine, a tunnel, a reverse proxy) is refused (`403`) unless
`NOVA_A2A_TOKEN` is set, and then needs `Authorization: Bearer
<NOVA_A2A_TOKEN>` (`401` without it). A task runs NOVA's whole agent with your
connected accounts, so reaching the port from elsewhere must not be enough.
The card stays public.

Only `message/send` is supported. NOVA answers as a **single** agent: it runs
its whole orchestrator over the request and returns one reply. That the work
was split across several internal agents is not the caller's business.

`contextId` groups several sends into one conversation, each kept in its own
session, so a peer gets the same memory a human user would.

**Request:**

```bash
curl -X POST http://localhost:8000/a2a \
  -H "Authorization: Bearer $NOVA_A2A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": "1",
    "method": "message/send",
    "params": {
      "message": {
        "role": "user",
        "messageId": "abc123",
        "contextId": "conversation-1",
        "parts": [{"kind": "text", "text": "What did our competitors announce?"}]
      }
    }
  }'
```

**Response:**

```json
{
  "jsonrpc": "2.0",
  "id": "1",
  "result": {
    "kind": "message",
    "role": "agent",
    "messageId": "…",
    "contextId": "conversation-1",
    "parts": [{"kind": "text", "text": "Three announcements this month: …"}]
  }
}
```

Errors come back as JSON-RPC errors with HTTP 200: `-32700` unparseable body,
`-32600` malformed request or no text part, `-32601` unsupported method,
`-32603` the run itself failed.

---

### GET /api/v1/a2a/agents

Introspection for NOVA's own UI: the internal agents and whether each can act
right now. Not protocol — a third-party client never needs it, which is why the
card does not expose the workers.

```json
{
  "agents": [
    {
      "id": "research",
      "name": "Research agent",
      "skills": [{"id": "web.research", "name": "Research a topic"}],
      "requires_any": [],
      "available": true
    }
  ]
}
```

---

## Health

### GET /health

Health check endpoint. Returns the status of the API and its subsystems.

> Note: This endpoint is at the root level, not under `/api/v1`.

**Response:**

```json
{
  "status": "ok",
  "service": "nova-agent",
  "version": "0.10.0",
  "subsystems": {
    "scheduler": "running",
    "memory": "ok",
    "ollama": "connected"
  }
}
```
