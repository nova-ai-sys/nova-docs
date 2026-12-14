---
title: Tools
slug: tools
category: Core Concepts
order: 3
icon: Wrench
summary: The tool interface the agent calls, the built-in tools, and how to add your own.
---

## What are tools?

Tools are functions that NOVA can use to do things it can't do by just thinking -- like math, reading files, searching the web, or executing code.

When you ask NOVA a question, it decides if it can answer from memory or if it needs to use a tool. If it needs a tool, it calls it automatically, reads the result, and writes you a nice answer.

NOVA has eleven built-in tools (ten, if code execution is switched off), three that show a card in the chat, four that change its memory when you ask, the tools of each [connected service](/docs/connections), and any MCP tools from external servers.

## Built-in tools

### `calculator`

Does math. Supports basic operations, powers, roots, trig, and more.

**Examples:**
- _"What's 15% of 230?"_ -> uses `230 * 0.15`
- _"Square root of 144"_ -> uses `sqrt(144)`

**Supported:** `+`, `-`, `*`, `/`, `//`, `%`, `**`, `sqrt`, `sin`, `cos`, `tan`, `log`, `log10`, `ceil`, `floor`, `abs`, `pi`, `e`

File: `tools/calculator.py`

### `get_current_datetime`

Gets the current date and time. You can ask for any timezone.

**Examples:**
- _"What time is it?"_ -> current local time
- _"What time is it in Tokyo?"_ -> uses timezone `Asia/Tokyo`

File: `tools/datetime_tool.py`

### `convert_timezone`

Converts a time from one timezone to another.

**Example:** _"Convert 3pm New York time to London time"_

File: `tools/datetime_tool.py`

### `list_directory`

Lists files and folders in a directory, with sizes and icons.

**Example:** _"What files are in my Downloads folder?"_

File: `tools/files.py`

### `read_csv`

Reads a CSV file and shows a preview of the data (first and last rows, column types, shape).

**Example:** _"Show me the data in sales.csv"_

File: `tools/files.py`

### `read_excel`

Reads an Excel (.xlsx) file, same as CSV but for spreadsheets.

**Example:** _"Open the report.xlsx file"_

File: `tools/files.py`

### `read_text_file`

Reads any plain text file (code, markdown, config files, etc.).

**Example:** _"Read my notes.txt"_ or _"Show me the main.py file"_

File: `tools/files.py`

### `rag_search`

Searches NOVA's memory, [the brain](/docs/brain): your notes, what was learnt in earlier conversations and the documents of the chat's project. It combines search by meaning (nomic-embed-text embeddings) with keyword search, and never returns another project's notes. The name is kept from when it searched a separate knowledge base.

NOVA already recalls related notes for every message on its own; this tool is for when the model wants to look something up on purpose. See [Memory across chats](/docs/memory).

**Example:** _"What does the contract say about termination?"_ (in a chat inside the project the contract was added to)

File: `tools/rag_tool.py`

### `web_search`

Searches the web for current information. Uses Tavily (if API key is set) or DuckDuckGo as a free fallback.

**Examples:**
- _"What's the latest version of Python?"_
- _"News about AI regulation"_

File: `tools/web_search.py`

### `execute_python`

Executes Python code in a sandbox: the container under Docker, or macOS's built-in sandbox natively on a Mac — no network, and read access to the workspace folder only. Where no sandbox is available (Linux or Windows without the container), each run waits for your confirmation. See [Code Execution](/docs/code-execution).

**Examples:**
- _"Calculate the fibonacci sequence up to 100"_
- _"Sort this list of numbers"_

File: `tools/code_executor.py`

Conditionally loaded: only available when `CODE_EXEC_MODE` is not set to `"disabled"`.

### `count_conversation_tokens`

Counts the tokens in the current conversation. Useful for tracking usage.

File: `tools/conversation_tokens.py`

## Cards in the chat

These do nothing on their own: they show a card and wait for you. File:
`agent/chat_tools.py`.

| Tool | What the card does |
|------|--------------------|
| `connect_service` | Asks you to sign in to Google, Microsoft or GitHub when a request needs it. If sign-in to that service is not available yet, the card says it is coming soon. |
| `create_automation` | Shows **Create this routine?** with what NOVA will do and when. Nothing is created until you choose Create. See [Routines and the inbox](/docs/scheduler). |
| `list_automations` | Lists your routines (no card). |

## Memory tools

Used when you ask NOVA to remember, keep or forget something. File:
`brain/tools.py`. See [The Brain](/docs/brain#ask-nova-to-remember-or-forget).

| Tool | What it does |
|------|--------------|
| `remember` | Adds one sentence to `profile.md`, under `## Learnt by NOVA` |
| `save_file_to_memory` | Saves the text of a file attached to the message as a note |
| `find_to_forget` | Lists the lines and notes that match what you want forgotten, without deleting anything |
| `forget` | Deletes only lines and notes `find_to_forget` offered in the same chat, and keeps a fingerprint so they are not written back |

The cards and the memory tools are only offered in a chat with you, never to
a routine or to another agent sending NOVA a task.

## How tool calls look in the chat

You never see a tool's id. While NOVA works, one line under the reply names
the current step in plain words — *Searching the web…*, *Checking your Google
Calendar…*, *Forgetting…* — and a finished reply folds what ran into a single
line such as *Used Google Calendar and web search*, which opens onto the list
of steps. A tool NOVA has no phrase for reads *Using a tool…*.

## MCP tools (from external servers)

These tools come from external MCP servers configured in `mcp_servers.json`.
None is configured by default. For example, adding the LangChain Docs server
(`https://docs.langchain.com/mcp`, the entry in `mcp_servers.example.json`)
gives the agent `SearchDocsByLangChain`, which searches the LangChain
documentation. See [MCP](/docs/mcp).

## How to add a new tool

1. Create a function in the `tools/` folder
2. Decorate it with `@tool` from LangChain
3. Write a clear docstring (the AI reads this to know when to use it)
4. Handle errors inside the function (return an error message, don't raise)
5. Register it in `agent/graph.py` -> `get_tools()`

**Example:**

```python
from langchain_core.tools import tool

@tool
def my_new_tool(query: str) -> str:
    """Search for something cool. Use this when the user asks about cool things."""
    try:
        result = do_something(query)
        return f"Found: {result}"
    except Exception as e:
        return f"Error: {e}"
```

Then add it to `get_tools()` in `agent/graph.py`:

```python
local: List[BaseTool] = [
    # ... existing tools ...
    my_new_tool,  # <- add here
]
```
