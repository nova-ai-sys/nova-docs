---
title: Memory & RAG
slug: memory
category: Core Concepts
order: 4
icon: Brain
summary: Conversation memory, episodic recall and retrieval over your own documents.
---

## Memory System

### Architecture

NOVA uses two types of long-term memory, both stored in SQLite (`data/nova_memory.db` via `aiosqlite`):

**Semantic Facts**

Key-value pairs extracted by the LLM from conversations. Examples:

- `user_name=Robyn`
- `preferred_language=Python`

Each fact is stored with a confidence score and the source session ID.

**Episodic Memory**

Summaries of conversations including key topics and message counts. One episode is created per session.

### The memory loop

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#052e16','primaryTextColor':'#86efac','primaryBorderColor':'#22c55e','lineColor':'#22c55e','secondaryColor':'#0d0d0d','tertiaryColor':'#0d0d0d','fontFamily':'ui-monospace, SFMono-Regular, monospace','fontSize':'13px'}}}%%
flowchart TD
    TURN["A chat turn finishes"] --> GATE{"4 or more<br/>messages?"}
    GATE -- "no" --> NOOP["Nothing to learn yet"]
    GATE -- "yes" --> BG["Fire-and-forget task<br/>asyncio.create_task()"]
    BG --> FACTS["Extract semantic facts<br/>key = value + confidence"]
    BG --> EP["Summarise the session<br/>topics + outcome"]
    FACTS --> DB[("SQLite<br/>data/nova_memory.db")]
    EP --> DB
    DB --> BUILD["memory/conversation.py<br/>builds memory_context"]
    BUILD --> NEXT["Injected into the state<br/>of the next turn"]

    classDef node fill:#052e16,stroke:#22c55e,stroke-width:1px,color:#86efac;
    classDef store fill:#0d0d0d,stroke:#15803d,stroke-width:1px,color:#4ade80;
    class TURN,BG,FACTS,EP,BUILD,NEXT,NOOP node;
    class DB,GATE store;
```

### Memory Extraction

Memory extraction runs as a fire-and-forget task (`asyncio.create_task`) after every chat response where the conversation has 4 or more messages. The LLM analyzes the conversation and:

1. Extracts semantic facts (key-value pairs with confidence scores).
2. Creates an episode summary capturing the main topics and outcome.

### Context Injection

Before each agent turn, `memory/conversation.py` builds a `memory_context` string containing:

- Relevant semantic facts
- Recent episode summaries

This string is injected into the agent state so the LLM has access to prior knowledge.

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/memory/facts` | List all stored facts |
| DELETE | `/api/v1/memory/facts` | Clear all facts |
| GET | `/api/v1/memory/episodes` | List all episodes |
| DELETE | `/api/v1/memory/episodes` | Clear all episodes |

### UI

The Memory Manager is accessible via a modal in the sidebar. It displays facts and episodes in separate tabs, each with a clear button to delete all entries.

---

## RAG Pipeline

### Vector Store

ChromaDB runs in-process with persistent storage at `data/chroma/`. All documents are stored in the `"nova_documents"` collection.

### Embeddings

- Model: `nomic-embed-text` via `OllamaEmbeddings`
- Dimensions: 768
- Fully offline, no API key required

### Document Ingestion

Documents can be uploaded via the API or the UI. Supported formats:

| Format | Parser |
|--------|--------|
| PDF | PyMuPDF |
| TXT | Plain text |
| MD | Markdown |

Maximum file size: 50 MB.

### Chunking

Uses `RecursiveCharacterTextSplitter` with `chunk_size=1000` and
`chunk_overlap=200`. PDFs are split **page by page**, so every chunk knows its
page and answers can cite it.

Metadata stored per chunk: `document_id`, `document_name`, `chunk_index`,
`file_type`, and `page` for PDFs (documents uploaded before page tracking have
no page and are cited by chunk).

### Document Tracking

The `documents` table in `nova_memory.db` tracks each uploaded document:

| Field | Description |
|-------|-------------|
| `id` | Unique document identifier |
| `name` | Original filename |
| `file_type` | pdf, txt, or md |
| `size_bytes` | File size |
| `chunk_count` | Number of chunks created |
| `status` | One of: pending, processing, ready, error |

### Hybrid search

Every search runs two retrievers and merges them:

- **Embeddings** (`nomic-embed-text` in ChromaDB) find passages that *mean*
  the same as the question.
- **Keywords** (BM25, in memory, rebuilt when the collection changes) find
  passages with the exact *words* — an invoice number, a surname, a product
  code — which embeddings are poor at.

The two rankings are merged with reciprocal rank fusion, which needs no
calibration between their very different scores. Text is lower-cased,
accent-folded and stripped of common English and Spanish words before
keyword matching, so "política" matches "politica".

### Retrieval

Retrieval happens two ways:

1. **Automatic injection (retrieve-then-read)** — On every user turn, the agent
   (`agent/nodes.py`) runs a hybrid search with the user's message and injects
   the most relevant excerpts into the system prompt, right after the memory
   context. This does **not** depend on the model deciding to call a tool, so
   even small local models "see" the user's documents. Because it happens
   unasked, both sides are held to a bar: embedding hits farther than
   `RAG_CONTEXT_MAX_DISTANCE` are skipped, and keyword hits must contain more
   than half of the question's meaningful words. Up to `RAG_CONTEXT_CHUNKS`
   are injected; when nothing clears the bar, nothing is injected.
2. **`rag_search` tool** — For explicit and follow-up searches. Returns
   numbered excerpts (`[1] report.pdf, p. 4`) and asks the model to cite each
   fact by number and to say so when the excerpts do not hold the answer.

### Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `RAG_CONTEXT_CHUNKS` | Max excerpts auto-injected per turn | `4` |
| `RAG_CONTEXT_MAX_DISTANCE` | Max cosine distance (0–2) for an embedding hit to count | `0.6` |

> The default `0.6` is calibrated for `nomic-embed-text`: on-topic questions
> typically score ~0.4–0.55 while unrelated ones score ~0.6+. Lower it for
> stricter matching, raise it toward recall if relevant documents are missed.

---

## Troubleshooting

- **Embeddings fail**: Verify that `ollama pull nomic-embed-text` has been run and the model is available.
- **ChromaDB corruption**: Delete the `data/chroma/` directory and re-upload all documents.
- **Memory extraction not working**: Memory extraction depends on the LLM being responsive. Check that Ollama is running and the configured model is loaded.
