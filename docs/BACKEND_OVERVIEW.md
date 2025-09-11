# Backend-core Documentation

A minimal, modular Python backend core that uses an asynchronous event bus and auto‑discovered modules. It emphasizes simple composition, structured JSON logging with correlation IDs, and a lightweight connector/registry pattern for external services.

## Overview
- Purpose: Provide a small, extensible backbone for event-driven backends.
- Core pieces: `EventBus`, `Message`, module loader, registry, structured JSON logging, connection manager.
- Included modules: `GuestModule` example and a minimal `AgentTaskManager` for AI task governance.
- Not included: Web server, database, or queues by default (intended to be added as modules/connectors).

## Architecture
- Event Bus: Async dispatch to all handlers for an event type, with concurrent execution and optional instrumentation for timings.
- Events: Structured messages with `type`, `channel`, `payload`, `metadata`, `id`, `timestamp`, and `correlation_id`.
- Module Loader: Auto-discovers `*.module` files under `app.modules`, instantiates `BaseModule` subclasses, and subscribes their handlers.
- Registry: Maps event types to handlers.
- Logging: JSON logs with correlation ID propagation across handler invocations.
- Settings: Environment-driven configuration for log level, debug, metrics, and timeouts.
- Connections: Central registry for external service metadata (e.g., language models), keyed for lookup.

## Policies & Rules
- Personal rules: see `docs/PROJECT_RULES.md` (org-wide standards and workflows).
- Agent rules/prompt: see `app/agent_rules.md` (what the Agent Task Manager returns via `agent.describe_rules`).
 - Backend quick reference: see `docs/BACKEND_RULES.md`.

## Project Structure
- `app/main.py` — Entrypoint that loads settings/logging, discovers modules, runs a small sample workflow.
- `app/core/` — Core primitives (bus, events, loader, logging, settings, registry, connections, performance util).
- `app/modules/` — Base module class plus example modules (wedding/`GuestModule`, `AgentTaskManager`).
- `app/connectors/` — Connector base class and a stub `LanguageModelConnector`.
- `tests/` — Async smoke test exercising the example module.
- `.github/workflows/ci.yml` — Basic CI for tests on Python 3.11/3.12.

## Setup & Run
- Python: 3.11+
- Create environment and install:
  - `python -m venv .venv`
  - `source .venv/bin/activate`
  - `pip install -r requirements.txt`
- Run the sample app:
  - `python -m app.main`
- Expected behavior:
  - Modules are discovered and registered.
  - A sample `guest.created` event is published; the example `GuestModule` logs and emits `guest.processed`.

## Testing
- Run: `pytest -q`
- The smoke test publishes `guest.created` and awaits `guest.processed` to verify the pipeline.

## Configuration
- `.env.example` includes common env vars:
  - `LOG_LEVEL` (default `INFO`), `ENV` (default `development`), `LM_API_KEY` (placeholder).
- `Settings.from_env()` drives runtime config; `EventBus` instrumentation is toggled by `metrics_enabled`.

## Modules
- Base contract (`BaseModule`):
  - `handles() -> Iterable[str]`: event types this module handles.
  - `handle(message: Message) -> Awaitable[None]`: async handler implementation.
- Discovery: Any `module.py` within `app/modules/**` that defines a `BaseModule` subclass is discovered and registered.
- Example: `GuestModule` handles `guest.created` and emits `guest.processed` with correlation propagation.

## Connectors
- Base (`BaseConnector`): Similar interface to modules, intended for external I/O.
- Connections registry: Use `connection_manager` to register and inspect connection metadata.
- Language Model Connector (stub):
  - Registers a language-model connection with `provider`, uses `credentials_env` to read API key.
  - Emits a warning if no API key is present; does not call external APIs yet.
  - Extension point: Implement `call_model()` and subscribe to events like `llm.generate`.

### Providers
- `local-echo` (default): Safe, offline echo for development and tests.
- `openai`: Calls OpenAI-compatible `/chat/completions` using stdlib HTTP.
- `openrouter`: Calls OpenRouter `/chat/completions` using stdlib HTTP. Configure via env.

### Using the Language Model Connector (current state)
- Instantiate in your app code (not wired by default):
  - `from app.connectors.language_model_connector import LanguageModelConnector`
  - `lm = LanguageModelConnector(bus, provider="OpenAI", credentials_env="LM_API_KEY")`
  - Inspect available connections: `connection_manager.all()`
- To enable generation flows, add a small module that handles `llm.generate` and calls `lm.call_model()` (to be implemented).

### Secret Management (API Keys)
- Never hardcode keys. Provide them via environment variables.
- Use `LM_CREDENTIALS_ENV` to specify which env var holds the key (e.g., `OPENROUTER_API_KEY`).
- `.env.example` lists suggested variables; copy to `.env` locally and set real values.
- Keys are never logged; connection metadata excludes secrets.

### OpenRouter Example
- Set:
  - `LM_PROVIDER=openrouter`
  - `OPENROUTER_API_KEY=<your key>`
  - `LM_CREDENTIALS_ENV=OPENROUTER_API_KEY`
  - `LM_BASE_URL=https://openrouter.ai/api/v1`
  - `LM_MODEL=ask-manager-core-backend-chat-deepseek3.1`
  - Optional: `OPENROUTER_REFERER`, `OPENROUTER_TITLE`

## Prompts
- Resolver: Prompts can come from payload `prompt`, env variables `PROMPT_<ID>`, or files in `PROMPTS_DIR` with `.txt`/`.md`.
- Usage via events:
  - `llm.generate` with payload `{ "template": "welcome", "vars": { "user": "Alice" } }`
  - Or direct: `{ "prompt": "Welcome ${user}", "params": { "temperature": 0.2 } }`
- Configure:
  - `export PROMPTS_DIR=./prompts`
  - `export PROMPT_WELCOME='Welcome ${user}!'`

## HTTP Gateway
- Run: `uvicorn app.http.server:get_app --factory --host 0.0.0.0 --port 8000`
- Auth (env-driven):
  - `HTTP_AUTH_SCHEME=basic`
  - `HTTP_BASIC_USER=youruser`
  - `HTTP_BASIC_PASS=yourpass`
  - Use `HTTP_AUTH_SCHEME=none` for local development
- Endpoints:
  - `GET /healthz` → health and registered modules
  - `POST /events/{event_type}` with body `{ "payload": {...}, "correlation_id": "...", "channel": "api|module|connector" }`
  - Optional query: `?wait_for=<event_type>&timeout=5` to wait for a matching event by correlation id

## Logging & Observability
- JSON logs per record with `timestamp`, `level`, `name`, `message`, and `correlation_id`.
- `EventBus` optionally logs per-handler processing time when instrumentation is enabled.
- Correlation: `Message.correlation_id` is bound during dispatch to aid tracing across handlers.

## AI-Powered Features — Agent Task Manager
- Purpose: Safe, minimal automation surface for AI task orchestration with strict allow-listing.
- Events handled:
  - `agent.describe_rules` → emits `agent.rules` with a short summary from `app/agent_rules.md`.
  - `agent.execute_task` → validates a `task` object; currently allows `noop` and `log` only, then emits `agent.task_result`.
- Example: Describe rules
  - Publish: `Message(type="agent.describe_rules", channel=Channel.MODULE, payload={})`
  - Receive: `agent.rules` with `payload["summary"]` (first ~4000 chars of rules file).
- Example: Execute a safe task
  - Publish: `Message(type="agent.execute_task", payload={"task": {"id": "t1", "action": "log", "message": "hello"}})`
  - Receive: `agent.task_result` with `{ "task_id": "t1", "status": "ok", "output": "hello" }`.

## Integration Patterns
- HTTP Gateway (recommended next step): FastAPI app that maps HTTP requests to bus events.
  - `POST /events/{event_type}` → constructs `Message` from body and publishes on `EventBus`.
  - WebSocket or polling endpoint to stream results.
- External Systems: Implement connectors or modules for services like email, Slack, databases, or LLMs.

## Limitations
- No web server, database, or queueing system out of the box.
- Language model connector is a stub; no out-of-repo network calls implemented.
- Security posture favors explicit approval and small, observable changes.

## File Pointers
- Entrypoint: `app/main.py`
- Event bus: `app/core/bus.py`
- Module loader: `app/core/loader.py`
- Events: `app/core/events.py`
- Logging: `app/core/logging.py`
- Settings: `app/core/config.py`
- Connections: `app/core/connections.py`
- Example module: `app/modules/examples/wedding/module.py`
- AI task manager: `app/modules/agent_task_manager/module.py`
- HTTP gateway: `app/http/server.py`
- Smoke test: `tests/test_smoke_guest.py`

## Usage Examples
- Start and publish an event:
  - `bus = EventBus()`
  - `discover_and_register_modules(bus)`
  - `await bus.publish(Message(type="guest.created", channel=Channel.API, payload={"guest_id": "123"}))`
- Subscribe an ad-hoc handler:
  - `async def on_processed(msg): ...`
  - `bus.subscribe(["guest.processed"], on_processed)`

### HTTP Gateway Examples
- Fire-and-forget:
  - `curl -X POST http://localhost:8000/events/guest.created -H 'Content-Type: application/json' -d '{"payload": {"guest_id": "g-1"}}'`
- Wait for a result:
  - `curl -X POST 'http://localhost:8000/events/llm.generate?wait_for=llm.result&timeout=5' -H 'Content-Type: application/json' -d '{"payload": {"template": "welcome", "vars": {"user": "Sam"}}}'`

## TODO — AI Task Manager Backlog
Each task is atomic and should be executed on a feature branch with human review. The Agent Task Manager can “log” progress by emitting `agent.execute_task` with action `log` and the task `id`.

- ID: T1 — Implement HTTP API Gateway
  - Outcome: FastAPI app with `POST /events/{event_type}` → publishes to `EventBus`; add request validation and basic auth.
  - Tests: Integration test that posts `guest.created` and asserts `guest.processed` observed.
  - Status: completed

- ID: T2 — Add Real LM Connector
  - Outcome: Implement `LanguageModelConnector.call_model()` for a provider using `LM_API_KEY`, plus a module handling `llm.generate` → `llm.result`.
  - Notes: Timeouts/retries, no secret logging, tests with offline local-echo.
  - Status: completed (providers: local-echo, openrouter, openai; module `app/modules/llm` added)

- ID: T3 — Persisted Task Log
  - Outcome: Append `agent.task_result` and `guest.processed` events to a simple store (SQLite or file) with correlation IDs.
  - Notes: Add storage module; tests.
  - Status: pending

- ID: T4 — Structured Error Events
  - Outcome: Define `*.error` schema; translate handler exceptions to error events; verify correlation propagation.
  - Tests: Ensure error events fire on failure and include context.
  - Status: pending

- ID: T5 — CLI for Events
  - Outcome: `python -m app.cli emit <event_type> '{"k":"v"}'` → publishes locally and prints correlation ID.
  - Notes: Useful for demos/ops; tests for arg parsing.
  - Status: pending

- ID: T6 — Module Template Generator
  - Outcome: Script scaffolds `app/modules/<name>/module.py` and a test; enforces naming and docstring.
  - Notes: Quick-start for new modules.
  - Status: pending

- ID: T7 — Observability Enhancements
  - Outcome: Counters/timers hooks; optional stdout metrics or Prometheus client behind a flag.
  - Tests: Verify timing/log tags when enabled.
  - Status: pending

- ID: T8 — CI Refinements
  - Outcome: Add ruff lint, type checks, coverage; split jobs and cache env; Python 3.11/3.12 matrix.
  - Status: pending

- ID: T9 — Configuration Hardening
  - Outcome: Validate env via schema; fail fast on missing critical config; update `.env.example` and docs.
  - Status: pending

- ID: T10 — Security Review Checklist
  - Outcome: Document secrets handling, PII logging, dependency scanning; pre-commit hooks to block secret commits; link to `agent_rules.md`.
  - Status: pending

- ID: T11 — Prompt Resolver & Templates
  - Outcome: Env-swappable prompts for LLM/agent tasks (no hardcoding); default prompt templates with placeholders.
  - Status: completed

- ID: T12 — Provider Presets (Profiles)
  - Outcome: Add an env profile switch (e.g., `LM_PROFILE=openaiOS`) that sets provider/model defaults; include OpenRouter `gpt-oss-120b` preset.
  - Status: completed

### Provider Profiles
- `LM_PROFILE=openaiOS` → defaults to OpenRouter with:
  - `LM_PROVIDER=openrouter`
  - `LM_BASE_URL=https://openrouter.ai/api/v1`
  - `LM_MODEL=gpt-oss-120b`
  - `LM_CREDENTIALS_ENV=OPENROUTER_API_KEY`
- Notes:
  - Explicit `LM_*` env vars override profile defaults.
  - No secrets are hardcoded; API keys come from env only.

---

Next step suggestions:
1) Implement T1 (HTTP gateway) to expose the bus over HTTP.
2) Implement T2 (LM connector) to enable AI-powered flows.
3) Optionally add a small UI or CLI to emit events and view results.
