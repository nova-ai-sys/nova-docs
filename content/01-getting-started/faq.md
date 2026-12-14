---
title: FAQ
slug: faq
category: Getting Started
order: 4
icon: HelpCircle
summary: Short answers to the questions that come up most, each linking on to the full page.
---

Short answers to the questions that come up most. Each one links on to the
guide that covers it in full.

---

## Models & providers

### Do I need an API key to use NOVA?

No. By default NOVA runs a local model through Ollama, so there is nothing to
pay for and nothing to sign up to. API keys are only needed if you switch the
provider to OpenAI or Anthropic, or if you want [Tavily](/docs/web-search) web
search instead of the DuckDuckGo fallback.

### Which model should I use?

By default, none you have to pick: NOVA chooses a `qwen3` model that fits your
computer's memory, and you download it once. The catalogue in Settings marks
which models fit. Tool calling is the part small models struggle with — if the
agent gets tool arguments or dates wrong, keep reasoning on or move up a size.
[Choosing a model](/docs/models) has the table and what was measured.

### Can I use OpenAI or Anthropic instead of Ollama?

Yes. Set `NOVA_PROVIDER=openai` or `anthropic` (or switch it in the settings
panel) and provide the matching API key. The graph, tools, memory and
connections are unchanged — only the model behind them differs.

### Is my data really private?

With the default local model, yes: chats, the brain and your documents' text
live on your own disk, and there is no telemetry. Anything that leaves the
machine is something you switched on — a cloud model provider, an external
MCP server, or a connected account — plus web search, which is on by default
and sends your search queries to DuckDuckGo (or Tavily, with a key).

NOVA has no login, so by default it answers this computer only; the local
network is opt-in (`NOVA_ALLOW_LAN=true`). Cloud API keys and sign-in tokens
are stored encrypted, with the key kept in your system's keychain rather than
next to them. See [Configuration](/docs/configuration).

Two things to keep in mind. The brain is plain text, **not encrypted**, like
any Obsidian vault, so anyone who can read your files can read it. And with a
cloud model, your profile, your instructions and the notes recalled for each
message are sent to that provider as part of the prompt. See
[The Brain](/docs/brain).

---

## Connected services

See [Connected Services](/docs/connections) for the full guide.

### Do I have to register an app before connecting my Google account?

NOVA signs in with flows that need no client secret, so a sign-in only needs a
client **id**. This release does not ship NOVA's own ids yet, so for now you
set one id per service once, or use an application of your own.
[Connected services](/docs/connections) walks through both.

### Where are my sign-in tokens stored?

Encrypted in a local SQLite database, `data/nova_connections.db`. The key is
kept in your system's keychain (or a key file outside `data/`, or
`NOVA_ENCRYPTION_KEY`), not next to the tokens. They never go in the brain.
Expired access tokens are refreshed automatically.

Disconnecting asks the service to revoke NOVA's access, then deletes NOVA's
copy. Google revokes it; GitHub does when you use your own app (NOVA's
built-in GitHub sign-in has no secret to revoke with); Microsoft offers no way
to do it from NOVA. When the service does not confirm, NOVA says so and links
the page where you remove the app yourself.

### The agent says it can't send an email even though I connected Google.

Tools are bound only for services you are signed into, and the graph rebuilds on
connect — but check the connections panel actually shows your account email
rather than a *Connect* button. If it does, the token may have been revoked
provider-side; the tool then returns `AUTH_EXPIRED:` and reconnecting fixes it.

### My Google connection stops working after about a week.

This happens with a Google application of your own whose consent screen is in
**Testing** mode, which caps refresh-token lifetime at 7 days. Publish the app
in the Google Cloud Console, or sign in again.

### I get `redirect_uri_mismatch` when signing in.

The address registered with the provider must match
`{NOVA_PUBLIC_URL}/api/v1/connections/{provider}/callback` character for
character, including scheme and port. Copy it from the Connections panel
rather than typing it.

### Can other apps use these integrations?

Yes — each service is a real MCP server (`nova-google`, `nova-microsoft`,
`nova-github`). Point Claude Desktop or your IDE at them with `make mcp-google`
and they work. NOVA's own agent binds the same functions in-process, so it does
not pay the transport cost. See [MCP](/docs/mcp).

---

## Behaviour & errors

### The agent invented a tool name and made up a date.

Almost always a context-window problem. Ollama defaults to 2048 tokens; NOVA's
system prompt plus the tool schemas exceed that many times over, so Ollama
truncates from the top and the model loses its instructions. `NOVA_NUM_CTX`
defaults to `16384` for this reason — do not lower it with services connected.

### Why does the agent ask which service to use?

Because more than one can do the job. With both Google and Microsoft connected,
"send an email" is genuinely ambiguous, so it asks. With only one connected it
just acts.

### Does NOVA remember things between chats?

Yes. Your instructions and profile are part of every chat, related notes are
recalled for each message, and when a chat goes quiet NOVA writes a short note
about it. All of it is Markdown you can read and edit — see
[Memory across chats](/docs/memory) and [The Brain](/docs/brain).

### How do I make NOVA forget something?

Open the note in the brain and delete the line. To forget a whole chat, delete
it and choose to forget what NOVA learnt from it. See
[Memory across chats](/docs/memory).

### Do I need Obsidian?

No. The brain is a folder of Markdown files; NOVA works the same whether or
not you ever open it. Obsidian is a comfortable way to read and edit it.

### Where did folders, the knowledge base and the Intelligence panel go?

Folders became [projects](/docs/projects). Documents now belong to a project.
The Intelligence panel became [Personalisation](/docs/personalisation). Your
old data is moved over automatically — see [What's new](/docs/whats-new).

### Can I talk to NOVA by voice?

Not yet. Voice is the next item on the roadmap and is not available in this
release.

### Is the code the agent writes sandboxed?

With Docker, yes: it runs in a separate container with no network and
read-only access to the workspace folder. Natively on a Mac, too: macOS's own
sandbox keeps it off the network and out of your home folder, except the
workspace. Natively on Linux and Windows it runs as a limited subprocess with
your permissions, a guard rail, not a jail, so NOVA shows you the code and
asks you to confirm each run. See [Code Execution](/docs/code-execution).

### Can I stop a response mid-generation?

Yes, from the UI, or via `POST /api/v1/chat/stop/{session_id}`.

---

## Project

### What does NOVA stand for?

**N**eural **O**rchestration & **V**irtual **A**gent. The orchestration half is
literal: a supervisor graph splits a request across specialised agents rather
than making one agent juggle every tool. It ships — see
[Multi-agent](/docs/multi-agent).

### Does every message go through the multi-agent orchestrator?

Every turn enters it, but most come straight back out. Splitting "what time is
it?" across four agents is pure overhead, so the planner is allowed to decline,
and a plan of fewer than two tasks counts as declining — the turn then runs on
the single-agent graph, with the context from the brain that the workers
deliberately do not carry. When it does split, the chat shows the task graph
live: which agent is working, which tool it is calling, what each one cost.

### Where do I report a bug or follow development?

The [GitHub repository](https://github.com/nova-ai-sys/nova-api) and its
public project board. Releases are automated with release-please, so the
changelog always reflects what shipped.
