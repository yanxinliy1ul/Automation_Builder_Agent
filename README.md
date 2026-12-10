# n8n Solution Builder (LangGraph)

A Python agent, built on LangGraph, that takes a business expert with no technical background from "I want to automate this" to a reviewed, **unpublished** n8n workflow draft on **their own** n8n instance.

It does not depend on VS Code or Copilot. A host chat platform embeds it through a small Python API. The LLM is Azure OpenAI by default, and any LangChain chat model can be passed in instead.

## What it does

```mermaid
flowchart LR
  A[0. Connect<br/>which n8n is yours?] --> B[1. Understand<br/>process, Gate, Q0–Q4]
  B -->|user confirms| C[2. Specify<br/>Task Card, 8 boxes]
  C -->|user confirms| D[3. Build<br/>design, credentials, draft]
  D --> E[Review<br/>conformance report]
```

| Step | What happens | Who acts |
|---|---|---|
| 0 Connect | Asks for the n8n address and a personal API key, with click-by-click instructions, then tests the connection. Deterministic (no LLM). | User pastes, agent checks |
| 1 Understand | Interviews the user and writes `open-questions`, `as-is-process`, `qualification` from `templates/` | Agent asks, user answers |
| 2 Specify | Writes the Task Card | Agent drafts, user confirms |
| 3 Build | Writes `workflow-design`, guides the user through creating every missing **credential in the n8n UI**, creates or updates the workflow as an unpublished draft, then reviews it in `conformance-report` | Agent builds, user approves each change |

### What each phase produces

| Phase | Question it answers | Documents (from `templates/`) | Who confirms |
|---|---|---|---|
| 0 Connect | Which n8n is yours? | — (connection only) | — |
| 1 Understand | How does the process work today, and which steps are worth automating, with or without AI? | `open-questions` (status, questions, decisions), `as-is-process` (current process step by step), `qualification` (Gate, Q0 Go/No-Go per step, Q1–Q4) | Domain expert |
| 2 Specify | What exactly should the solution do? | `task-card` (the specification: 8 boxes: goal, trigger, facts, fixed rules, AI prompts, allowed actions, human check, acceptance cases) | Domain expert (G-05) |
| 3 Build | How is it built and does it conform? | `workflow-design` (nodes mapped to AC01–AC12 and DP01–DP11), **the n8n workflow** (unpublished draft on the user's instance), `conformance-report` (checklist with evidence) | User approves each write; acceptance by the domain expert |

The n8n workflow is the AI-enabled automation itself. AI is used only in the steps that need it (Q1); everything else is standard automation.

The domain knowledge comes from `skills/`: the `enterprise-architecture` skill (reference architecture, DP01–DP11, enablement framework, checklist) and the official n8n skills. Specification templates are in `templates/`.

## Integration (host platform)

There are two options: import the Python package (A), or run it as an HTTP service (B).

**Host platform built with LangGraph?** See [examples/host_langgraph.py](examples/host_langgraph.py). It adds the builder as one node (`n8n_builder`) next to the host's own nodes (e.g. RAG), with a router that sends automation requests to it. Rules for this setup:

1. Give the builder its own thread id namespace (`n8n-builder:<host thread id>`), because both graphs may share one checkpointer.
2. Do not store the user's raw message before the builder has redacted secrets. Better: collect the n8n API key in a dedicated secure field of the UI and call `builder.connect()`, which also lets each user connect only once.
3. Pass the host's own LLM and checkpointer: `BuilderAgent(llm=host_llm, checkpointer=host_checkpointer)`.
4. Show `reply.pending_approval` as Approve / Reject buttons and call `builder.resume()`.

### Option A: Python package (host is Python, same process)

```python
from n8n_builder_agent import BuilderAgent

agent = BuilderAgent()                     # Azure OpenAI from env, in-memory checkpoints
reply = agent.chat(thread_id, user_text)   # one call per user message
reply.text                                 # show to the user
reply.pending_approval                     # dict -> show Approve / Reject
reply = agent.resume(thread_id, approved=True, comment="")
```

| API | Purpose |
|---|---|
| `BuilderAgent(llm=None, settings=None, checkpointer=None)` | `llm`: any LangChain chat model. `checkpointer`: any LangGraph checkpointer (e.g. Postgres) for persistent conversations. |
| `chat(thread_id, text) -> Reply` | Send a user message. While an approval is pending, a plain "yes" approves and any other text rejects it with that text as feedback. |
| `resume(thread_id, approved, comment)` | Answer a pending approval (use this for buttons). |
| `connect(thread_id, base_url, api_key)` | Optional: if the host already knows the user's n8n instance and key, connect directly and skip the onboarding questions. |
| `state(thread_id)` | Phase, saved specification documents, created workflows. |

`pending_approval` has `type` set to `approve_phase` or `approve_workflow`, plus a plain-language `summary`. It also carries either `documents` or the full `workflow` JSON and the `target` instance.

### Option B: HTTP API (any language, agent runs as its own service)

```bash
pip install -e ".[server]"
uvicorn n8n_builder_agent.server:app --port 8000
```

| Endpoint | Purpose |
|---|---|
| `POST /threads` | New conversation, returns `thread_id` |
| `POST /threads/{id}/messages` `{"text": ...}` | Same as `chat()` |
| `POST /threads/{id}/approval` `{"approved": true, "comment": ""}` | Same as `resume()` |
| `POST /threads/{id}/connection` `{"base_url", "api_key"}` | Same as `connect()` |
| `GET /threads/{id}` | Phase, documents, workflows |

If `SERVICE_TOKEN` is set, every call needs `Authorization: Bearer <SERVICE_TOKEN>`. The OpenAPI docs are at `/docs`.

To use the raw graph (`build_graph`) instead of `BuilderAgent`, apply the same pre-processing as `BuilderAgent.chat`. It extracts and redacts secrets before they enter the graph.

## Setup

```bash
python -m venv .venv
.venv/Scripts/activate            # Windows; source .venv/bin/activate on Linux/macOS
pip install -e ".[dev]"
cp .env.example .env              # fill in Azure OpenAI settings
python -m n8n_builder_agent.cli   # terminal chat for a demo
pytest                            # 34 tests, no network, scripted LLM + fake n8n
```

## Company environments

The company n8n platform has three environments, configured in `data/environments.yaml`:

| Environment | Host | Agent behaviour |
|---|---|---|
| Sandbox | `i1-s.n8n.bosch.com` | Allowed. Free, for learning; workflows cannot be published. |
| Development | `i1-d.n8n.bosch.com` | Allowed. Team projects. The agent creates unpublished drafts only (publishing costs per execution). |
| Production | `i1.n8n.bosch.com` | **Refused** at connection time. Production pulls new versions from Development automatically. |

The Sandbox and Production host names follow the documented short names and still need checking.

## Docupedia lookup (read-only)

For company-specific questions (access, environment, costs, connecting systems, security, data protection), the agent searches the n8n documentation space in Docupedia (`search_docupedia`, `read_docupedia_page`) and cites the page link. It is disabled until `DOCUPEDIA_SPACES` is set.

- Only spaces listed in `DOCUPEDIA_SPACES` are searched and read. A page from any other space is refused, even by ID.
- No write methods exist.
- Anonymous access works for the `n8n` space but hits the rate limit (HTTP 429) after a few requests (observed 2026-12-10). Real use needs a token.
- Token: `DOCUPEDIA_TOKEN` (service account), or per conversation via `agent.set_docupedia_token(thread_id, token)` (e.g. passed by the host via SSO). **OPEN:** which of the two is decided with the supervisor.
- This is separate from workflows that use Docupedia: those connect with the user's own n8n credential (see `data/credential_catalog.yaml`).

## Safety boundaries

| Boundary | How it is enforced (in code, not only in the prompt) |
|---|---|
| n8n API key never reaches the LLM | Extracted and redacted in `BuilderAgent.chat` before the graph runs. Kept only in process memory (`ConnectionStore`), not in state or checkpoints. Tested. |
| Other secrets pasted into the chat | Token-like strings are removed. The agent tells the user to enter them in the n8n UI. |
| Credentials | The agent **guides** the user to create them in the n8n UI (`credential_setup_guide`, catalog in `data/credential_catalog.yaml`). It has no tool to create credentials or read their values. It can only list names and IDs to bind them to nodes. |
| Writes to n8n | Only `create_workflow` / `update_workflow`, only in the Build phase, only after static validation, and only after the user approves via LangGraph `interrupt()`. At most one approval per turn, so a write is never repeated on resume. |
| No activate / execute / delete | The client has no such methods. |
| Phase changes | Only through `request_phase_change`, which needs the user's approval. |
| Which n8n hosts | Every user connects **their own** instance with **their own** API key. `N8N_ALLOWED_HOSTS` (e.g. `n8n.bosch.com`, which also matches `*.n8n.bosch.com`) only blocks addresses outside the company platform, also against SSRF. https only unless `N8N_ALLOW_HTTP=true`. |

This is not a security certification. The boundaries protect against the LLM's behaviour, not against a compromised host.

## Project layout

```text
src/n8n_builder_agent/
  agent.py        BuilderAgent: host API, secret redaction, approvals
  graph.py        LangGraph state machine (onboard, welcome, agent, tools)
  state.py        Graph state and phase rules
  prompts.py      System prompt (phase guide + skill catalog)
  tools.py        16 tools: skills, Docupedia lookup, specification, n8n read, guided credentials, draft write
  environments.py Sandbox / Development / Production rules (data/environments.yaml)
  docupedia.py    Read-only Docupedia client, limited to allowlisted spaces
  onboarding.py   Step 0: find the user's n8n, guide, test, redact key
  credentials.py  Credential guidance from data/credential_catalog.yaml
  n8n_client.py   Minimal n8n public API v1 client
  validation.py   Static workflow checks
  config.py       Settings from env, Azure OpenAI factory
  cli.py          Terminal chat
  server.py       HTTP API (FastAPI)
skills/           enterprise-architecture + official n8n skills (unchanged copies)
templates/        Specification templates (Understand, Specify, Build)
examples/         Host integration example (LangGraph)
tests/            Unit and end-to-end tests (no network)
```

## Known limits and open points

- **Live checks on the company n8n Sandbox (2026-12-10):** onboarding by environment name plus API key, connection test, listing workflows, and creating plus reading back one unpublished draft all worked. The key did not appear in the graph state or the checkpoints. Listing credentials returned 403 for that key, so the fallback (credential ID from the browser address bar) applies.
- **Not yet run with a real Azure OpenAI deployment.** The conversation phases (Understand, Specify, Build with LLM-generated workflows) are tested only with a scripted LLM.
- Specification documents live in the graph state (persisted by the checkpointer), not as files. Export them through `state()`.
- The credential catalog entries (SharePoint, Outlook, Databricks, Docupedia, …) list type names and steps that need checking against the n8n version in use. For Docupedia, the search endpoint was reached from n8n (HTTP 200, unauthenticated, 0 results). Access with a personal access token is not verified yet.
- The conversation store (`ConnectionStore`) is in-process memory. Running several server replicas needs sticky sessions or a shared secret store.
- `GET /credentials` is not offered by every n8n version. The agent then asks the user for the credential ID from the browser address bar.
- n8n has no public API for node-type discovery. Node knowledge comes from the official skills.
- Long conversations are not trimmed yet. Add message summarisation if needed.

## Provenance

`skills/*-official` are copied unchanged from <https://github.com/n8n-io/skills>, commit `626f50fdf2934116eea2c5469339e03d2d524e83` (Apache-2.0, see `skills/LICENSE-n8n-skills.txt`). `skills/enterprise-architecture` contains the author's research artifacts. Its DP explanations and implementation guidance are drafts pending confirmation.
