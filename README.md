# Backend-core
Minimal modular Python backend core. Provides an async event bus, a small module loader, structured JSON logging, and a connector/registry pattern so you can add modules and connectors easily.

## Quick start
1. Create a Python environment (recommended: 3.11+).
	- python -m venv .venv
	- source .venv/bin/activate
	- pip install -r requirements.txt  # if present

2. Run the sample app (runs the example GuestModule):
	- python -m app.main

## Savepoint (create a branch before making larger changes)
1. Create and push a branch snapshot:
```
git checkout -b savepoint/pre-agent-integration
git add -A
git commit -m "savepoint: pre-agent-integration snapshot"
git push -u origin savepoint/pre-agent-integration
```

## What this repo contains
- `app/core/` — core primitives: EventBus, loader, registry, logging and settings.
- `app/modules/` — module base class and example modules (the wedding/GuestModule example).
- `app/connectors/` — connector interfaces and example connectors.
- `app/main.py` — entrypoint that discovers modules and runs a small sample workflow.

## Next steps (recommended)
- Add a `requirements.txt` or `pyproject.toml` to pin dependencies.
- Add a small test that publishes `guest.created` and asserts handlers run (smoke test).
- Add basic CI (GitHub Actions) that runs tests and linters.

If you want, I can create the smoke test and CI on a feature branch after you confirm the savepoint is pushed.
